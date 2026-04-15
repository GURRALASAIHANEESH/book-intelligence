# backend/apps/scraper/tasks.py

import logging

from celery.exceptions import MaxRetriesExceededError
from config.celery import app as celery_app

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    max_retries=2,
    default_retry_delay=60,
    name="apps.scraper.tasks.scrape_and_process_books",
)
def scrape_and_process_books(self, max_pages=10):
    try:
        logger.info("Starting scrape task for %d pages", max_pages)

        from apps.books.models import Book
        from apps.scraper.normalizer import bulk_upsert_books
        from apps.scraper.spider import BookSpider

        with BookSpider(headless=True) as spider:
            raw_books = spider.scrape(max_pages=max_pages)

        created, updated = bulk_upsert_books(raw_books)
        logger.info("Upserted %d new, %d updated books", created, updated)

        # FORCE FULL REPROCESS (one-time)
        Book.objects.all().update(is_ai_processed=False, is_embedded=False)

        unprocessed_ids = list(
            Book.objects.values_list("id", flat=True)
        )

        for book_id in unprocessed_ids:
            generate_ai_insights.delay(book_id=book_id)

        logger.info("Dispatched AI processing for %d books", len(unprocessed_ids))

        return {
            "scraped": len(raw_books),
            "created": created,
            "updated": updated,
            "ai_jobs_dispatched": len(unprocessed_ids),
        }

    except Exception as exc:
        logger.exception("scrape_and_process_books failed: %s", exc)
        try:
            raise self.retry(exc=exc)
        except MaxRetriesExceededError:
            logger.error(
                "scrape_and_process_books permanently failed after max retries"
            )
            raise


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    name="apps.scraper.tasks.generate_ai_insights",
)
def generate_ai_insights(self, book_id):
    try:
        from apps.books.models import Book
        from apps.rag.llm_client import classify_genre, generate_summary

        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            logger.warning("Book id=%d does not exist, skipping AI insights", book_id)
            return

        summary = generate_summary(book)
        genre_result = classify_genre(book)

        book.ai_summary = summary
        book.ai_genre = genre_result["genre"]
        book.ai_genre_confidence = genre_result["confidence"]
        book.is_ai_processed = True
        book.save(
            update_fields=[
                "ai_summary",
                "ai_genre",
                "ai_genre_confidence",
                "is_ai_processed",
                "updated_at",
            ]
        )

        embed_book_chunks.delay(book_id=book_id)
        logger.info(
            "AI insights generated for book id=%d: genre=%s",
            book_id,
            genre_result["genre"],
        )

    except RuntimeError as exc:
        logger.warning(
            "LLM runtime error for book id=%d: %s", book_id, exc
        )
        raise self.retry(exc=exc)

    except Exception as exc:
        logger.exception(
            "Unexpected error generating AI insights for book id=%d", book_id
        )
        raise self.retry(exc=exc)


@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=30,
    name="apps.scraper.tasks.embed_book_chunks",
)
def embed_book_chunks(self, book_id):
    try:
        from apps.books.models import Book, BookChunk
        from apps.rag.chroma_client import get_chroma_client
        from apps.rag.chunker import chunk_book
        from apps.rag.embeddings import embed_texts

        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            logger.warning("Book id=%d does not exist, skipping embedding", book_id)
            return

        chunks = chunk_book(book)
        if not chunks:
            logger.warning("No chunks generated for book id=%d", book_id)
            return

        texts = [c["chunk_text"] for c in chunks]
        embeddings = embed_texts(texts)

        client = get_chroma_client()
        client.upsert_book_chunks(
            book_id=book.id,
            chunks=chunks,
            embeddings=embeddings
        )

        BookChunk.objects.bulk_create(
            [
                BookChunk(
                    book=book,
                    chunk_index=c["chunk_index"],
                    chunk_text=c["chunk_text"],
                    chroma_doc_id=c["chroma_doc_id"],
                    token_count=c["token_count"],
                )
                for c in chunks
            ],
            ignore_conflicts=True,
        )

        book.is_embedded = True
        book.save(update_fields=["is_embedded", "updated_at"])

        logger.info("Embedded %d chunks for book id=%d", len(chunks), book_id)

    except RuntimeError as exc:
        logger.warning(
            "Runtime error embedding chunks for book id=%d: %s", book_id, exc
        )
        raise self.retry(exc=exc)

    except Exception as exc:
        logger.exception(
            "Unexpected error embedding chunks for book id=%d", book_id
        )
        raise self.retry(exc=exc)