from django.contrib import admin
from .models import AttendanceSheet, AttendanceRecord, AttendanceSummary


class AttendanceRecordInline(admin.TabularInline):
    model = AttendanceRecord
    extra = 1  # Kitni empty rows hon by default
    autocomplete_fields = ['sheet']


class AttendanceSummaryInline(admin.StackedInline):
    model = AttendanceSummary
    extra = 0
    max_num = 1


@admin.register(AttendanceSheet)
class AttendanceSheetAdmin(admin.ModelAdmin):
    list_display = ['profile', 'month', 'year']
    inlines = [AttendanceRecordInline, AttendanceSummaryInline]
    search_fields = ['profile__name', 'month', 'year']
    list_filter = ['month', 'year']
