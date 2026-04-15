from django.urls import path
from .views import BookListCreateView, BookDetailView, BookRecommendationView, BookQueryView

urlpatterns = [
    path('', BookListCreateView.as_view(), name='book-list'),
    path('upload/', BookListCreateView.as_view(), name='book-upload'),
    path('query/', BookQueryView.as_view(), name='book-query'),
    path('<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('<int:pk>/recommendations/', BookRecommendationView.as_view(), name='book-recommendations'),
]
