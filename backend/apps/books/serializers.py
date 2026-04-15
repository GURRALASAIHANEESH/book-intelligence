# backend/apps/books/serializers.py

from rest_framework import serializers

from apps.books.models import Book


class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            'id',
            'title',
            'author',
            'rating',
            'num_reviews',
            'genre',
            'ai_genre',
            'ai_genre_confidence',
            'cover_image_url',
            'book_url',
            'is_embedded',
            'is_ai_processed',
            'scraped_at',
            'created_at',
        ]
        read_only_fields = fields


class BookDetailSerializer(serializers.ModelSerializer):
    chunk_count = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id',
            'title',
            'author',
            'rating',
            'num_reviews',
            'description',
            'book_url',
            'cover_image_url',
            'price',
            'genre',
            'ai_summary',
            'ai_genre',
            'ai_genre_confidence',
            'is_embedded',
            'is_ai_processed',
            'scraped_at',
            'created_at',
            'updated_at',
            'chunk_count',
        ]
        read_only_fields = fields

    def get_chunk_count(self, obj):
        try:
            return obj.chunks.count()
        except AttributeError:
            return 0


class BookRecommendationSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    author = serializers.CharField(allow_null=True, allow_blank=True, required=False)
    cover_image_url = serializers.CharField(allow_null=True, allow_blank=True, required=False)
    genre = serializers.CharField(allow_null=True, allow_blank=True, required=False)
    ai_genre = serializers.CharField(allow_null=True, allow_blank=True, required=False)
    rating = serializers.DecimalField(max_digits=3, decimal_places=2, allow_null=True, required=False)
    similarity_score = serializers.FloatField()


class BookRecommendationResponseSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()
    recommendations = BookRecommendationSerializer(many=True)


class ScrapeRequestSerializer(serializers.Serializer):
    max_pages = serializers.IntegerField(min_value=1, max_value=50, default=10)


class ScrapeResponseSerializer(serializers.Serializer):
    task_id = serializers.CharField()
    status = serializers.CharField()
    message = serializers.CharField()