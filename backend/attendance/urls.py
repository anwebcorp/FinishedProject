from django.urls import path
from .views import (
    MonthlyAttendanceCreateView,
    MonthlyAttendanceUpdateDeleteView,
    MonthlyAttendanceListAllView,
    MyMonthlyAttendanceSheetsView,
    MyMonthlyAttendanceDetailView
)

urlpatterns = [
    # 🔹 Admin URLs
    # Admin will create new sheet by "post" 
    path("admin/create/", MonthlyAttendanceCreateView.as_view(), name="monthly-attendance-create"),
    #admin can retrive , update , delete by this api
    path("admin/sheet/<int:pk>/", MonthlyAttendanceUpdateDeleteView.as_view(), name="monthly-attendance-update-delete"),
    #admin can see all attendance sheets mean list by get method
    path("admin/all/", MonthlyAttendanceListAllView.as_view(), name="monthly-attendance-list-all"),

    # 👤 Employee URLs
    #employee can their all attendance sheets by 'GET'
    path("my-sheets/", MyMonthlyAttendanceSheetsView.as_view(), name="employee-monthly-attendance-list"),
    #employee can see their specific sheet by GET, retrive
    path("my-sheets/<int:pk>/", MyMonthlyAttendanceDetailView.as_view(), name="employee-monthly-attendance-detail"),
]
