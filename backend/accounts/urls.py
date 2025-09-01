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
    path('sheets/', MonthlySheetListCreateAPIView.as_view(), name='sheet-list-create'),
    path('sheets/<int:pk>/', MonthlySheetRetrieveUpdateDestroyAPIView.as_view(), name='sheet-retrieve-update-delete'),

    path('expense-heads/', ExpenseHeadListCreateAPIView.as_view(), name='expense-head-list-create'),
    path('expense-heads/<int:pk>/', ExpenseHeadRetrieveUpdateDestroyAPIView.as_view(), name='expense-head-retrieve-update-delete'),

    path('sub-expense-heads/', SubExpenseHeadListCreateAPIView.as_view(), name='sub-expense-head-list-create'),
    path('sub-expense-heads/<int:pk>/', SubExpenseHeadRetrieveUpdateDestroyAPIView.as_view(), name='sub-expense-head-retrieve-update-delete'),

    path('expense-items/', ExpenseItemListCreateAPIView.as_view(), name='expense-item-list-create'),
    path('expense-items/<int:pk>/', ExpenseItemRetrieveUpdateDestroyAPIView.as_view(), name='expense-item-retrieve-update-delete'),
]

# Add this in your project-level urls.py (not in the app urls.py!):
# from django.conf import settings
# from django.conf.urls.static import static
# urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)