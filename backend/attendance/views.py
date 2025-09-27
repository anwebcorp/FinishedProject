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

        # 👇 ensure ek din me ek hi attendance record ho
        profile = request.user.profile
        existing = Attendance.objects.filter(profile=profile, date=today).first()
        if existing:
            return Response(
                {"error": "Attendance already marked for today."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # serializer save karega naya attendance
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        attendance = serializer.save(profile=profile, date=today)

        # monthly summary fresh fetch
        monthly = MonthlyAttendance.objects.get(id=attendance.monthly.id)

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
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        today = timezone.localdate()
        return Attendance.objects.filter(date=today).order_by("profile__name")


# ----------- Monthly Attendance (Employee self view) -------------
class MonthlyAttendanceListView(generics.ListAPIView):
    serializer_class = MonthlyAttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser or user.is_staff:
            # Admin ko sabka monthly attendance milega
            return MonthlyAttendance.objects.all().order_by("-year", "-month")
        
        # Normal employee -> sirf apna attendance
        if hasattr(user, "profile"):
            return MonthlyAttendance.objects.filter(
                profile=user.profile
            ).order_by("-year", "-month")

        return MonthlyAttendance.objects.none()




class MarkLeaveAdminView(generics.UpdateAPIView):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAdminUser]

    def update(self, request, *args, **kwargs):
        attendance = self.get_object()

        if attendance.status == "Leave":
            return Response({"error": "Leave already marked."}, status=status.HTTP_400_BAD_REQUEST)

        attendance.status = "Leave"
        attendance.save()

        return Response(
            {"message": "Leave marked successfully ✅", "data": AttendanceSerializer(attendance).data},
            status=status.HTTP_200_OK
        )