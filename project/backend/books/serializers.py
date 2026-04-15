from rest_framework import serializers
from .models import Book, BookChunk

class BookChunkSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookChunk
        fields = ('id', 'text', 'metadata')

class BookSerializer(serializers.ModelSerializer):
    chunks = BookChunkSerializer(many=True, read_only=True)

    class Meta:
        model = Book
        fields = (
            'id',
            'title',
            'author',
            'description',
            'rating',
            'url',
            'summary',
            'genre',
            'recommendation_logic',
            'created_at',
            'chunks',
        )
