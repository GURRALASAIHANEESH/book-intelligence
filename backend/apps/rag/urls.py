# backend/apps/rag/urls.py
from django.urls import path
from apps.rag.views import RagQueryView, ChatHistoryView

app_name = 'rag'

urlpatterns = [
    path('query/', RagQueryView.as_view(), name='rag-query'),
    path('history/<str:session_id>/', ChatHistoryView.as_view(), name='chat-history'),
]