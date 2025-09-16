from django.urls import path
from .views import (
    ProjectListCreateView, HeadListCreateView, DailyExpenseListCreateView,
    MonthlyExpenseListCreateView, CategoryListCreateView, SubCategoryListCreateView,
    BillCreateView, FinancialStatusListCreateView, BillSearchView, SupplierListCreateView,
    SupplierPaymentListCreateView,
    SupplierBillListCreateView,
)

urlpatterns = [
    # Projects
    path('projects/', ProjectListCreateView.as_view(), name='project-list-create'),
    path('projects/<int:project_id>/heads/', HeadListCreateView.as_view(), name='head-list-create'),

    # Expenses hierarchy
    path('projects/<int:project_id>/heads/<int:head_id>/expenses/', 
         DailyExpenseListCreateView.as_view(), name='daily-expense-list-create'),

    path('projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/', 
         MonthlyExpenseListCreateView.as_view(), name='monthly-expense-list-create'),

    path('projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/<int:month_id>/categories/', 
         CategoryListCreateView.as_view(), name='category-list-create'),

    path('projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/<int:month_id>/categories/<int:category_id>/subcategories/', 
         SubCategoryListCreateView.as_view(), name='subcategory-list-create'),

    #Bills directly under months
    path('projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/<int:month_id>/bills/', 
         BillCreateView.as_view(), name='month-bills'),

    # Financial status
    path('projects/<int:project_id>/heads/<int:head_id>/financial-status/', 
         FinancialStatusListCreateView.as_view(), name='financial-status'),

    # Voucher search
    path("projects/<int:project_id>/bills/search/", 
         BillSearchView.as_view(), name="bill-search"),



    #supplier
    path("projects/<int:project_id>/heads/<int:head_id>/suppliers/", SupplierListCreateView.as_view(), name="supplier-list-create"),

    # Supplier Payments
    path("suppliers/<int:supplier_id>/payments/", SupplierPaymentListCreateView.as_view(), name="supplier-payments"),

    # Supplier Bills
    path("suppliers/<int:supplier_id>/bills/", SupplierBillListCreateView.as_view(), name="supplier-bills"),     
]
