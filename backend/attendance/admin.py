from django.contrib import admin
from .models import MonthlyAttendanceSheet, DailyAttendanceEntry

class DailyAttendanceEntryInline(admin.TabularInline):
    model = DailyAttendanceEntry
    extra = 1  # Extra blank rows
    fields = ('date', 'day', 'status')
    readonly_fields = ('day',)

@admin.register(MonthlyAttendanceSheet)
class MonthlyAttendanceSheetAdmin(admin.ModelAdmin):
    list_display = ('id' , 'profile', 'month', 'year', 'status', 'created_at')
    list_filter = ('status', 'month', 'year')
    search_fields = ('profile__name', 'month', 'year')
    inlines = [DailyAttendanceEntryInline]

@admin.register(DailyAttendanceEntry)
class DailyAttendanceEntryAdmin(admin.ModelAdmin):
    list_display = ('sheet', 'date', 'day', 'status')
    list_filter = ('status', 'day')
    search_fields = ('sheet__profile__name', 'date')
