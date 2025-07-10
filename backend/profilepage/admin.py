from django.contrib import admin

from django.contrib import admin
from .models import Profile , EmployeeDocument

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'cnic', 'Job_title']

@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    list_display = ['id', 'profile', 'caption', 'uploaded_at']

