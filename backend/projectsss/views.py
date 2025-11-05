from rest_framework import generics, permissions, filters
from .models import Project, Head, DailyExpense, MonthlyExpense, Category, SubCategory, Bill, FinancialStatus , Supplier, SupplierPayment, SupplierBill
from .serializers import (
    ProjectSerializer,
    HeadSerializer,
    DailyExpenseSerializer,
    MonthlyExpenseSerializer,
    CategorySerializer,
    SubCategorySerializer,
    BillSerializer,
    FinancialStatusSerializer,
    SupplierSerializer, SupplierPaymentSerializer, SupplierBillSerializer
)
from django.db.models import Sum
from rest_framework.parsers import MultiPartParser, FormParser


# Custom permission for admin-only creation
class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


# Project Create/List
class ProjectListCreateView(generics.ListCreateAPIView):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAdminUser]


# Head Create/List under Project
class HeadListCreateView(generics.ListCreateAPIView):
    serializer_class = HeadSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        project_id = self.kwargs['project_id']
        return Head.objects.filter(project_id=project_id)

    def perform_create(self, serializer):
        project_id = self.kwargs['project_id']
        serializer.save(project_id=project_id)


# DailyExpense
class DailyExpenseListCreateView(generics.ListCreateAPIView):
    serializer_class = DailyExpenseSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        head_id = self.kwargs['head_id']
        return DailyExpense.objects.filter(head_id=head_id)

    def perform_create(self, serializer):
        head_id = self.kwargs['head_id']
        serializer.save(head_id=head_id)


# MonthlyExpense
class MonthlyExpenseListCreateView(generics.ListCreateAPIView):
    serializer_class = MonthlyExpenseSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        daily_expense_id = self.kwargs['daily_expense_id']
        return MonthlyExpense.objects.filter(daily_expense_id=daily_expense_id)

    def perform_create(self, serializer):
        daily_expense_id = self.kwargs['daily_expense_id']
        serializer.save(daily_expense_id=daily_expense_id)


# Category
class CategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        month_id = self.kwargs['month_id']
        return Category.objects.filter(month_id=month_id)

    def perform_create(self, serializer):
        month_id = self.kwargs['month_id']
        serializer.save(month_id=month_id)


# SubCategory
class SubCategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = SubCategorySerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        category_id = self.kwargs['category_id']
        return SubCategory.objects.filter(category_id=category_id)

    def perform_create(self, serializer):
        category_id = self.kwargs['category_id']
        serializer.save(category_id=category_id)



class BillCreateView(generics.ListCreateAPIView):
    serializer_class = BillSerializer
    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]  # <-- required for image uploads

    def get_queryset(self):
        month_id = self.kwargs["month_id"]
        return Bill.objects.filter(month_id=month_id).order_by("voucher_no")

    def perform_create(self, serializer):
        month_id = self.kwargs["month_id"]
        category_id = self.request.data.get("category")
        subcategory_id = self.request.data.get("subcategory")

        # Get multiple files from form-data
        uploaded_files = self.request.FILES.getlist("uploaded_images")

        serializer.save(
            month_id=month_id,
            category_id=category_id,
            subcategory_id=subcategory_id,
            uploaded_images=uploaded_files
        )




# Bill Search
class BillSearchView(generics.ListAPIView):
    serializer_class = BillSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['voucher_no']

    def get_queryset(self):
        project_id = self.kwargs['project_id']
        return (
            Bill.objects.filter(
                subcategory__category__month__daily_expense__head__project_id=project_id
            ).order_by("voucher_no")
        )


# Financial Status
class FinancialStatusListCreateView(generics.ListCreateAPIView):
    serializer_class = FinancialStatusSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        return FinancialStatus.objects.filter(head_id=self.kwargs["head_id"])

    def perform_create(self, serializer):
        head_id = self.kwargs["head_id"]
        serializer.save(head_id=head_id)

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        totals = self.calculate_totals()
        response.data = {"payments": response.data, **totals}
        return response

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        totals = self.calculate_totals()
        response.data = {"payment": response.data, **totals}
        return response

    def calculate_totals(self):
        head_id = self.kwargs["head_id"]

        total_received = FinancialStatus.objects.filter(head_id=head_id).aggregate(
            total=Sum("amount")
        )["total"] or 0

        total_expenses = Bill.objects.filter(
            subcategory__category__month__daily_expense__head_id=head_id
        ).aggregate(total=Sum("amount"))["total"] or 0

        balance = total_received - total_expenses

        return {
            "total_received": total_received,
            "total_expenses": total_expenses,
            "balance": balance,
        }



class SupplierListCreateView(generics.ListCreateAPIView):
    serializer_class = SupplierSerializer

    def get_queryset(self):
        head_id = self.kwargs["head_id"]
        return Supplier.objects.filter(head_id=head_id)

    def perform_create(self, serializer):
        head_id = self.kwargs["head_id"]
        serializer.save(head_id=head_id)


# Supplier Payments (Company → Supplier)
class SupplierPaymentListCreateView(generics.ListCreateAPIView):
    serializer_class = SupplierPaymentSerializer

    def get_queryset(self):
        supplier_id = self.kwargs["supplier_id"]
        return SupplierPayment.objects.filter(supplier_id=supplier_id)

    def perform_create(self, serializer):
        supplier_id = self.kwargs["supplier_id"]
        serializer.save(supplier_id=supplier_id)


# Supplier Bills (Supplier → Company)
class SupplierBillListCreateView(generics.ListCreateAPIView):
    serializer_class = SupplierBillSerializer

    def get_queryset(self):
        supplier_id = self.kwargs["supplier_id"]
        return SupplierBill.objects.filter(supplier_id=supplier_id)

    def perform_create(self, serializer):
        supplier_id = self.kwargs["supplier_id"]
        serializer.save(supplier_id=supplier_id)