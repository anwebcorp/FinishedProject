from rest_framework import generics, permissions
from .models import Project, Head, DailyExpense, MonthlyExpense, Category, SubCategory, Staff, Bill
from .serializers import (
    ProjectSerializer,
    HeadSerializer,
    DailyExpenseSerializer,
    MonthlyExpenseSerializer,
    CategorySerializer,
    SubCategorySerializer,
    StaffSerializer,
    BillSerializer
)

# Custom permission for admin-only creation
class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Only admin users can create/update/delete, others can read.
    """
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


# Staff
class StaffListCreateView(generics.ListCreateAPIView):
    serializer_class = StaffSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        subcategory_id = self.kwargs['subcategory_id']
        return Staff.objects.filter(subcategory_id=subcategory_id)  # correct field

    def perform_create(self, serializer):
        subcategory_id = self.kwargs['subcategory_id']
        serializer.save(subcategory_id=subcategory_id)  # correct field


# Bill (admin-only creation)
class BillCreateView(generics.ListCreateAPIView):
    serializer_class = BillSerializer
    permission_classes = [IsAdminOrReadOnly]  # only admin can create/update/delete

    def get_queryset(self):
        staff_id = self.kwargs['staff_id']
        return Bill.objects.filter(staff_id=staff_id)

    def perform_create(self, serializer):
        staff_id = self.kwargs['staff_id']
        staff_instance = Staff.objects.get(id=staff_id)
        # auto-fill purchased_by
        serializer.save(staff=staff_instance, purchased_by=staff_instance.name)
