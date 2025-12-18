from rest_framework import serializers
from .models import Book


class BookSerializer(serializers.ModelSerializer):
    is_available = serializers.BooleanField(read_only=True)

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'isbn', 'description', 'genre',
            'page_count', 'published_date', 'publisher', 'language',
            'total_copies', 'available_copies', 'is_available', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'available_copies']


class BookListSerializer(serializers.ModelSerializer):
    is_available = serializers.BooleanField(read_only=True)

    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'isbn', 'genre', 'is_available']


class BookCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            'title', 'author', 'isbn', 'description', 'genre',
            'page_count', 'published_date', 'publisher', 'language', 'total_copies'
        ]

    def create(self, validated_data):
        validated_data['available_copies'] = validated_data.get('total_copies', 1)
        return super().create(validated_data)
