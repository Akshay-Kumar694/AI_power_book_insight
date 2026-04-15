from django.contrib import admin
from .models import Book, BookChunk

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'rating', 'genre', 'created_at')
    search_fields = ('title', 'author', 'description', 'genre')

@admin.register(BookChunk)
class BookChunkAdmin(admin.ModelAdmin):
    list_display = ('book', 'created_at')
    search_fields = ('text',)
