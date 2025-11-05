from django.db import models
from profilepage.models import Profile
from django.utils import timezone
import pytz
from django.db import transaction


class AttendanceWindow(models.Model):
    date = models.DateField(unique=True)
    is_open = models.BooleanField(default=True)  # 6 AM par True, 5 PM par False

    def __str__(self):
        return f"{self.date} - {'Open' if self.is_open else 'Closed'}"


class MonthlyAttendance(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="monthly_attendance")
    year = models.IntegerField()
    month = models.IntegerField()
    total_present = models.IntegerField(default=0)
    total_absent = models.IntegerField(default=0)
    total_leave = models.IntegerField(default=0)

    class Meta:
        unique_together = ('profile', 'year', 'month')

    def __str__(self):
        return f"{self.profile.name} - {self.month}/{self.year}"




def pakistani_time():
    # Pakistan timezone
    pk_tz = pytz.timezone('Asia/Karachi')
    return timezone.now().astimezone(pk_tz).time()



class Attendance(models.Model):
    STATUS_CHOICES = [
        ("Present", "Present"),
        ("Absent", "Absent"),
        ("Leave", "Leave"),  # sirf admin set karega
    ]

    monthly = models.ForeignKey(
        MonthlyAttendance,
        on_delete=models.CASCADE,
        related_name="daily_records",
        null=True, blank=True
    )
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="attendances")
    date = models.DateField(default=timezone.now)
    day = models.CharField(max_length=20, blank=True)
    time = models.TimeField(default=pakistani_time)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    location = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        unique_together = ("profile", "date")

    def save(self, *args, **kwargs):
        # auto day
        if not self.day:
            self.day = self.date.strftime("%A")

        # Ensure monthly record exists and matches profile
        with transaction.atomic():
            month = self.date.month
            year = self.date.year
            
            # Get or create monthly record with explicit profile
            monthly, created = MonthlyAttendance.objects.get_or_create(
                profile=self.profile,
                month=month,
                year=year
            )
            
            # Ensure we're using the correct monthly record
            self.monthly = monthly
            
            # Save attendance record
            super().save(*args, **kwargs)
            
            # Update monthly totals
            monthly.total_present = monthly.daily_records.filter(status="Present").count()
            monthly.total_absent = monthly.daily_records.filter(status="Absent").count()
            monthly.total_leave = monthly.daily_records.filter(status="Leave").count()
            monthly.save()





"""
from datetime import date, timedelta
from attendance.models import Attendance
from profilepage.models import Profile

# jis employee ki attendance create karni hai
profile = Profile.objects.get(name="Akash")

# month aur year select karo
start_date = date(2025, 10, 1)
end_date = date(2025, 10, 31)

# loop for daily attendance
current_date = start_date
while current_date <= end_date:
    Attendance.objects.get_or_create(
        profile=profile,
        date=current_date,
        defaults={
            "status": "Present",  # tum yahan "Absent" ya mix logic bhi rakh sakte ho
            "day": current_date.strftime("%A"),
        }
    )
    current_date += timedelta(days=1)

print("✅ October 2025 attendance created for Akash successfully!")

"""
