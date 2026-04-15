# backend/config/settings/development.py

from .base import *
from decouple import config

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='127.0.0.1'),
        'PORT': config('DB_PORT', default='3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
        },
    }
}

CORS_ALLOW_ALL_ORIGINS = True

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {name} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'apps.books': {
            'level': 'DEBUG',
            'handlers': ['console'],
            'propagate': False,
        },
        'apps.rag': {
            'level': 'DEBUG',
            'handlers': ['console'],
            'propagate': False,
        },
        'apps.scraper': {
            'level': 'DEBUG',
            'handlers': ['console'],
            'propagate': False,
        },
        'celery': {
            'level': 'INFO',
            'handlers': ['console'],
            'propagate': False,
        },
    },
    'root': {
        'level': 'WARNING',
        'handlers': ['console'],
    },
}

CHROMA_PERSIST_DIR = BASE_DIR / 'chroma_store'

EMBEDDING_MODEL_NAME = 'all-MiniLM-L6-v2'

LLM_PROVIDER = 'openai'

OPENAI_API_KEY = config('OPENAI_API_KEY', default='')
OPENAI_MODEL = 'gpt-4o-mini'

ANTHROPIC_API_KEY = config('ANTHROPIC_API_KEY', default='')
ANTHROPIC_MODEL = 'claude-3-haiku-20240307'

RAG_TOP_K = 5
RAG_CHUNK_SIZE = 200
RAG_CHUNK_OVERLAP = 50

SCRAPE_MAX_PAGES = 10

CACHE_TTL_RAG = 60 * 60 * 24