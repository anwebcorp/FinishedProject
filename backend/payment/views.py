from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from io import BytesIO
from datetime import date

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from .models import PaymentMonth
from .serializers import PaymentMonthSerializer
from profilepage.models import Profile
from attendance.models import MonthlyAttendance


# ---------------- MONTH MAP ----------------
MONTH_MAP = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12,
}


# ---------------- PERMISSION ----------------
class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_staff:
            return True
        return request.method in permissions.SAFE_METHODS


# ---------------- LIST / CREATE ----------------
class PaymentMonthListCreateView(generics.ListCreateAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = PaymentMonth.objects.all()
        profile_id = self.request.query_params.get("profile")
        if profile_id:
            qs = qs.filter(profile_id=profile_id)
        return qs


# ---------------- DETAIL ----------------
class PaymentMonthDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PaymentMonth.objects.all()
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]


# ---------------- MY SLIPS ----------------
class MySalarySlipsView(generics.ListAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            profile = Profile.objects.get(user=self.request.user)
            return PaymentMonth.objects.filter(profile=profile)
        except Profile.DoesNotExist:
            return PaymentMonth.objects.none()


# ---------------- PDF DOWNLOAD ----------------
class DownloadSalarySlipView(APIView):

    def get(self, request, pk):

        slip = get_object_or_404(PaymentMonth, pk=pk)

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        # -------- HEADER --------
        title = Paragraph("<b>NAFT ASSOCIATES (PVT) LTD</b>", styles["Title"])
        elements.append(title)
        elements.append(Spacer(1, 0.15 * inch))

        salary_style = ParagraphStyle(
            name="Salary",
            parent=styles["Normal"],
            alignment=1,
            fontSize=16,
        )
        elements.append(Paragraph("Salary Slip", salary_style))
        elements.append(Spacer(1, 0.3 * inch))

        # -------- EMPLOYEE INFO --------
        emp_data = [
            ["Employee Name", slip.profile.name],
            ["Designation", slip.profile.Job_title],
            ["Months", ", ".join(slip.months)],
            ["Basic Salary", f"{slip.basic_salary} PKR"],
            ["Total Allowances", f"{slip.total_allowances} PKR"],
            ["Total Deductions", f"{slip.total_deductions} PKR"],
        ]

        emp_table = Table(emp_data, colWidths=[180, 260])
        emp_table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1, colors.black),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ]))
        elements.append(emp_table)
        elements.append(Spacer(1, 0.4 * inch))

        # -------- ATTENDANCE SUMMARY (MULTI MONTH) --------
        elements.append(Paragraph("Attendance Summary", styles["Heading3"]))

        for month_str in slip.months:
            try:
                month_name, year = month_str.split()
                month_no = MONTH_MAP.get(month_name)
                year = int(year)

                attendance = MonthlyAttendance.objects.filter(
                    profile=slip.profile,
                    month=month_no,
                    year=year
                ).first()

                elements.append(Spacer(1, 0.15 * inch))
                elements.append(Paragraph(f"<b>{month_str}</b>", styles["Normal"]))

                if attendance:
                    att_data = [
                        ["Present", attendance.total_present],
                        ["Leaves", attendance.total_leave],
                        ["Absent", attendance.total_absent],
                        ["Total",
                         attendance.total_present +
                         attendance.total_leave +
                         attendance.total_absent],
                    ]

                    att_table = Table(att_data, colWidths=[200, 200])
                    att_table.setStyle(TableStyle([
                        ("BOX", (0, 0), (-1, -1), 1, colors.black),
                        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ]))
                    elements.append(att_table)
                else:
                    elements.append(
                        Paragraph("No attendance data available.", styles["Normal"])
                    )

            except Exception:
                elements.append(
                    Paragraph(f"Invalid month format: {month_str}", styles["Normal"])
                )

        elements.append(Spacer(1, 0.4 * inch))

        # -------- NET PAY --------
        net_table = Table(
            [["Net Pay", f"{slip.net_pay} PKR"]],
            colWidths=[180, 260]
        )
        net_table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1, colors.green),
            ("BACKGROUND", (0, 0), (-1, -1), colors.whitesmoke),
            ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ]))
        elements.append(net_table)

        # -------- BUILD PDF --------
        doc.build(elements)
        pdf = buffer.getvalue()
        buffer.close()

        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = (
            f'attachment; filename="SalarySlip_{slip.profile.name}.pdf"'
        )
        response.write(pdf)
        return response
