from django.urls import path
from .views import AttendanceCreateView, DailyAttendanceAdminView, MonthlyAttendanceListView , DailyAttendancePDFView , MonthlyAttendancePDFView

urlpatterns = [
    path("attendance/create/", AttendanceCreateView.as_view(), name="attendance-create"),
    path("attendance/admin/daily/", DailyAttendanceAdminView.as_view(), name="attendance-admin-daily"),
    path("attendance/monthly/<int:profile_id>/", MonthlyAttendanceListView.as_view(), name="attendance-monthly"),
    path('attendance/pdf/', DailyAttendancePDFView.as_view(), name='attendance-pdf'),
    path('monthly-pdf/<int:profile_id>/<int:year>/<int:month>/', MonthlyAttendancePDFView.as_view()),
]

