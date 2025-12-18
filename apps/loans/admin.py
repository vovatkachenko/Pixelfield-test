from django.contrib import admin
from .models import Loan


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ['user', 'book', 'borrowed_at', 'due_date', 'status']
    list_filter = ['status', 'borrowed_at', 'due_date']
    search_fields = ['user__email', 'book__title']
    ordering = ['-borrowed_at']
    readonly_fields = ['borrowed_at']
    raw_id_fields = ['user', 'book']
