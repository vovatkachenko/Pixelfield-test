import pytest
from django.contrib.auth import get_user_model
from apps.books.models import Book
from apps.loans.models import Loan
from tests.factories import UserFactory, AdminFactory, BookFactory, LoanFactory

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        assert user.email == 'test@example.com'
        assert user.check_password('testpass123')
        assert user.role == User.Role.USER
        assert not user.is_admin

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            email='admin@example.com',
            password='adminpass123'
        )
        assert user.is_staff
        assert user.is_superuser
        assert user.role == User.Role.ADMIN
        assert user.is_admin

    def test_user_str(self):
        user = UserFactory()
        assert str(user) == user.email


@pytest.mark.django_db
class TestBookModel:
    def test_create_book(self):
        book = BookFactory()
        assert book.is_available
        assert book.available_copies == book.total_copies

    def test_borrow_book(self):
        book = BookFactory(total_copies=2, available_copies=2)
        assert book.borrow()
        assert book.available_copies == 1
        assert book.borrow()
        assert book.available_copies == 0
        assert not book.borrow()

    def test_return_book(self):
        book = BookFactory(total_copies=2, available_copies=0)
        assert book.return_book()
        assert book.available_copies == 1
        assert book.return_book()
        assert book.available_copies == 2
        assert not book.return_book()

    def test_book_str(self):
        book = BookFactory(title='Test Book', author='Test Author')
        assert str(book) == 'Test Book by Test Author'


@pytest.mark.django_db
class TestLoanModel:
    def test_create_loan(self):
        loan = LoanFactory()
        assert loan.status == Loan.Status.ACTIVE
        assert loan.due_date is not None

    def test_return_loan(self):
        book = BookFactory(available_copies=0)
        loan = LoanFactory(book=book)
        loan.return_book()
        assert loan.status == Loan.Status.RETURNED
        assert loan.returned_at is not None
        assert book.available_copies == 1

    def test_loan_str(self):
        loan = LoanFactory()
        assert loan.user.email in str(loan)
        assert loan.book.title in str(loan)
