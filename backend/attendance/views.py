from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone
from .models import Attendance, MonthlyAttendance, AttendanceWindow
from .serializers import AttendanceSerializer, MonthlyAttendanceSerializer
from rest_framework import permissions
from django.db import transaction
from rest_framework.views import APIView

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from django.http import HttpResponse
from django.utils import timezone
from datetime import datetime
from .models import Attendance
from profilepage.models import Profile
from io import BytesIO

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



class DailyAttendanceAdminView(generics.ListAPIView):
    serializer_class = AttendanceSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        date_param = self.request.query_params.get('date')
        if date_param:
            return Attendance.objects.filter(date=date_param).select_related('profile').order_by('-date', 'profile__id')
        return Attendance.objects.filter(date=timezone.localdate()).select_related('profile').order_by('-date', 'profile__id')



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
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        today = timezone.localdate()
        employees = Profile.objects.all().order_by("name")

        # PDF Response
        response = HttpResponse(content_type="application/pdf")
        filename = f"Daily_Attendance_{today}.pdf"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        p = canvas.Canvas(response, pagesize=A4)
        width, height = A4

        # Title
        p.setFont("Helvetica-Bold", 16)
        p.drawCentredString(width / 2, height - 50, "Daily Attendance Report")

        # Date
        p.setFont("Helvetica", 12)
        p.drawCentredString(width / 2, height - 75, f"Date: {today.strftime('%d %B %Y')}")

        # ============ SUMMARY COUNTS ===========
        present_count = Attendance.objects.filter(date=today, status="Present").count()
        absent_count = Attendance.objects.filter(date=today, status="Absent").count()
        leave_count = Attendance.objects.filter(date=today, status="Leave").count()

        marked_profiles = Attendance.objects.filter(date=today).values_list("profile_id", flat=True)
        not_marked_count = Profile.objects.exclude(id__in=marked_profiles).count()

        # NEW Summary Position (More down, bigger, closer)
        summary_y = height - 105
        p.setFont("Helvetica-Bold", 13)   # Bigger font

        p.drawString(80, summary_y, f"Present: {present_count}")
        p.drawString(210, summary_y, f"Absent: {absent_count}")
        p.drawString(320, summary_y, f"Leave: {leave_count}")
        p.drawString(430, summary_y, f"Not Marked: {not_marked_count}")
        # ======================================

        # ============ TABLE HEADERS (More down) ============
        y = height - 150    # moved further down +20
        p.setFont("Helvetica-Bold", 11)

        headers = ["No.", "Employee Name", "Designation", "Time", "Status", "Remarks"]
        header_x = [45, 90, 230, 345, 425, 505]

        for i, header in enumerate(headers):
            p.drawString(header_x[i], y, header)

        y -= 10
        p.line(30, y, width - 30, y)
        y -= 12

        # Loop
        p.setFont("Helvetica", 10)
        count = 1

        for emp in employees:
            row_height = 22
            record = Attendance.objects.filter(profile=emp, date=today).first()

            if y < 120:
                p.showPage()

                # Title
                p.setFont("Helvetica-Bold", 16)
                p.drawCentredString(width / 2, height - 50, "Daily Attendance Report")

                # Date
                p.setFont("Helvetica", 12)
                p.drawCentredString(width / 2, height - 75, f"Date: {today.strftime('%d %B %Y')}")

                # SUMMARY (same position on new page)
                summary_y = height - 105
                p.setFont("Helvetica-Bold", 13)
                p.drawString(80, summary_y, f"Present: {present_count}")
                p.drawString(210, summary_y, f"Absent: {absent_count}")
                p.drawString(320, summary_y, f"Leave: {leave_count}")
                p.drawString(430, summary_y, f"Not Marked: {not_marked_count}")

                # Table headers again
                y = height - 150
                p.setFont("Helvetica-Bold", 11)
                for i, header in enumerate(headers):
                    p.drawString(header_x[i], y, header)
                y -= 10
                p.line(30, y, width - 30, y)
                y -= 12
                p.setFont("Helvetica", 10)

            # Background color
            if record:
                if record.status.lower() == "present":
                    p.setFillColorRGB(0.85, 1, 0.85)
                elif record.status.lower() in ["leave", "absent"]:
                    p.setFillColorRGB(1, 0.85, 0.85)
                else:
                    p.setFillColorRGB(1, 1, 1)
            else:
                p.setFillColorRGB(1, 1, 1)

            p.rect(30, y - row_height + 4, width - 60, row_height, stroke=0, fill=1)
            p.setFillColorRGB(0, 0, 0)

            text_y = y - row_height / 2 + 5

            p.drawString(header_x[0], text_y, str(count))
            p.drawString(header_x[1], text_y, emp.name)
            p.drawString(header_x[2], text_y, emp.Job_title or "—")

            if record:
                p.drawString(header_x[3], text_y, record.time.strftime("%I:%M %p"))
                p.drawString(header_x[4], text_y, record.status)
            else:
                p.drawString(header_x[3], text_y, "—")
                p.drawString(header_x[4], text_y, "Not Marked")

            p.drawString(header_x[5], text_y, " ")

            p.setStrokeColor(colors.black)
            p.line(30, y - row_height + 4, width - 30, y - row_height + 4)

            y -= row_height
            count += 1

        # Signatures
        p.setFont("Helvetica", 11)
        p.drawString(60, y - 110, "________________________")
        p.drawString(80, y - 125, "Project Manager")

        p.drawString(360, y - 110, "________________________")
        p.drawString(380, y - 125, "Project Director")

        p.showPage()
        p.save()
        return response





def generate_monthly_pdf(monthly):
    attendances = monthly.daily_records.all().order_by('date')
    
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # --- Title ---
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawCentredString(width/2, height-50, f"Attendance Report - {monthly.profile.name} ({monthly.month}/{monthly.year})")

    # --- Table headers ---
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, height-100, "Date")
    pdf.drawString(150, height-100, "Day")
    pdf.drawString(300, height-100, "Status")
    pdf.drawString(400, height-100, "Location")

    y = height - 120
    pdf.setFont("Helvetica", 12)
    for att in attendances:
        pdf.drawString(50, y, str(att.date))
        pdf.drawString(150, y, att.day)
        pdf.drawString(300, y, att.status)
        pdf.drawString(400, y, att.location or "-")
        y -= 20
        if y < 50:
            pdf.showPage()
            y = height - 50

    # --- Totals ---
    y -= 20
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, f"Total Present: {monthly.total_present}")
    pdf.drawString(200, y, f"Total Absent: {monthly.total_absent}")
    pdf.drawString(350, y, f"Total Leave: {monthly.total_leave}")

    pdf.save()
    buffer.seek(0)
    return buffer




class MonthlyAttendancePDFView(APIView):
    permission_classes = [IsAdminUser]  # ✅ sirf admin

    def get(self, request, profile_id, year, month):
        # MonthlyAttendance fetch karo
        monthly = MonthlyAttendance.objects.filter(
            profile_id=profile_id, year=year, month=month
        ).first()

        if not monthly:
            return Response({"error": "Attendance not found"}, status=404)

        # PDF generate
        pdf_buffer = generate_monthly_pdf(monthly)
        response = HttpResponse(pdf_buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="attendance_{profile_id}_{month}_{year}.pdf"'
        return response
