from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=512)
    author = models.CharField(max_length=256, blank=True)
    description = models.TextField(blank=True)
    rating = models.CharField(max_length=64, blank=True)
    url = models.URLField(blank=True)
    summary = models.TextField(blank=True)
    genre = models.CharField(max_length=128, blank=True)
    recommendation_logic = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class BookChunk(models.Model):
    book = models.ForeignKey(Book, related_name='chunks', on_delete=models.CASCADE)
    text = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Chunk {self.pk} for {self.book.title}'
