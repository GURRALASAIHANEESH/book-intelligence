# backend/apps/rag/pipeline.py

import hashlib
import logging

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


def _hash_question(question: str) -> str:
    normalized = question.strip().lower()
    normalized = " ".join(normalized.split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _check_cache(question_hash: str) -> dict | None:
    try:
        from apps.books.models import RagCache
        from django.db.models import F

        cache_entry = RagCache.objects.get(question_hash=question_hash)
        RagCache.objects.filter(pk=cache_entry.pk).update(
            hit_count=F("hit_count") + 1,
            last_accessed_at=timezone.now(),
        )

        return {
            "question": cache_entry.question_text,
            "answer": cache_entry.answer_text,
            "sources": [
                {
                    "book_id": bid,
                    "book_title": "",
                    "chunk_text": "",
                    "similarity_score": 0.0,
                }
                for bid in cache_entry.source_book_ids
            ],
            "from_cache": True,
            "model_used": cache_entry.model_used,
        }

    except Exception as e:
        from apps.books.models import RagCache

        if isinstance(e, RagCache.DoesNotExist):
            return None

        logger.exception("Cache lookup failed for hash %s: %s", question_hash, e)
        return None


def _write_cache(
    question_hash: str,
    question: str,
    answer: str,
    source_book_ids: list,
    model_used: str,
) -> None:
    try:
        from apps.books.models import RagCache

        RagCache.objects.update_or_create(
            question_hash=question_hash,
            defaults={
                "question_text": question,
                "answer_text": answer,
                "source_book_ids": source_book_ids,
                "model_used": model_used,
            },
        )
    except Exception as e:
        logger.exception("Cache write failed for hash %s: %s", question_hash, e)


def _build_context(chunks_with_meta: list[dict]) -> str:
    parts = []
    for i, chunk in enumerate(chunks_with_meta, start=1):
        parts.append(
            f"[{i}] {chunk['chunk_text']}\n"
            f"    Source: {chunk['title']} by {chunk['author']}\n"
        )
    return "\n".join(parts)


def _parse_sources(chunks_with_meta: list[dict]) -> list[dict]:
    best_per_book: dict[int, dict] = {}

    for chunk in chunks_with_meta:
        book_id = chunk["book_id"]
        chunk_text = chunk["chunk_text"]
        excerpt = chunk_text[:200] + "..." if len(chunk_text) > 200 else chunk_text

        entry = {
            "book_id": book_id,
            "book_title": chunk["title"],
            "chunk_text": excerpt,
            "similarity_score": round(chunk["similarity_score"], 4),
        }

        existing = best_per_book.get(book_id)
        if existing is None or entry["similarity_score"] > existing["similarity_score"]:
            best_per_book[book_id] = entry

    return list(best_per_book.values())


def query_rag(
    question: str, session_id: str = None, top_k: int = None
) -> dict:
    question = question.strip()
    if not question:
        raise ValueError("Question must not be empty")

    top_k = top_k or getattr(settings, "RAG_TOP_K", 5)
    question_hash = _hash_question(question)

    cached = _check_cache(question_hash)
    if cached is not None:
        if session_id:
            try:
                from apps.books.models import ChatHistory

                ChatHistory.objects.create(
                    session_id=session_id,
                    question=cached["question"],
                    answer=cached["answer"],
                    sources=cached["sources"],
                    model_used=cached["model_used"],
                    from_cache=True,
                )
            except Exception as e:
                logger.exception(
                    "Failed to save cached response to ChatHistory: %s", e
                )
        return cached

    try:
        from apps.rag.embeddings import embed_single

        question_embedding = embed_single(question)
    except RuntimeError as e:
        raise RuntimeError(f"Failed to embed question: {e}") from e

    try:
        from apps.rag.chroma_client import get_chroma_client

        client = get_chroma_client()
        results = client._collection.query(
            query_embeddings=[question_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
    except Exception as e:
        raise RuntimeError(f"ChromaDB query failed: {e}") from e

    if not results["documents"] or not results["documents"][0]:
        return {
            "question": question,
            "answer": "No relevant books found in the database to answer this question.",
            "sources": [],
            "from_cache": False,
            "model_used": "none",
        }

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    from apps.books.models import Book

    book_ids = list({m["book_id"] for m in metadatas})
    books = Book.objects.filter(id__in=book_ids).values("id", "title", "author")
    book_lookup = {b["id"]: b for b in books}

    chunks_with_meta = []
    for doc, meta, dist in zip(documents, metadatas, distances):
        book = book_lookup.get(meta["book_id"], {})
        chunks_with_meta.append(
            {
                "chunk_text": doc,
                "book_id": meta["book_id"],
                "title": book.get("title", "Unknown"),
                "author": book.get("author", "Unknown"),
                "similarity_score": round(1.0 - dist, 4),
            }
        )

    context = _build_context(chunks_with_meta)

    system_prompt = (
        "You are a knowledgeable book assistant. Answer questions using ONLY "
        "the book information provided in the context below. "
        "Always cite your sources using the format [Book Title by Author]. "
        "If the context does not contain enough information to answer, "
        "say so explicitly. Do not invent book details."
    )

    prompt = (
        f"Context:\n{context}\n\n"
        f"Question: {question}\n\n"
        f"Answer (with source citations):"
    )

    try:
        from apps.rag.llm_client import call_llm

        provider = settings.LLM_PROVIDER
        if provider == "openai":
            model_name = getattr(settings, "OPENAI_MODEL", "")
        else:
            model_name = getattr(settings, "ANTHROPIC_MODEL", "")

        model_used = f"{provider}/{model_name}"

        answer = call_llm(prompt, system_prompt=system_prompt, max_tokens=600)
    except RuntimeError as e:
        raise RuntimeError(f"LLM call failed: {e}") from e

    sources = _parse_sources(chunks_with_meta)
    source_book_ids = list({s["book_id"] for s in sources})

    _write_cache(question_hash, question, answer, source_book_ids, model_used)

    if session_id:
        try:
            from apps.books.models import ChatHistory

            ChatHistory.objects.create(
                session_id=session_id,
                question=question,
                answer=answer,
                sources=sources,
                model_used=model_used,
                from_cache=False,
            )
        except Exception as e:
            logger.exception("Failed to save response to ChatHistory: %s", e)

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "from_cache": False,
        "model_used": model_used,
    }