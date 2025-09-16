from django.db import models
from profilepage.models import Profile
import datetime

class MonthlyAttendanceSheet(models.Model):
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Saved', 'Saved'),
    ]

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='monthly_attendance_sheets' , null=True , blank=True)
    month = models.CharField(max_length=20)  # Example: "July"
    year = models.PositiveIntegerField()     # Example: 2025
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Draft')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('profile', 'month', 'year')  # 1 sheet per month per user

    def __str__(self):
        return f"{self.profile.name} - {self.month} {self.year}"


class DailyAttendanceEntry(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Leave', 'Leave'),
    ]

    sheet = models.ForeignKey(MonthlyAttendanceSheet, on_delete=models.CASCADE, related_name='entries' , null=True , blank=True)
    date = models.DateField()
    day = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        unique_together = ('sheet', 'date')  # Prevent duplicate entries in a sheet

    def save(self, *args, **kwargs):
        self.day = self.date.strftime("%A")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.sheet.profile.name} - {self.date} - {self.status}"
