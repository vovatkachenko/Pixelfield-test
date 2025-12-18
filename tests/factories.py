import factory
from django.contrib.auth import get_user_model
from apps.books.models import Book
from apps.loans.models import Loan

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f'user{n}@example.com')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    password = factory.PostGenerationMethodCall('set_password', 'testpass123')
    is_active = True


class AdminFactory(UserFactory):
    role = User.Role.ADMIN
    is_staff = True


class BookFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Book

    title = factory.Faker('sentence', nb_words=4)
    author = factory.Faker('name')
    isbn = factory.Sequence(lambda n: f'{1000000000 + n:013d}')
    description = factory.Faker('paragraph')
    genre = Book.Genre.FICTION
    page_count = factory.Faker('random_int', min=100, max=1000)
    total_copies = 3
    available_copies = 3


class LoanFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Loan

    user = factory.SubFactory(UserFactory)
    book = factory.SubFactory(BookFactory)
