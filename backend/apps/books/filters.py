# backend/apps/books/filters.py

import django_filters

from apps.books.models import Book


class BookFilter(django_filters.FilterSet):
    genre = django_filters.CharFilter(lookup_expr='icontains')
    ai_genre = django_filters.CharFilter(lookup_expr='icontains')
    author = django_filters.CharFilter(lookup_expr='icontains')
    title = django_filters.CharFilter(lookup_expr='icontains')
    min_rating = django_filters.NumberFilter(field_name='rating', lookup_expr='gte')
    max_rating = django_filters.NumberFilter(field_name='rating', lookup_expr='lte')
    is_embedded = django_filters.BooleanFilter()
    is_ai_processed = django_filters.BooleanFilter()
    scraped_after = django_filters.DateTimeFilter(field_name='scraped_at', lookup_expr='gte')

    class Meta:
        model = Book
        fields = [
            'genre',
            'ai_genre',
            'author',
            'title',
            'min_rating',
            'max_rating',
            'is_embedded',
            'is_ai_processed',
            'scraped_after',
        ]