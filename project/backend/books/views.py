import logging

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Book
from .serializers import BookSerializer
from .services import BookProcessingService

logger = logging.getLogger(__name__)
service = BookProcessingService()

class BookListCreateView(APIView):
    def get(self, request):
        books = Book.objects.order_by('-created_at')
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

    def post(self, request):
        query = request.data.get('query') or request.data.get('url') or request.data.get('title')
        if not query:
            return Response({'detail': 'Provide query, title, or url to upload a book.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            book = service.collect_and_process(query)
        except Exception as exc:
            logger.exception('Book upload failed')
            return Response({'detail': 'Failed to upload book.', 'error': str(exc)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        serializer = BookSerializer(book)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class BookDetailView(generics.RetrieveAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

class BookRecommendationView(APIView):
    def get(self, request, pk):
        book = get_object_or_404(Book, pk=pk)
        related = service.recommend_related_books(book)
        serializer = BookSerializer(related, many=True)
        return Response(serializer.data)

class BookQueryView(APIView):
    def post(self, request):
        question = request.data.get('question')
        book_id = request.data.get('book_id')
        if not question:
            return Response({'detail': 'Question is required.'}, status=status.HTTP_400_BAD_REQUEST)

        answer = service.answer_question(question, book_id=book_id)
        return Response(answer)
