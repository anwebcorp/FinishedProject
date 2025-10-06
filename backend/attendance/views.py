from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone
from .models import Attendance, MonthlyAttendance, AttendanceWindow
from .serializers import AttendanceSerializer, MonthlyAttendanceSerializer
from rest_framework import permissions
from django.db import transaction

# ----------- Attendance Create (Employee) -------------
class AttendanceCreateView(generics.CreateAPIView):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        today = timezone.localdate()
        window, created = AttendanceWindow.objects.get_or_create(date=today)

        if not window.is_open:
            return Response(
                {"error": "Attendance window is closed (after 5 PM)."},
                status=status.HTTP_403_FORBIDDEN
            )

        profile = request.user.profile
        existing = Attendance.objects.filter(profile=profile, date=today).first()
        if existing:
            return Response(
                {"error": "Attendance already marked for today."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Make sure monthly ID is properly set
        with transaction.atomic():
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            # Create or get monthly attendance first
            monthly, created = MonthlyAttendance.objects.get_or_create(
                profile=profile,
                year=today.year,
                month=today.month
            )
            
            # Save attendance with explicit monthly reference
            attendance = serializer.save(
                profile=profile,
                date=today,
                monthly=monthly  # Explicitly set the monthly reference
            )

            return Response(
                {
                    "message": "Attendance marked ✅",
                    "daily_attendance": AttendanceSerializer(attendance).data,
                    "monthly_summary": MonthlyAttendanceSerializer(monthly).data,
                },
                status=status.HTTP_201_CREATED
            )


# ----------- Daily Attendance List (Admin only) -------------
class DailyAttendanceAdminView(generics.ListAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        date_param = self.request.query_params.get('date')
        if date_param:
            return Attendance.objects.filter(date=date_param).select_related('profile').order_by('profile__id')
        return Attendance.objects.filter(date=timezone.localdate()).select_related('profile').order_by('profile__id')


# ----------- Monthly Attendance (Employee self view) -------------
class MonthlyAttendanceListView(generics.ListAPIView):
    serializer_class = MonthlyAttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        profile_id = self.kwargs.get("profile_id")  # URL se id le lo

        # --- Admin case ---
        if user.is_superuser or user.is_staff:
            if profile_id:  # agar id di hai to sirf uska data
                return MonthlyAttendance.objects.filter(
                    profile_id=profile_id
                ).order_by("-year", "-month")
            return MonthlyAttendance.objects.all().order_by("-year", "-month")

        # --- Normal employee case ---
        if hasattr(user, "profile"):
            return MonthlyAttendance.objects.filter(
                profile=user.profile
            ).order_by("-year", "-month")

        return MonthlyAttendance.objects.none()




