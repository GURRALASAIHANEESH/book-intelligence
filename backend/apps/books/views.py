# backend/apps/books/views.py

import logging

from celery.result import AsyncResult
from django.conf import settings
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.books.filters import BookFilter
from apps.books.models import Book
from apps.books.serializers import (
    BookDetailSerializer,
    BookListSerializer,
    BookRecommendationResponseSerializer,
    ScrapeRequestSerializer,
    ScrapeResponseSerializer,
)

logger = logging.getLogger(__name__)


class BookListView(ListAPIView):
    queryset = Book.objects.all()
    serializer_class = BookListSerializer
    filterset_class = BookFilter
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['title', 'author', 'genre', 'ai_genre']
    ordering_fields = ['created_at', 'rating', 'title', 'scraped_at']
    ordering = ['-created_at']


class BookDetailView(RetrieveAPIView):
    queryset = Book.objects.prefetch_related('chunks')
    serializer_class = BookDetailSerializer
    lookup_field = 'pk'


class BookRecommendationsView(APIView):
    def get(self, request, pk):
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response(
                {'error': 'Book not found'},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not book.is_embedded:
            return Response(
                {
                    'book_id': pk,
                    'recommendations': [],
                    'message': 'Book has not been embedded yet',
                },
                status=status.HTTP_200_OK,
            )

        try:
            from apps.rag.chroma_client import get_chroma_client

            client = get_chroma_client()
            top_k = getattr(settings, 'RAG_TOP_K', 5)
            similar = client.get_similar_books(book_id=book.id, top_k=top_k)
        except Exception as exc:
            logger.exception(
                'ChromaDB recommendation lookup failed for book pk=%s: %s', pk, exc
            )
            return Response(
                {'error': 'Recommendation service temporarily unavailable'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        recommended_ids = [r['book_id'] for r in similar if r['book_id'] != book.id]
        recommended_books = Book.objects.filter(id__in=recommended_ids)
        book_lookup = {b.id: b for b in recommended_books}

        similarity_lookup = {
            r['book_id']: r['similarity_score']
            for r in similar
            if r['book_id'] != book.id
        }

        recommendations = []
        for book_id, score in similarity_lookup.items():
            rec_book = book_lookup.get(book_id)
            if rec_book is None:
                continue
            recommendations.append({
                'id': rec_book.id,
                'title': rec_book.title,
                'author': rec_book.author,
                'cover_image_url': rec_book.cover_image_url,
                'genre': rec_book.genre,
                'ai_genre': rec_book.ai_genre,
                'rating': rec_book.rating,
                'similarity_score': score,
            })

        recommendations.sort(key=lambda r: r['similarity_score'], reverse=True)

        serializer = BookRecommendationResponseSerializer(data={
            'book_id': book.id,
            'recommendations': recommendations,
        })
        serializer.is_valid(raise_exception=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class BookScrapeView(APIView):
    def post(self, request):
        serializer = ScrapeRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        max_pages = serializer.validated_data.get('max_pages', 10)

        try:
            from celery import current_app

            inspector = current_app.control.inspect()
            active_tasks = inspector.active() or {}
            reserved_tasks = inspector.reserved() or {}

            scrape_task_name = 'apps.scraper.tasks.scrape_and_process_books'

            for worker_tasks in active_tasks.values():
                for task in worker_tasks:
                    if task.get('name') == scrape_task_name:
                        return Response(
                            {
                                'error': 'A scrape job is already in progress',
                                'status': 'conflict',
                            },
                            status=status.HTTP_409_CONFLICT,
                        )

            for worker_tasks in reserved_tasks.values():
                for task in worker_tasks:
                    if task.get('name') == scrape_task_name:
                        return Response(
                            {
                                'error': 'A scrape job is already in progress',
                                'status': 'conflict',
                            },
                            status=status.HTTP_409_CONFLICT,
                        )
        except Exception as exc:
            logger.warning(
                'Could not inspect Celery workers, proceeding with task dispatch: %s',
                exc,
            )

        try:
            from apps.scraper.tasks import scrape_and_process_books

            task = scrape_and_process_books.delay(max_pages=max_pages)
        except Exception as exc:
            logger.exception('Failed to dispatch scrape task: %s', exc)
            return Response(
                {'error': 'Failed to queue scrape job'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        response_serializer = ScrapeResponseSerializer(data={
            'task_id': task.id,
            'status': 'queued',
            'message': f'Scrape job started for {max_pages} pages',
        })
        response_serializer.is_valid(raise_exception=True)

        return Response(response_serializer.data, status=status.HTTP_202_ACCEPTED)


class TaskStatusView(APIView):
    def get(self, request, task_id):
        try:
            result = AsyncResult(task_id)

            result_data = None
            if result.ready():
                if isinstance(result.result, Exception):
                    result_data = str(result.result)
                else:
                    result_data = result.result

            response_data = {
                'task_id': task_id,
                'status': result.status,
                'result': result_data,
            }

            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as exc:
            logger.exception('Failed to retrieve task status for %s: %s', task_id, exc)
            return Response(
                {'error': str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )