from rest_framework import generics, permissions
from .models import MonthlyAttendanceSheet
from .serializers import MonthlyAttendanceSheetSerializer

# 🔐 Admin-only permission
class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_staff

# 👤 Employee-only permission
class IsEmployee(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and not request.user.is_staff


# 🔹 Admin: Create Monthly Sheet with entries
class MonthlyAttendanceCreateView(generics.CreateAPIView):
    queryset = MonthlyAttendanceSheet.objects.all()
    serializer_class = MonthlyAttendanceSheetSerializer
    permission_classes = [permissions.IsAdminUser]


# 🔹 Admin: Update/Delete a Sheet
class MonthlyAttendanceUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MonthlyAttendanceSheet.objects.all()
    serializer_class = MonthlyAttendanceSheetSerializer
    permission_classes = [permissions.IsAdminUser]


# 🔹 Admin: List all Sheets
class MonthlyAttendanceListAllView(generics.ListAPIView):
    queryset = MonthlyAttendanceSheet.objects.all().order_by('-year', '-month')
    serializer_class = MonthlyAttendanceSheetSerializer
    permission_classes = [permissions.IsAdminUser]


# 👤 Employee: View only their own monthly sheets
class MyMonthlyAttendanceSheetsView(generics.ListAPIView):
    serializer_class = MonthlyAttendanceSheetSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MonthlyAttendanceSheet.objects.filter(profile__user=self.request.user).order_by('-year', '-month')


# 👤 Employee: View one specific sheet
class MyMonthlyAttendanceDetailView(generics.RetrieveAPIView):
    serializer_class = MonthlyAttendanceSheetSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MonthlyAttendanceSheet.objects.filter(profile__user=self.request.user)
