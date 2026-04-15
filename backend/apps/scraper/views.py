# backend/apps/scraper/views.py
import logging

from celery.result import AsyncResult
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view
from rest_framework import status
from django.utils import timezone

from apps.scraper.tasks import scrape_and_process_books
from config.celery import app as celery_app

logger = logging.getLogger(__name__)


class ScrapeView(APIView):
    def post(self, request):
        max_pages = int(request.data.get('max_pages', 5))
        if max_pages < 1 or max_pages > 50:
            return Response(
                {'error': 'max_pages must be between 1 and 50'},
                status=status.HTTP_400_BAD_REQUEST
            )
        task = scrape_and_process_books.delay(max_pages)
        return Response({
            'task_id': task.id,
            'status': 'queued',
            'message': f'Scrape job started for {max_pages} pages'
        }, status=status.HTTP_202_ACCEPTED)


class TaskStatusView(APIView):
    def get(self, request, task_id):
        result = AsyncResult(task_id, app=celery_app)
        return Response({
            'task_id': task_id,
            'status': result.status,
            'result': result.result if result.status == 'SUCCESS' else None,
        })


@api_view(['GET'])
def health_check(request):
    return Response({
        'status': 'ok',
        'timestamp': timezone.now().isoformat()
    })