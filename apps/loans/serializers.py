from rest_framework import serializers
from django.utils import timezone
from .models import Loan
from apps.books.models import Book
from apps.books.serializers import BookListSerializer


class LoanSerializer(serializers.ModelSerializer):
    book = BookListSerializer(read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Loan
        fields = [
            'id', 'book', 'user_email', 'borrowed_at', 'due_date',
            'returned_at', 'status', 'is_overdue'
        ]


class LoanCreateSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

    def validate_book_id(self, value):
        try:
            book = Book.objects.get(id=value)
        except Book.DoesNotExist:
            raise serializers.ValidationError('Book not found')
        
        if not book.is_available:
            raise serializers.ValidationError('Book is not available')
        
        user = self.context['request'].user
        if Loan.objects.filter(user=user, book=book, status=Loan.Status.ACTIVE).exists():
            raise serializers.ValidationError('You already have this book borrowed')
        
        return value

    def create(self, validated_data):
        book = Book.objects.get(id=validated_data['book_id'])
        user = self.context['request'].user
        
        if not book.borrow():
            raise serializers.ValidationError({'book_id': 'Book is not available'})
        
        return Loan.objects.create(user=user, book=book)


class LoanReturnSerializer(serializers.Serializer):
    loan_id = serializers.IntegerField()

    def validate_loan_id(self, value):
        user = self.context['request'].user
        try:
            loan = Loan.objects.get(id=value)
        except Loan.DoesNotExist:
            raise serializers.ValidationError('Loan not found')
        
        if not user.is_admin and loan.user != user:
            raise serializers.ValidationError('You can only return your own books')
        
        if loan.status == Loan.Status.RETURNED:
            raise serializers.ValidationError('Book already returned')
        
        return value
