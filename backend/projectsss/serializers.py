from rest_framework import serializers
from .models import Project, Head, DailyExpense, MonthlyExpense, Category, SubCategory, Bill, FinancialStatus, Supplier, SupplierPayment, SupplierBill
from django.utils import timezone
from django.db.models import Sum


class BillSerializer(serializers.ModelSerializer):
    # Dropdown ke liye IDs accept karenge
    month_id = serializers.PrimaryKeyRelatedField(
        queryset=MonthlyExpense.objects.all(),
        source="month",
        write_only=True
    )
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source="category",
        write_only=True
    )
    subcategory_id = serializers.PrimaryKeyRelatedField(
        queryset=SubCategory.objects.all(),
        source="subcategory",
        write_only=True
    )

    class Meta:
        model = Bill
        fields = '__all__'

    def validate_voucher_no(self, value):
        current_year = timezone.now().year
        if Bill.objects.filter(voucher_no=value, date__year=current_year).exists():
            raise serializers.ValidationError("Voucher number already exists for this year.")
        return value



class SubCategorySerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    bills = BillSerializer(many=True, read_only=True)  # direct bills

    class Meta:
        model = SubCategory
        fields = ['id', 'title', 'total_amount', 'bills']

    def get_total_amount(self, obj):
        return obj.bills.aggregate(total=Sum('amount'))['total'] or 0


class CategorySerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    subcategories = SubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'title', 'total_amount', 'subcategories']

    def get_total_amount(self, obj):
        return Bill.objects.filter(subcategory__category=obj).aggregate(total=Sum("amount"))["total"] or 0



class MonthlyExpenseSerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    categories = CategorySerializer(many=True, read_only=True)

    class Meta:
        model = MonthlyExpense
        fields = ['id', 'title', 'total_amount', 'categories']

    def get_total_amount(self, obj):
        return sum([
            sum([sub.bills.aggregate(total=Sum('amount'))['total'] or 0 for sub in cat.subcategories.all()])
            for cat in obj.categories.all()
        ])


class DailyExpenseSerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    months = MonthlyExpenseSerializer(many=True, read_only=True)

    class Meta:
        model = DailyExpense
        fields = ['id', 'title', 'total_amount', 'months']

    def get_total_amount(self, obj):
        return sum([
            sum([
                sum([sub.bills.aggregate(total=Sum('amount'))['total'] or 0 for sub in cat.subcategories.all()])
                for cat in month.categories.all()
            ])
            for month in obj.months.all()
        ])


class HeadSerializer(serializers.ModelSerializer):
    months = MonthlyExpenseSerializer(many=True, read_only=True)

    class Meta:
        model = Head
        fields = ['id', 'name', 'type', 'months']


class ProjectSerializer(serializers.ModelSerializer):
    heads = HeadSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = ['id', 'name', 'heads']


class FinancialStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialStatus
        fields = ['id', 'name', 'date', 'amount', 'source']


class SupplierSerializer(serializers.ModelSerializer):
    total_paid = serializers.SerializerMethodField()
    total_received = serializers.SerializerMethodField()
    balance = serializers.SerializerMethodField()
    balance_status = serializers.SerializerMethodField()

    class Meta:
        model = Supplier
        fields = ["id", "name", "head", "total_paid", "total_received", "balance", "balance_status"]

    def get_total_paid(self, obj):
        return obj.payments.aggregate(total=Sum("amount"))["total"] or 0

    def get_total_received(self, obj):
        return obj.bills.aggregate(total=Sum("amount"))["total"] or 0

    def get_balance(self, obj):
        paid = self.get_total_paid(obj)
        received = self.get_total_received(obj)
        return paid - received

    def get_balance_status(self, obj):
        balance = self.get_balance(obj)
        if balance > 0:
            return "The supplier has to pay the company."
        elif balance < 0:
            return "The company has to pay the supplier."
        return "Settled"


class SupplierPaymentSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)

    class Meta:
        model = SupplierPayment
        fields = ["id", "voucher_no", "supplier", "supplier_name", "project", "project_name", "amount", "date", "description", "bill_image"]


class SupplierBillSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)

    class Meta:
        model = SupplierBill
        fields = ["id", "bill_no", "supplier", "supplier_name", "project", "project_name", "amount", "date", "description", "bill_image"]        
