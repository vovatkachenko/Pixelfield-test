import pytest
from django.contrib.auth import get_user_model
from apps.users.serializers import UserCreateSerializer, UserSerializer
from apps.books.serializers import BookSerializer, BookCreateSerializer
from apps.loans.serializers import LoanCreateSerializer
from tests.factories import UserFactory, BookFactory, LoanFactory

User = get_user_model()


@pytest.mark.django_db
class TestUserSerializers:
    def test_user_create_serializer_valid(self):
        data = {
            'email': 'newuser@example.com',
            'password': 'StrongPass123!',
            'password_confirm': 'StrongPass123!',
            'first_name': 'New',
            'last_name': 'User'
        }
        serializer = UserCreateSerializer(data=data)
        assert serializer.is_valid()
        user = serializer.save()
        assert user.email == 'newuser@example.com'

    def test_user_create_serializer_password_mismatch(self):
        data = {
            'email': 'newuser@example.com',
            'password': 'StrongPass123!',
            'password_confirm': 'DifferentPass123!',
            'first_name': 'New',
            'last_name': 'User'
        }
        serializer = UserCreateSerializer(data=data)
        assert not serializer.is_valid()
        assert 'password_confirm' in serializer.errors

    def test_user_serializer_output(self):
        user = UserFactory()
        serializer = UserSerializer(user)
        assert 'email' in serializer.data
        assert 'password' not in serializer.data


@pytest.mark.django_db
class TestBookSerializers:
    def test_book_create_serializer(self):
        data = {
            'title': 'Test Book',
            'author': 'Test Author',
            'isbn': '1234567890123',
            'page_count': 200,
            'total_copies': 5
        }
        serializer = BookCreateSerializer(data=data)
        assert serializer.is_valid()
        book = serializer.save()
        assert book.available_copies == 5

    def test_book_serializer_is_available(self):
        book = BookFactory(available_copies=1)
        serializer = BookSerializer(book)
        assert serializer.data['is_available'] is True


@pytest.mark.django_db
class TestLoanSerializers:
    def test_loan_create_serializer_valid(self):
        user = UserFactory()
        book = BookFactory()
        
        class MockRequest:
            def __init__(self, user):
                self.user = user
        
        serializer = LoanCreateSerializer(
            data={'book_id': book.id},
            context={'request': MockRequest(user)}
        )
        assert serializer.is_valid()

    def test_loan_create_serializer_book_unavailable(self):
        user = UserFactory()
        book = BookFactory(available_copies=0)
        
        class MockRequest:
            def __init__(self, user):
                self.user = user
        
        serializer = LoanCreateSerializer(
            data={'book_id': book.id},
            context={'request': MockRequest(user)}
        )
        assert not serializer.is_valid()
