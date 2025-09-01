from rest_framework import generics
from rest_framework.permissions import IsAdminUser
from .models import MonthlySheet, ExpenseHead, SubExpenseHead, ExpenseItem
from .serializers import (
    MonthlySheetSerializer,
    ExpenseHeadSerializer,
    SubExpenseHeadSerializer,
    ExpenseItemSerializer
)
from rest_framework.response import Response
from rest_framework import status

# Monthly Sheets: List aur Create (GET & POST)
class MonthlySheetListCreateAPIView(generics.ListCreateAPIView):
    queryset = MonthlySheet.objects.all().order_by('-year', '-month')
    serializer_class = MonthlySheetSerializer
    permission_classes = [IsAdminUser]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

# Monthly Sheets: Retrieve, Update, aur Delete (GET, PUT, PATCH, DELETE)
class MonthlySheetRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MonthlySheet.objects.all()
    serializer_class = MonthlySheetSerializer
    permission_classes = [IsAdminUser]

# Expense Heads: List aur Create
class ExpenseHeadListCreateAPIView(generics.ListCreateAPIView):
    queryset = ExpenseHead.objects.all().order_by('name')
    serializer_class = ExpenseHeadSerializer
    permission_classes = [IsAdminUser]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

# Expense Heads: Retrieve, Update, aur Delete
class ExpenseHeadRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ExpenseHead.objects.all()
    serializer_class = ExpenseHeadSerializer
    permission_classes = [IsAdminUser]

# Sub Expense Heads: List aur Create
class SubExpenseHeadListCreateAPIView(generics.ListCreateAPIView):
    queryset = SubExpenseHead.objects.all().order_by('name')
    serializer_class = SubExpenseHeadSerializer
    permission_classes = [IsAdminUser]

# Sub Expense Heads: Retrieve, Update, aur Delete
class SubExpenseHeadRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SubExpenseHead.objects.all()
    serializer_class = SubExpenseHeadSerializer
    permission_classes = [IsAdminUser]

# Expense Items: List aur Create
class ExpenseItemListCreateAPIView(generics.ListCreateAPIView):
    queryset = ExpenseItem.objects.all().order_by('date')
    serializer_class = ExpenseItemSerializer
    permission_classes = [IsAdminUser]

# Expense Items: Retrieve, Update, aur Delete
class ExpenseItemRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ExpenseItem.objects.all()
    serializer_class = ExpenseItemSerializer
    permission_classes = [IsAdminUser]
