import django_filters
from .models import Book


class BookFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(lookup_expr='icontains')
    author = django_filters.CharFilter(lookup_expr='icontains')
    genre = django_filters.ChoiceFilter(choices=Book.Genre.choices)
    is_available = django_filters.BooleanFilter(method='filter_available')
    min_pages = django_filters.NumberFilter(field_name='page_count', lookup_expr='gte')
    max_pages = django_filters.NumberFilter(field_name='page_count', lookup_expr='lte')
    published_after = django_filters.DateFilter(field_name='published_date', lookup_expr='gte')
    published_before = django_filters.DateFilter(field_name='published_date', lookup_expr='lte')

    class Meta:
        model = Book
        fields = ['title', 'author', 'genre', 'isbn', 'language']

    def filter_available(self, queryset, name, value):
        if value:
            return queryset.filter(available_copies__gt=0)
        return queryset.filter(available_copies=0)
