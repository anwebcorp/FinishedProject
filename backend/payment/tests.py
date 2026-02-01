from django.test import TestCase

# Create your tests here.


"""
from datetime import date, timedelta
from attendance.models import Attendance
from profilepage.models import Profile

# jis employee ki attendance create karni hai
profile = Profile.objects.get(name="Daniyal Munir Malik")

# month aur year select karo
start_date = date(2025, 10, 1)
end_date = date(2025, 10, 31)

# loop for daily attendance
current_date = start_date
while current_date <= end_date:
    # condition for Present or Leave
    if current_date.day <= 6:
        status_value = "Present"
    else:
        status_value = "Leave"

    Attendance.objects.get_or_create(
        profile=profile,
        date=current_date,
        defaults={
            "status": status_value,
            "day": current_date.strftime("%A"),
        }
    )

    current_date += timedelta(days=1)

print("✅ October 2025 attendance created for Shaheen (1-6 Present, 7-31 Leave) successfully!")
"""