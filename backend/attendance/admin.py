from django.contrib import admin
from .models import Attendance, MonthlyAttendance, AttendanceWindow


@admin.register(AttendanceWindow)
class AttendanceWindowAdmin(admin.ModelAdmin):
    list_display = ("date", "is_open")
    list_filter = ("is_open",)
    ordering = ("-date",)


@admin.register(MonthlyAttendance)
class MonthlyAttendanceAdmin(admin.ModelAdmin):
    list_display = ("profile", "month", "year", "total_present", "total_absent", "total_leave")
    list_filter = ("year", "month")
    search_fields = ("profile__name",)
    ordering = ("-year", "-month")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("profile", "date", "day", "time", "status", "location", "monthly")
    list_filter = ("status", "date", "monthly")
    search_fields = ("profile__name", "location")
    ordering = ("-date", "-time")
    autocomplete_fields = ["profile", "monthly"]
