from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Loan
from .serializers import LoanSerializer, LoanCreateSerializer, LoanReturnSerializer
from apps.core.permissions import IsAdmin, IsOwnerOrAdmin


class LoanViewSet(viewsets.ModelViewSet):
    serializer_class = LoanSerializer
    http_method_names = ['get', 'post']

    def get_permissions(self):
        if self.action == 'list':
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Loan.objects.select_related('book', 'user').all()
        return Loan.objects.select_related('book', 'user').filter(user=user)

    def get_serializer_class(self):
        if self.action == 'borrow':
            return LoanCreateSerializer
        if self.action == 'return_book':
            return LoanReturnSerializer
        return LoanSerializer

    @action(detail=False, methods=['post'])
    def borrow(self, request):
        serializer = LoanCreateSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        loan = serializer.save()
        return Response(LoanSerializer(loan).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='return')
    def return_book(self, request):
        serializer = LoanReturnSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        loan = Loan.objects.get(id=serializer.validated_data['loan_id'])
        loan.return_book()
        return Response(LoanSerializer(loan).data)

    @action(detail=False, methods=['get'])
    def my_loans(self, request):
        loans = Loan.objects.filter(user=request.user).select_related('book')
        serializer = LoanSerializer(loans, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def active(self, request):
        queryset = self.get_queryset().filter(status=Loan.Status.ACTIVE)
        serializer = LoanSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def overdue(self, request):
        if not request.user.is_admin:
            return Response({'detail': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        from django.utils import timezone
        queryset = Loan.objects.filter(
            status=Loan.Status.ACTIVE,
            due_date__lt=timezone.now()
        ).select_related('book', 'user')
        serializer = LoanSerializer(queryset, many=True)
        return Response(serializer.data)
