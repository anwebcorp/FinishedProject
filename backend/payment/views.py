from rest_framework import generics, permissions
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import models
from django.http import HttpResponse
from rest_framework.views import APIView

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.styles import ParagraphStyle

from .models import PaymentMonth, Deduction, Allowance
from .serializers import PaymentMonthSerializer
from profilepage.models import Profile
from attendance.models import MonthlyAttendance
from loan.models import LoanSummary, LoanRepayment   # Loan models import kiye gaye
from datetime import date

# Month Mapping
month_map = {
    "Jan": 1, "January": 1,
    "Feb": 2, "February": 2,
    "Mar": 3, "March": 3,
    "Apr": 4, "April": 4,
    "May": 5,
    "Jun": 6, "June": 6,
    "Jul": 7, "July": 7,
    "Aug": 8, "August": 8,
    "Sep": 9, "Sept": 9, "September": 9,
    "Oct": 10, "October": 10,
    "Nov": 11, "November": 11,
    "Dec": 12, "December": 12,
}


# ✅ Custom Permission
class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_staff:
            return True
        return request.method in permissions.SAFE_METHODS


# ✅ List all salary slips OR create new (Admin only can create)
class PaymentMonthListCreateView(generics.ListCreateAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = PaymentMonth.objects.all()
        profile_id = self.request.query_params.get('profile')

        if profile_id:
            try:
                profile = Profile.objects.get(id=profile_id)
                queryset = queryset.filter(profile=profile)
            except Profile.DoesNotExist:
                return PaymentMonth.objects.none()
        return queryset


# ✅ Retrieve / Update / Delete single salary slip
class PaymentMonthDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PaymentMonth.objects.all()
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]


# ✅ Employee apna salary slip khud dekh sakta hai
class MySalarySlipsView(generics.ListAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            profile = Profile.objects.get(user=self.request.user)
            return PaymentMonth.objects.filter(profile=profile)
        except Profile.DoesNotExist:
            return PaymentMonth.objects.none()




class DownloadSalarySlipView(APIView):
    """
    Professional Salary Slip PDF Generator (without Loan Section)
    """

    def get(self, request, pk):
        try:
            slip = PaymentMonth.objects.get(pk=pk)
        except PaymentMonth.DoesNotExist:
            return HttpResponse("Salary slip not found.", status=404)

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        # ---------- Company Logo + Header ----------
        logo_path = "staticfiles/images/company_logo.png"
        try:
            logo = Image(logo_path, width=80, height=80)
            elements.append(Spacer(1, -0.2 * inch))  # 👈 logo ko thoda upar kheenchne ke liye negative         spacing
            elements.append(logo)
        except Exception:
            pass
        
        title = Paragraph("<b>NAFT ASSOCIATES (PVT) LTD</b>", styles['Title'])
        elements.append(title)
        
        # 👇 sp        ace kam kar do heading aur salary slip ke beech
        elements.append(Spacer(1, 0.05 * inch))

        # ---- Salary Slip Heading (normal text) ----
        salary_style = ParagraphStyle(
           name="CenteredTitle",
           parent=styles["Normal"],
           alignment=1,  # 0=left, 1=center, 2=right
           fontSize=16,  # font size increase
           spaceBefore=-3,  # top space kam
           spaceAfter=3,   # bottom space kam
        )

        salary_heading = Paragraph("Salary Slip", salary_style)
        elements.append(salary_heading)
        elements.append(Spacer(1, 0.2 * inch))

        # ---------- Employee Info ----------
        emp_data = [
            ["Employee Name:", slip.profile.name],
            ["Employee Designation:", slip.profile.Job_title],
            ["Month:", slip.month],
            ["Basic Salary:", f"{slip.basic_salary} PKR"],
            ["Total Deductions:", f"{slip.total_deductions} PKR"],
            ["Total Allowances:", f"{slip.total_allowances} PKR"],
        ]
        emp_table = Table(emp_data, colWidths=[180, 250])

        # Highlight only the Employee Name row
        emp_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (1, 0), colors.lightgrey),  # highlight name row
        ]))
        elements.append(emp_table)
        elements.append(Spacer(1, 0.4 * inch))

        # ---------- Attendance Summary ----------
        try:
            month_str = slip.month.strip()
            month_name, year = month_str.split()
            month_number = month_map.get(month_name, None)
            year = int(year)

            if month_number:
                attendance_summary = MonthlyAttendance.objects.filter(
                    profile=slip.profile,
                    year=year,
                    month=month_number
                ).first()
            else:
                attendance_summary = None
        except Exception:
            attendance_summary = None

        elements.append(Paragraph("Attendance Summary", styles['Heading3']))

        if attendance_summary:
            att_data = [
                ["Present Days", attendance_summary.total_present],
                ["Absent Days", attendance_summary.total_absent],
                ["Leave Days", attendance_summary.total_leave],
            ]
            att_table = Table(att_data, colWidths=[200, 200])
            att_table.setStyle(TableStyle([
                ('BOX', (0, 0), (-1, -1), 1, colors.black),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ]))
            elements.append(att_table)

            total_days = (
                attendance_summary.total_present +
                attendance_summary.total_absent +
                attendance_summary.total_leave
            )
            elements.append(Spacer(1, 0.1 * inch))
        else:
            elements.append(Paragraph("No attendance data available for this month.", styles['Normal']))

        elements.append(Spacer(1, 0.3 * inch))

        # ---------- Deductions ----------
        elements.append(Paragraph("Deductions", styles['Heading3']))
        deductions = slip.deductions.all()
        if deductions.exists():
            deduction_data = [["Reason", "Amount (PKR)"]]
            for d in deductions:
                deduction_data.append([d.reason, f"{d.amount}"])
            ded_table = Table(deduction_data, colWidths=[300, 130])
            ded_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('BOX', (0, 0), (-1, -1), 1, colors.black),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ]))
            elements.append(ded_table)
        else:
            elements.append(Paragraph("No deductions this month.", styles['Normal']))
        elements.append(Spacer(1, 0.3 * inch))

        # ---------- Allowances ----------
        elements.append(Paragraph("Allowances", styles['Heading3']))
        allowances = slip.allowances.all()
        if allowances.exists():
            allowance_data = [["Name", "Amount (PKR)"]]
            for a in allowances:
                allowance_data.append([a.name, f"{a.amount}"])
            allow_table = Table(allowance_data, colWidths=[300, 130])
            allow_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('BOX', (0, 0), (-1, -1), 1, colors.black),
                ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ]))
            elements.append(allow_table)
        else:
            elements.append(Paragraph("No allowances this month.", styles['Normal']))
        elements.append(Spacer(1, 0.3 * inch))

        # ---------- Net Pay ----------
        net_table = Table(
            [["Net Pay:", f"{slip.net_pay} PKR"]],
            colWidths=[180, 250]
        )
        net_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.whitesmoke),
            ('BOX', (0, 0), (-1, -1), 1, colors.green),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ]))
        elements.append(net_table)
        elements.append(Spacer(1, 0.8 * inch))

        # ---------- Signatures ----------
        signature_data = [
            ["__________________", "__________________", "__________________"],
            ["Employee Signature", "Accounts Department", "Project Director"]
        ]
        sign_table = Table(signature_data, colWidths=[160, 160, 160])
        sign_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Oblique'),
        ]))
        elements.append(sign_table)
        elements.append(Spacer(1, 0.2 * inch))

        # ---------- Footer ----------
        footer = Paragraph(
            "<i>Employees are advised to check the accuracy of all payment details. Unsigned copies are not considered official.</i>",
            styles['Normal']
        )
        elements.append(footer)

        # ---------- Build PDF ----------
        doc.build(elements)
        pdf = buffer.getvalue()
        buffer.close()

        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename=\"SalarySlip_{slip.profile.name}_{slip.month}.pdf\"'
        response.write(pdf)
        return response
