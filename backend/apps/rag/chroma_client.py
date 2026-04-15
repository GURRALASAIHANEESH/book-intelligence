# backend/apps/rag/chroma_client.py

import threading

_client = None
_collection = None
_chroma_lock = threading.Lock()

COLLECTION_NAME = "book_embeddings"


class ChromaBookClient:

    def __init__(self, persist_dir: str):
        try:
            import chromadb

            self._db = chromadb.PersistentClient(path=persist_dir)
            self._collection = self._db.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as exc:
            raise RuntimeError(
                f"Failed to initialize ChromaDB at '{persist_dir}': {exc}"
            ) from exc

    def upsert_book_chunks(
        self,
        book_id: int,
        chunks: list[dict],
        embeddings: list[list[float]],
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError(
                f"Mismatch between chunks ({len(chunks)}) and "
                f"embeddings ({len(embeddings)}) count"
            )

        ids = [c['chroma_doc_id'] for c in chunks]
        documents = [c['chunk_text'] for c in chunks]
        metadatas = [
            {
                "book_id": book_id,
                "chunk_index": c['chunk_index'],
                "token_count": c['token_count'],
            }
            for c in chunks
        ]

        try:
            self._collection.upsert(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas,
            )
        except Exception as exc:
            raise RuntimeError(
                f"ChromaDB upsert failed for book_id={book_id}: {exc}"
            ) from exc

    def get_similar_books(self, book_id: int, top_k: int = 5) -> list[dict]:
        try:
            result = self._collection.get(
                where={"book_id": book_id},
                include=["embeddings"],
            )
        except Exception as exc:
            raise RuntimeError(
                f"ChromaDB get failed for book_id={book_id}: {exc}"
            ) from exc

        if not result["ids"]:
            return []

        book_embeddings = result["embeddings"]
        num_chunks = len(book_embeddings)
        embedding_dim = len(book_embeddings[0])

        centroid = [
            sum(book_embeddings[i][j] for i in range(num_chunks)) / num_chunks
            for j in range(embedding_dim)
        ]

        try:
            query_result = self._collection.query(
                query_embeddings=[centroid],
                n_results=top_k + 1,
                include=["metadatas", "distances"],
            )
        except Exception as exc:
            raise RuntimeError(
                f"ChromaDB query failed for similar books to "
                f"book_id={book_id}: {exc}"
            ) from exc

        metadatas = query_result["metadatas"][0]
        distances = query_result["distances"][0]

        min_distances: dict[int, float] = {}

        for metadata, distance in zip(metadatas, distances):
            rec_book_id = metadata["book_id"]

            if rec_book_id == book_id:
                continue

            if rec_book_id not in min_distances or distance < min_distances[rec_book_id]:
                min_distances[rec_book_id] = distance

        recommendations = [
            {
                "book_id": rec_id,
                "similarity_score": 1.0 - dist,
            }
            for rec_id, dist in min_distances.items()
        ]

        recommendations.sort(key=lambda r: r["similarity_score"], reverse=True)

        return recommendations[:top_k]

    def delete_book_chunks(self, book_id: int) -> None:
        try:
            self._collection.delete(where={"book_id": book_id})
        except Exception as exc:
            raise RuntimeError(
                f"ChromaDB delete failed for book_id={book_id}: {exc}"
            ) from exc

    def get_collection_count(self) -> int:
        return self._collection.count()


def get_chroma_client() -> ChromaBookClient:
    global _client

    if _client is not None:
        return _client

    with _chroma_lock:
        if _client is not None:
            return _client

        try:
            from django.conf import settings

            persist_dir = str(settings.CHROMA_PERSIST_DIR)
            _client = ChromaBookClient(persist_dir)
        except Exception as exc:
            raise RuntimeError(
                f"Failed to initialize ChromaBookClient singleton: {exc}"
            ) from exc

    return _client