# backend/apps/rag/chunker.py

from django.conf import settings


def build_book_text(book) -> str:
    sections = [f"Title: {book.title}"]

    if book.author:
        sections.append(f"Author: {book.author}")

    if book.genre:
        sections.append(f"Genre: {book.genre}")

    if book.price is not None:
        sections.append(f"Price: {book.price}")

    if book.rating is not None:
        sections.append(f"Rating: {book.rating} out of 5")

    if book.description:
        sections.append(f"Description: {book.description}")

    if book.ai_summary:
        sections.append(f"AI Summary: {book.ai_summary}")

    return "\n\n".join(sections)


def tokenize(text: str) -> list[str]:
    return [token for token in text.split() if token]


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if chunk_size <= overlap:
        raise ValueError(
            f"chunk_size ({chunk_size}) must be greater than overlap ({overlap})"
        )

    tokens = tokenize(text)

    if len(tokens) <= chunk_size:
        return [text]

    chunks = []
    step = chunk_size - overlap
    start = 0

    while start < len(tokens):
        end = start + chunk_size
        window = tokens[start:end]
        chunks.append(" ".join(window))

        if end >= len(tokens):
            break

        start += step

    return chunks


def chunk_book(book) -> list[dict]:
    chunk_size = getattr(settings, 'RAG_CHUNK_SIZE', 200)
    overlap = getattr(settings, 'RAG_CHUNK_OVERLAP', 50)

    text = build_book_text(book)
    chunks = chunk_text(text, chunk_size, overlap)

    result = []
    for chunk_index, chunk_str in enumerate(chunks):
        result.append({
            "chunk_index": chunk_index,
            "chunk_text": chunk_str,
            "token_count": len(tokenize(chunk_str)),
            "chroma_doc_id": f"book_{book.id}_chunk_{chunk_index}",
        })

    return result