from rest_framework import generics
from rest_framework.permissions import IsAdminUser
from .models import MonthlySheet, ExpenseHead, SubExpenseHead, ExpenseItem
from .serializers import (
    MonthlySheetSerializer,
    ExpenseHeadTotalSerializer,  # CORRECTED: Use the new name
    SubExpenseHeadSerializer,
    ExpenseItemSerializer
)
from django.db.models import Prefetch

class MonthlySheetListCreateAPIView(generics.ListCreateAPIView):
    queryset = MonthlySheet.objects.all().order_by('-year', '-month').prefetch_related(
        Prefetch('sub_heads_in_sheet', queryset=SubExpenseHead.objects.all().prefetch_related('items'))
    )
    serializer_class = MonthlySheetSerializer
    permission_classes = [IsAdminUser]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class MonthlySheetRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MonthlySheet.objects.all().prefetch_related(
        Prefetch('sub_heads_in_sheet', queryset=SubExpenseHead.objects.all().prefetch_related('items'))
    )
    serializer_class = MonthlySheetSerializer
    permission_classes = [IsAdminUser]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class ExpenseHeadListCreateAPIView(generics.ListCreateAPIView):
    queryset = ExpenseHead.objects.all().order_by('name')
    serializer_class = ExpenseHeadTotalSerializer  # CORRECTED: Use the new name
    permission_classes = [IsAdminUser]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class ExpenseHeadRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ExpenseHead.objects.all()
    serializer_class = ExpenseHeadTotalSerializer  # CORRECTED: Use the new name
    permission_classes = [IsAdminUser]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class SubExpenseHeadListCreateAPIView(generics.ListCreateAPIView):
    queryset = SubExpenseHead.objects.all().order_by('name')
    serializer_class = SubExpenseHeadSerializer
    permission_classes = [IsAdminUser]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class SubExpenseHeadRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SubExpenseHead.objects.all()
    serializer_class = SubExpenseHeadSerializer
    permission_classes = [IsAdminUser]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class ExpenseItemListCreateAPIView(generics.ListCreateAPIView):
    queryset = ExpenseItem.objects.all().order_by('date')
    serializer_class = ExpenseItemSerializer
    permission_classes = [IsAdminUser]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

class ExpenseItemRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ExpenseItem.objects.all()
    serializer_class = ExpenseItemSerializer
    permission_classes = [IsAdminUser]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context