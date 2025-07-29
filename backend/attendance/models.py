from django.db import models
from profilepage.models import Profile

class AttendanceSheet(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='sheets')
    month = models.CharField(max_length=20)
    year = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.name} - {self.month} {self.year}"

class AttendanceRecord(models.Model):
    sheet = models.ForeignKey(AttendanceSheet, on_delete=models.CASCADE, related_name='records')
    date = models.DateField()
    day = models.CharField(max_length=10)
    status = models.CharField(max_length=10, choices=[('Present', 'Present'), ('Absent', 'Absent'), ('Leave', 'Leave')])

class AttendanceSummary(models.Model):
    sheet = models.OneToOneField(AttendanceSheet, on_delete=models.CASCADE, related_name='summary')
    total_present = models.IntegerField(default=0)
    total_absent = models.IntegerField(default=0)
    total_leave = models.IntegerField(default=0)
