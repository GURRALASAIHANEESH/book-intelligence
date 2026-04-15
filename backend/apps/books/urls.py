# backend/apps/books/urls.py
from django.urls import path
from apps.books.views import (
    BookListView,
    BookDetailView,
    BookRecommendationsView,
)

app_name = 'books'

urlpatterns = [
    path('', BookListView.as_view(), name='book-list'),
    path('<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('<int:pk>/recommendations/', BookRecommendationsView.as_view(), name='book-recommendations'),
]