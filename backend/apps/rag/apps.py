# backend/apps/rag/apps.py
from django.apps import AppConfig


class RagConfig(AppConfig):
    name = "apps.rag"
    verbose_name = "RAG Pipeline"
    default_auto_field = "django.db.models.BigAutoField"