# backend/apps/scraper/normalizer.py
import logging

logger = logging.getLogger(__name__)

RATING_MAP = {"One": 1.0, "Two": 2.0, "Three": 3.0, "Four": 4.0, "Five": 5.0}


def parse_rating(rating_class: str) -> float | None:
    if not rating_class:
        return None
    for word in rating_class.split():
        if word in RATING_MAP:
            return RATING_MAP[word]
    return None


def parse_price(price_str: str) -> "Decimal | None":
    from decimal import Decimal, InvalidOperation

    if not price_str:
        return None
    try:
        cleaned = price_str.strip().lstrip("£$€").strip()
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def normalize_book(raw: dict) -> dict | None:
    title = raw.get("title", "").strip()
    if not title:
        return None

    book_url = raw.get("book_url", "")
    if not book_url or not book_url.startswith("http"):
        logger.warning("Skipping book with invalid URL: %s", book_url)
        return None

    rating = parse_rating(raw.get("rating_class", ""))
    price = parse_price(raw.get("price_str", ""))

    try:
        num_reviews = int(raw.get("num_reviews", 0))
    except (ValueError, TypeError):
        num_reviews = 0

    description = raw.get("description", "").strip()
    genre = raw.get("genre", "").strip()
    cover_image_url = raw.get("cover_src", "")

    return {
        "title": title,
        "author": "",
        "rating": rating,
        "num_reviews": num_reviews,
        "description": description,
        "book_url": book_url,
        "cover_image_url": cover_image_url,
        "price": price,
        "genre": genre,
    }


def bulk_upsert_books(raw_list: list[dict]) -> tuple[int, int]:
    from django.utils import timezone

    from apps.books.models import Book

    created_count = 0
    updated_count = 0

    for raw in raw_list:
        try:
            normalized = normalize_book(raw)
            if normalized is None:
                continue

            book_url = normalized.pop("book_url")
            _, created = Book.objects.update_or_create(
                book_url=book_url,
                defaults={
                    **normalized,
                    "book_url": book_url,
                    "scraped_at": timezone.now(),
                },
            )

            if created:
                created_count += 1
            else:
                updated_count += 1
        except Exception:
            logger.exception(
                "Failed to upsert book: %s", raw.get("title", "unknown")
            )
            continue

    return created_count, updated_count