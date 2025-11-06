from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone
from .models import Attendance, MonthlyAttendance, AttendanceWindow
from .serializers import AttendanceSerializer, MonthlyAttendanceSerializer
from rest_framework import permissions
from django.db import transaction

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from django.http import HttpResponse
from django.utils import timezone
from datetime import datetime
from .models import Attendance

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





class DailyAttendancePDFView(generics.GenericAPIView):
    permission_classes = [IsAdminUser]  # sirf admin ke liye, ya IsAuthenticated for all

    def get(self, request, *args, **kwargs):
        # --- Get date param ---
        date_str = request.query_params.get("date")
        if date_str:
            try:
                selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                return Response({"error": "Invalid date format. Use YYYY-MM-DD."}, status=400)
        else:
            selected_date = timezone.localdate()  # default today

        # --- Query all attendance records for that date ---
        attendances = Attendance.objects.filter(date=selected_date).select_related("profile")

        if not attendances.exists():
            return Response({"error": f"No attendance found for {selected_date}"}, status=404)

        # --- Create PDF response ---
        response = HttpResponse(content_type='application/pdf')
        filename = f"Attendance_{selected_date}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        p = canvas.Canvas(response, pagesize=A4)
        width, height = A4

        # --- Title ---
        p.setFont("Helvetica-Bold", 16)
        p.drawCentredString(width / 2, height - 50, "Daily Attendance Sheet")

        p.setFont("Helvetica", 12)
        p.drawCentredString(width / 2, height - 70, f"Date: {selected_date.strftime('%d %B %Y')}")

        # --- Table headers ---
        y = height - 110
        p.setFont("Helvetica-Bold", 11)
        p.drawString(50, y, "Name")
        p.drawString(200, y, "Day")
        p.drawString(300, y, "Time")
        p.drawString(400, y, "Status")

        y -= 20
        p.line(40, y + 10, width - 40, y + 10)

        # --- Table rows ---
        p.setFont("Helvetica", 10)
        for record in attendances:
            if y < 100:  # new page if space ends
                p.showPage()
                y = height - 100
                p.setFont("Helvetica-Bold", 11)
                p.drawString(50, y, "Name")
                p.drawString(200, y, "Day")
                p.drawString(300, y, "Time")
                p.drawString(400, y, "Status")
                y -= 20
                p.setFont("Helvetica", 10)

            p.drawString(50, y, record.profile.name)
            p.drawString(200, y, record.day)
            p.drawString(300, y, record.time.strftime("%I:%M %p"))
            p.drawString(400, y, record.status)
            y -= 18

        # --- Footer ---
        p.setFont("Helvetica-Oblique", 9)
        p.drawRightString(width - 40, 40, f"Generated on {timezone.now().strftime('%d-%m-%Y %I:%M %p')}")

        p.showPage()
        p.save()

        return response
