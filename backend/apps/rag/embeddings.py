# backend/apps/rag/embeddings.py

import threading

from django.conf import settings

_model = None
_model_lock = threading.Lock()


def get_embedding_model():
    global _model

    if _model is not None:
        return _model

    with _model_lock:
        if _model is not None:
            return _model

        try:
            from sentence_transformers import SentenceTransformer

            _model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
        except Exception as exc:
            raise RuntimeError(
                f"Failed to load SentenceTransformer model "
                f"'{settings.EMBEDDING_MODEL_NAME}': {exc}"
            ) from exc

    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not isinstance(texts, list) or len(texts) == 0:
        raise ValueError("texts must be a non-empty list of strings")

    model = get_embedding_model()

    try:
        embeddings = model.encode(
            texts,
            batch_size=32,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
    except Exception as exc:
        raise RuntimeError(f"Embedding encoding failed: {exc}") from exc

    return embeddings.tolist()


def embed_single(text: str) -> list[float]:
    if not text:
        raise ValueError("text must be a non-empty string")

    return embed_texts([text])[0]