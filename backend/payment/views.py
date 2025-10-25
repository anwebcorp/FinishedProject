from rest_framework import generics, permissions
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import PaymentMonth, Deduction, Allowance
from .serializers import PaymentMonthSerializer
from profilepage.models import Profile


from rest_framework.views import APIView
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer , Image
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO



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
    Professional Salary Slip PDF Generator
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
        logo_path = "static/images/company_logo.png"  # <--- apna logo yahan rakho
        try:
            logo = Image(logo_path, width=80, height=80)
            elements.append(logo)
        except Exception:
            pass

        title = Paragraph("<b>NAFT Construction Company</b>", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.2 * inch))

        # ---------- Employee Info ----------
        emp_data = [
            ["<b>Employee Name:</b>", slip.profile.name],
            ["<b>Month:</b>", slip.month],
            ["<b>Basic Salary:</b>", f"{slip.basic_salary} PKR"],
            ["<b>Total Deductions:</b>", f"{slip.total_deductions} PKR"],
            ["<b>Total Allowances:</b>", f"{slip.total_allowances} PKR"],
        ]
        emp_table = Table(emp_data, colWidths=[180, 250])
        emp_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(emp_table)
        elements.append(Spacer(1, 0.3 * inch))

        # ---------- Deductions ----------
        elements.append(Paragraph("<b>Deductions</b>", styles['Heading3']))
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
        elements.append(Paragraph("<b>Allowances</b>", styles['Heading3']))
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
            [["<b>Net Pay:</b>", f"<b>{slip.net_pay} PKR</b>"]],
            colWidths=[180, 250]
        )
        net_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgreen),
            ('BOX', (0, 0), (-1, -1), 1, colors.green),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ]))
        elements.append(net_table)
        elements.append(Spacer(1, 0.5 * inch))

        # ---------- Signatures ----------
        signature_data = [
            ["__________________", "__________________"],
            ["Employee Signature", "Accounts Department"]
        ]
        sign_table = Table(signature_data, colWidths=[200, 200])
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
        response['Content-Disposition'] = f'attachment; filename="SalarySlip_{slip.profile.name}_{slip.month}.pdf"'
        response.write(pdf)
        return response
