# backend/config/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/books/', include('apps.books.urls')),
    path('api/v1/rag/', include('apps.rag.urls')),
    path('api/v1/', include('apps.scraper.urls')),
]