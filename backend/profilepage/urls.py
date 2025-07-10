from django.contrib import admin
from django.urls import path 
from .views import ProtectedProfileView , AdminCreateEmployeeView , AdminUpdateEmployeeView , EmployeeDocumentListCreateView , AdminUpdateDeleteDocumentView

urlpatterns = [
    #profile
    path('profile/', ProtectedProfileView.as_view()),
    path('create-employee/', AdminCreateEmployeeView.as_view(), name='create_employee'),
    path('update-employee/<int:pk>/', AdminUpdateEmployeeView.as_view(), name='update_employee'),
    #document attached    
    path('profiles/<int:profile_id>/documents/', EmployeeDocumentListCreateView.as_view(), name='employee-docs'),
    path('documents/<int:doc_id>/', AdminUpdateDeleteDocumentView.as_view(), name='update-delete-doc'),
]    