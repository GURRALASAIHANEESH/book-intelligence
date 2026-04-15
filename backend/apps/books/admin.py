# backend/apps/books/admin.py

from django.contrib import admin

from .models import Book, BookChunk, RagCache, ChatHistory


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'title', 'author', 'rating', 'genre',
        'ai_genre', 'is_embedded', 'is_ai_processed', 'scraped_at',
    )
    list_filter = ('genre', 'ai_genre', 'is_embedded', 'is_ai_processed')
    search_fields = ('title', 'author', 'genre', 'ai_genre')
    readonly_fields = ('created_at', 'updated_at', 'scraped_at', 'is_embedded', 'is_ai_processed')
    ordering = ('-created_at',)


@admin.register(BookChunk)
class BookChunkAdmin(admin.ModelAdmin):
    list_display = ('id', 'book', 'chunk_index', 'token_count', 'chroma_doc_id', 'created_at')
    list_filter = ('book',)
    search_fields = ('book__title', 'chunk_text')
    readonly_fields = ('created_at', 'chroma_doc_id')


@admin.register(RagCache)
class RagCacheAdmin(admin.ModelAdmin):
    list_display = (
        'question_hash', 'question_text_preview', 'model_used',
        'hit_count', 'created_at', 'last_accessed_at',
    )
    readonly_fields = ('question_hash', 'created_at', 'last_accessed_at', 'hit_count')
    search_fields = ('question_text', 'answer_text')

    @admin.display(description='Question Text')
    def question_text_preview(self, obj):
        return obj.question_text[:80]


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'question_preview', 'model_used', 'from_cache', 'created_at')
    list_filter = ('from_cache', 'model_used')
    search_fields = ('session_id', 'question', 'answer')
    readonly_fields = ('created_at',)

    @admin.display(description='Question')
    def question_preview(self, obj):
        return obj.question[:60]