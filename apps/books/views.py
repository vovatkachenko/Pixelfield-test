from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Book
from .serializers import BookSerializer, BookListSerializer, BookCreateSerializer
from .filters import BookFilter
from apps.core.permissions import IsAdminOrReadOnly


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    filterset_class = BookFilter
    search_fields = ['title', 'author', 'isbn', 'description']
    ordering_fields = ['title', 'author', 'published_date', 'page_count', 'created_at']
    ordering = ['title']
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        if self.action == 'list':
            return BookListSerializer
        if self.action == 'create':
            return BookCreateSerializer
        return BookSerializer
