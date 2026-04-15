# backend/apps/scraper/urls.py
from django.urls import path
from apps.scraper.views import ScrapeView, TaskStatusView, health_check

urlpatterns = [
    path('books/scrape/', ScrapeView.as_view(), name='book-scrape'),
    path('tasks/<str:task_id>/', TaskStatusView.as_view(), name='task-status'),
    path('health/', health_check, name='health-check'),
]