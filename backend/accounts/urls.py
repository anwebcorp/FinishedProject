from django.urls import path
from .views import (
    MonthlySheetListCreateAPIView,
    MonthlySheetRetrieveUpdateDestroyAPIView,
    ExpenseHeadListCreateAPIView,
    ExpenseHeadRetrieveUpdateDestroyAPIView,
    SubExpenseHeadListCreateAPIView,
    SubExpenseHeadRetrieveUpdateDestroyAPIView,
    ExpenseItemListCreateAPIView,
    ExpenseItemRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
  #monthly sheet craete krna 
    path('sheets/', MonthlySheetListCreateAPIView.as_view(), name='sheet-list-create'),
    #monthly sheet ko add delete update krna. 
    path('sheets/<int:pk>/', MonthlySheetRetrieveUpdateDestroyAPIView.as_view(), name='sheet-retrieve-update-delete'),
    
    #expense head create krna
    path('expense-heads/', ExpenseHeadListCreateAPIView.as_view(), name='expense-head-list-create'),
    #expense head ko delete update krna
    path('expense-heads/<int:pk>/', ExpenseHeadRetrieveUpdateDestroyAPIView.as_view(), name='expense-head-retrieve-update-delete'),

    path('sub-expense-heads/', SubExpenseHeadListCreateAPIView.as_view(), name='sub-expense-head-list-create'),
    path('sub-expense-heads/<int:pk>/', SubExpenseHeadRetrieveUpdateDestroyAPIView.as_view(), name='sub-expense-head-retrieve-update-delete'),
    
    path('expense-items/', ExpenseItemListCreateAPIView.as_view(), name='expense-item-list-create'),
    path('expense-items/<int:pk>/', ExpenseItemRetrieveUpdateDestroyAPIView.as_view(), name='expense-item-retrieve-update-delete'),
]
