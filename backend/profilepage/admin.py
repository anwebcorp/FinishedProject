from django.contrib import admin
from .models import Profile, EmployeeDocument

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'cnic', 'Job_title']
    search_fields = ['name', 'cnic', 'Job_title']  # 👈 autocomplete ke liye zaroori


@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    list_display = ['id', 'profile', 'caption', 'uploaded_at']
    search_fields = ['caption', 'profile__name']  # optional, agar search karni ho

