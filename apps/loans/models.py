from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class Loan(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        RETURNED = 'returned', 'Returned'
        OVERDUE = 'overdue', 'Overdue'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='loans'
    )
    book = models.ForeignKey(
        'books.Book',
        on_delete=models.CASCADE,
        related_name='loans'
    )
    borrowed_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    returned_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ['-borrowed_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['book', 'status']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.book.title}"

    def save(self, *args, **kwargs):
        if not self.due_date:
            self.due_date = timezone.now() + timedelta(days=14)
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        if self.status == self.Status.RETURNED:
            return False
        return timezone.now() > self.due_date

    def return_book(self):
        if self.status != self.Status.RETURNED:
            self.returned_at = timezone.now()
            self.status = self.Status.RETURNED
            self.book.return_book()
            self.save()
            return True
        return False
