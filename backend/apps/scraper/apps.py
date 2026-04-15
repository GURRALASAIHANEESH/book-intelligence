# backend/apps/scraper/apps.py
from django.apps import AppConfig


class ScraperConfig(AppConfig):
    name = 'apps.scraper'
    verbose_name = 'Scraper'
    default_auto_field = 'django.db.models.BigAutoField'