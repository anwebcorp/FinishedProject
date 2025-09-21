from django.utils import timezone
from .models import AttendanceWindow, Attendance, MonthlyAttendance
from profilepage.models import Profile


def close_attendance_window():
    today = timezone.localdate()
    try:
        window = AttendanceWindow.objects.get(date=today)
        window.is_open = False
        window.save()

        # Absent mark for missing employees
        for profile in Profile.objects.all():
            if not Attendance.objects.filter(profile=profile, date=today).exists():
                Attendance.objects.create(
                    profile=profile,
                    date=today,
                    status="Absent"
                )
    except AttendanceWindow.DoesNotExist:
        pass


def open_attendance_window():
    today = timezone.localdate()
    AttendanceWindow.objects.get_or_create(date=today, defaults={"is_open": True})
