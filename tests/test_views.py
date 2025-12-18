import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from tests.factories import UserFactory, AdminFactory, BookFactory, LoanFactory

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return UserFactory()


@pytest.fixture
def admin():
    return AdminFactory()


@pytest.fixture
def authenticated_client(api_client, user):
    from rest_framework.test import APIClient as _APIClient
    client = _APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def admin_client(api_client, admin):
    from rest_framework.test import APIClient as _APIClient
    client = _APIClient()
    client.force_authenticate(user=admin)
    return client


@pytest.mark.django_db
class TestAuthEndpoints:
    def test_user_registration(self, api_client):
        url = reverse('user-list')
        data = {
            'email': 'newuser@example.com',
            'password': 'StrongPass123!',
            'password_confirm': 'StrongPass123!',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(email='newuser@example.com').exists()

    def test_token_obtain(self, api_client, user):
        user.set_password('testpass123')
        user.save()
        url = reverse('token_obtain_pair')
        response = api_client.post(url, {'email': user.email, 'password': 'testpass123'})
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data


@pytest.mark.django_db
class TestBookEndpoints:
    def test_list_books_anonymous(self, api_client):
        BookFactory.create_batch(3)
        url = reverse('book-list')
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 3

    def test_create_book_admin(self, admin_client):
        url = reverse('book-list')
        data = {
            'title': 'New Book',
            'author': 'Author Name',
            'isbn': '1234567890123',
            'page_count': 200,
            'total_copies': 3
        }
        response = admin_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED

    def test_create_book_user_forbidden(self, authenticated_client):
        url = reverse('book-list')
        data = {
            'title': 'New Book',
            'author': 'Author Name',
            'isbn': '1234567890123',
            'page_count': 200
        }
        response = authenticated_client.post(url, data)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_filter_books_by_author(self, api_client):
        BookFactory(author='John Doe')
        BookFactory(author='Jane Smith')
        url = reverse('book-list')
        response = api_client.get(url, {'author': 'John'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1

    def test_search_books(self, api_client):
        BookFactory(title='Python Programming')
        BookFactory(title='Java Basics')
        url = reverse('book-list')
        response = api_client.get(url, {'search': 'Python'})
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1


@pytest.mark.django_db
class TestLoanEndpoints:
    def test_borrow_book(self, authenticated_client, user):
        book = BookFactory()
        url = reverse('loan-borrow')
        response = authenticated_client.post(url, {'book_id': book.id})
        assert response.status_code == status.HTTP_201_CREATED
        book.refresh_from_db()
        assert book.available_copies == 2

    def test_borrow_unavailable_book(self, authenticated_client):
        book = BookFactory(available_copies=0)
        url = reverse('loan-borrow')
        response = authenticated_client.post(url, {'book_id': book.id})
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_return_book(self, authenticated_client, user):
        book = BookFactory(available_copies=2)
        loan = LoanFactory(user=user, book=book)
        book.available_copies = 2
        book.save()
        
        url = reverse('loan-return-book')
        response = authenticated_client.post(url, {'loan_id': loan.id})
        assert response.status_code == status.HTTP_200_OK
        book.refresh_from_db()
        assert book.available_copies == 3

    def test_my_loans(self, authenticated_client, user):
        LoanFactory.create_batch(2, user=user)
        LoanFactory()
        url = reverse('loan-my-loans')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_borrow_anonymous_forbidden(self, api_client):
        book = BookFactory()
        url = reverse('loan-borrow')
        response = api_client.post(url, {'book_id': book.id})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserEndpoints:
    def test_get_current_user(self, authenticated_client, user):
        url = reverse('user-me')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == user.email

    def test_update_current_user(self, authenticated_client, user):
        url = reverse('user-me')
        response = authenticated_client.patch(url, {'first_name': 'Updated'})
        assert response.status_code == status.HTTP_200_OK
        user.refresh_from_db()
        assert user.first_name == 'Updated'

    def test_list_users_admin_only(self, admin_client, authenticated_client):
        UserFactory.create_batch(3)
        url = reverse('user-list')
        
        admin_response = admin_client.get(url)
        assert admin_response.status_code == status.HTTP_200_OK
        
        user_response = authenticated_client.get(url)
        assert user_response.status_code == status.HTTP_403_FORBIDDEN
