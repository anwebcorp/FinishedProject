# urls.py
from django.contrib import admin
from django.urls import path 
from .views import ProtectedProfileView , AdminCreateEmployeeView , AdminUpdateEmployeeView , EmployeeDocumentListCreateView , AdminUpdateDeleteDocumentView, AdminEmployeeListView

urlpatterns = [
    #profile
    path('profile/', ProtectedProfileView.as_view()),
    path('create-employee/', AdminCreateEmployeeView.as_view(), name='create_employee'),
    path('update-employee/<int:pk>/', AdminUpdateEmployeeView.as_view(), name='update_employee'),
    # New endpoint for admin to get all employees
    path('employees/', AdminEmployeeListView.as_view(), name='admin_employee_list'), # Add this line
    #document attached    
    path('profiles/<int:profile_id>/documents/', EmployeeDocumentListCreateView.as_view(), name='employee-docs'),
    path('documents/<int:doc_id>/', AdminUpdateDeleteDocumentView.as_view(), name='update-delete-doc'),
]