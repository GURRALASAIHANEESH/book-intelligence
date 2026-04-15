# backend/apps/books/models.py

from django.db import models


class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=300, blank=True, default='')
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    num_reviews = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True, default='')
    book_url = models.URLField(max_length=225, unique=True, db_index=True)
    cover_image_url = models.URLField(max_length=500, blank=True, default='')
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    genre = models.CharField(max_length=200, blank=True, default='')
    ai_summary = models.TextField(blank=True, default='')
    ai_genre = models.CharField(max_length=200, blank=True, default='')
    ai_genre_confidence = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    is_embedded = models.BooleanField(default=False, db_index=True)
    is_ai_processed = models.BooleanField(default=False, db_index=True)
    scraped_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['genre']),
            models.Index(fields=['ai_genre']),
            models.Index(fields=['is_embedded']),
            models.Index(fields=['is_ai_processed']),
        ]
        verbose_name_plural = 'books'

    def __str__(self):
        return f"{self.title} by {self.author}"


class BookChunk(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='chunks')
    chunk_index = models.PositiveIntegerField()
    chunk_text = models.TextField()
    chroma_doc_id = models.CharField(max_length=100, unique=True, db_index=True)
    token_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['book', 'chunk_index']
        unique_together = [['book', 'chunk_index']]
        verbose_name_plural = 'book chunks'

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.book.title}"


class RagCache(models.Model):
    question_hash = models.CharField(max_length=64, unique=True, db_index=True)
    question_text = models.TextField()
    answer_text = models.TextField()
    source_book_ids = models.JSONField(default=list)
    model_used = models.CharField(max_length=100, blank=True, default='')
    hit_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    last_accessed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_accessed_at']
        verbose_name_plural = 'rag cache entries'

    def __str__(self):
        return f"Cache({self.question_hash[:8]}...)"


class ChatHistory(models.Model):
    session_id = models.CharField(max_length=100, db_index=True)
    question = models.TextField()
    answer = models.TextField()
    sources = models.JSONField(default=list)
    model_used = models.CharField(max_length=100, blank=True, default='')
    from_cache = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['session_id', 'created_at']
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['created_at']),
        ]
        verbose_name_plural = 'chat history'

    def __str__(self):
        return f"Session {self.session_id} — {self.question[:60]}"