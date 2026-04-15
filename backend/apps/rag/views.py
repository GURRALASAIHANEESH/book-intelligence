# backend/apps/rag/views.py
import logging

from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.books.models import ChatHistory
from apps.rag.pipeline import query_rag

logger = logging.getLogger(__name__)


class RagQueryView(APIView):

    def post(self, request):
        question = request.data.get("question")

        if not question or not str(question).strip():
            return Response(
                {"error": "question field is required and cannot be blank"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        question = str(question).strip()

        if len(question) > 1000:
            return Response(
                {"error": "question must be 1000 characters or fewer"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        top_k = request.data.get("top_k", settings.RAG_TOP_K)
        if top_k is not None:
            try:
                top_k = int(top_k)
            except (TypeError, ValueError):
                return Response(
                    {"error": "top_k must be an integer between 1 and 20"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if top_k < 1 or top_k > 20:
                return Response(
                    {"error": "top_k must be an integer between 1 and 20"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        session_id = request.data.get("session_id")

        try:
            result = query_rag(
                question=question,
                session_id=session_id,
                top_k=top_k,
            )
            return Response(result, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except RuntimeError as e:
            logger.exception("AI service error during RAG query: %s", e)
            return Response(
                {"error": "AI service temporarily unavailable. Please try again."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception as e:
            logger.exception("Unexpected error during RAG query: %s", e)
            return Response(
                {"error": "An unexpected error occurred"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ChatHistoryView(APIView):

    def get(self, request, session_id):
        try:
            entries = ChatHistory.objects.filter(
                session_id=session_id
            ).order_by("created_at")

            if not entries.exists():
                return Response(
                    {
                        "session_id": session_id,
                        "messages": [],
                        "count": 0,
                    },
                    status=status.HTTP_200_OK,
                )

            messages = [
                {
                    "id": entry.id,
                    "question": entry.question,
                    "answer": entry.answer,
                    "sources": entry.sources,
                    "model_used": entry.model_used,
                    "from_cache": entry.from_cache,
                    "created_at": entry.created_at.isoformat(),
                }
                for entry in entries
            ]

            return Response(
                {
                    "session_id": session_id,
                    "messages": messages,
                    "count": len(messages),
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            logger.exception(
                "Failed to retrieve chat history for session %s: %s",
                session_id,
                e,
            )
            return Response(
                {"error": "Failed to retrieve chat history"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )