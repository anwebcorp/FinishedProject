from django.urls import path
from .views import ProjectListCreateView, HeadListCreateView , DailyExpenseListCreateView , MonthlyExpenseListCreateView , CategoryListCreateView , SubCategoryListCreateView , StaffListCreateView , BillCreateView , FinancialStatusListCreateView

urlpatterns = [
    path('projects/', ProjectListCreateView.as_view(), name='project-list-create'),
    path('projects/<int:project_id>/heads/', HeadListCreateView.as_view(), name='head-list-create'),
    path('projects/<int:project_id>/heads/<int:head_id>/expenses/', 
    DailyExpenseListCreateView.as_view(), 
    name='daily-expense-list-create'),
    path('projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/', MonthlyExpenseListCreateView.as_view(),name='monthly-expense-list-create'),
    path(
    'projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/<int:month_id>/categories/',
    CategoryListCreateView.as_view(),
    name='category-list-create'
    ),
    path(
    'projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/<int:month_id>/categories/<int:category_id>/subcategories/',
    SubCategoryListCreateView.as_view(),
    name='subcategory-list-create'
    ),
    path('projects/<int:project_id>/heads/<int:head_id>/expenses/<int:daily_expense_id>/months/<int:month_id>/categories/<int:category_id>/subcategories/<int:subcategory_id>/staff/',StaffListCreateView.as_view(), name='staff-list-create'
    ),
    path('staff/<int:staff_id>/bills/', BillCreateView.as_view(), name='staff-bills'),
   
    #Financial status
    path(
    'projects/<int:project_id>/heads/<int:head_id>/financial-status/',
    FinancialStatusListCreateView.as_view(),
    name='financial-status'
),
]