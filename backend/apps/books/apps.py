# backend/apps/books/apps.py

from django.apps import AppConfig


class BooksConfig(AppConfig):
    name = 'apps.books'
    verbose_name = 'Books'
    default_auto_field = 'django.db.models.BigAutoField'