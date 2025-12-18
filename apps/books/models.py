from django.db import models
from django.core.validators import MinValueValidator, RegexValidator


class Book(models.Model):
    class Genre(models.TextChoices):
        FICTION = 'fiction', 'Fiction'
        NON_FICTION = 'non_fiction', 'Non-Fiction'
        SCIENCE = 'science', 'Science'
        HISTORY = 'history', 'History'
        BIOGRAPHY = 'biography', 'Biography'
        FANTASY = 'fantasy', 'Fantasy'
        MYSTERY = 'mystery', 'Mystery'
        ROMANCE = 'romance', 'Romance'
        OTHER = 'other', 'Other'

    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(
        max_length=13,
        unique=True,
        validators=[RegexValidator(r'^\d{10}(\d{3})?$', 'ISBN must be 10 or 13 digits')]
    )
    description = models.TextField(blank=True)
    genre = models.CharField(max_length=20, choices=Genre.choices, default=Genre.OTHER)
    page_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    published_date = models.DateField(null=True, blank=True)
    publisher = models.CharField(max_length=255, blank=True)
    language = models.CharField(max_length=50, default='English')
    total_copies = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    available_copies = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']
        indexes = [
            models.Index(fields=['isbn']),
            models.Index(fields=['title']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return f"{self.title} by {self.author}"

    @property
    def is_available(self):
        return self.available_copies > 0

    def borrow(self):
        if self.available_copies > 0:
            self.available_copies -= 1
            self.save()
            return True
        return False

    def return_book(self):
        if self.available_copies < self.total_copies:
            self.available_copies += 1
            self.save()
            return True
        return False
