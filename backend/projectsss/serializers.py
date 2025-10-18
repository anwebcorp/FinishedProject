from rest_framework import serializers
from .models import (
    Project, Head, DailyExpense, MonthlyExpense, Category,
    SubCategory, Bill, FinancialStatus,
    Supplier, SupplierPayment, SupplierBill , BillImage
)
from django.utils import timezone
from django.db.models import Sum


# ---------------- BILL ----------------

class BillImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = BillImage
        fields = ['id' , 'image']

class BillSerializer(serializers.ModelSerializer):
    month_id = serializers.PrimaryKeyRelatedField(
        queryset=MonthlyExpense.objects.all(),
        source='month',
        write_only=True
    )
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True
    )
    subcategory_id = serializers.PrimaryKeyRelatedField(
        queryset=SubCategory.objects.all(),
        source='subcategory',
        write_only=True
    )
    
    images = BillImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
    child=serializers.ImageField(), write_only=True, required=False)
    
    month_name = serializers.CharField(source='month.title', read_only=True)
    category_name = serializers.CharField(source='category.title', read_only=True)
    subcategory_name = serializers.CharField(source='subcategory.title', read_only=True)

    class Meta:
        model = Bill
        fields = [
            'id', 'voucher_no', 'date', 'amount', 'description', 
            'approved_by', 'bill_image', 'month', 'category', 'subcategory',
            'month_id', 'category_id', 'subcategory_id',
            'month_name', 'category_name', 'subcategory_name' , 'images', 'uploaded_images'
        ]
    
    def create(self, validated_data):
        uploaded_images = validated_data.pop("uploaded_images", [])
        bill = Bill.objects.create(**validated_data)

        for image in uploaded_images:
            BillImage.objects.create(bill=bill, image=image)

        return bill

    def validate_voucher_no(self, value):
        current_year = timezone.now().year
        if Bill.objects.filter(voucher_no=value, date__year=current_year).exists():
            raise serializers.ValidationError("Voucher number already exists for this year.")
        return value

    def create(self, validated_data):
        # Extract the nested objects
        month = validated_data.get('month')
        category = validated_data.get('category')
        subcategory = validated_data.get('subcategory')

        # Create the bill instance
        bill = Bill.objects.create(
            month=month,
            category=category,
            subcategory=subcategory,
            voucher_no=validated_data.get('voucher_no'),
            date=validated_data.get('date'),
            amount=validated_data.get('amount'),
            description=validated_data.get('description'),
            approved_by=validated_data.get('approved_by'),
            bill_image=validated_data.get('bill_image')
        )
        return bill


# ---------------- SUBCATEGORY ----------------
class SubCategorySerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    bills = BillSerializer(source="sub_bills", many=True, read_only=True)  # ✅ corrected

    class Meta:
        model = SubCategory
        fields = ['id', 'title', 'total_amount', 'bills']

    def get_total_amount(self, obj):
        return obj.sub_bills.aggregate(total=Sum('amount'))['total'] or 0   # ✅ corrected


# ---------------- CATEGORY ----------------
class CategorySerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    subcategories = SubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'title', 'total_amount', 'subcategories']

    def get_total_amount(self, obj):
        return Bill.objects.filter(subcategory__category=obj).aggregate(total=Sum("amount"))["total"] or 0


# ---------------- MONTHLY EXPENSE ----------------
class MonthlyExpenseSerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    categories = CategorySerializer(many=True, read_only=True)

    class Meta:
        model = MonthlyExpense
        fields = ['id', 'title', 'total_amount', 'categories']

    def get_total_amount(self, obj):
        return sum([
            sum([sub.sub_bills.aggregate(total=Sum('amount'))['total'] or 0 for sub in cat.subcategories.all()])
            for cat in obj.categories.all()
        ])


# ---------------- DAILY EXPENSE ----------------
class DailyExpenseSerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    months = MonthlyExpenseSerializer(many=True, read_only=True)

    class Meta:
        model = DailyExpense
        fields = ['id', 'title', 'total_amount', 'months']

    def get_total_amount(self, obj):
        return sum([
            sum([
                sum([sub.sub_bills.aggregate(total=Sum('amount'))['total'] or 0 for sub in cat.subcategories.all()])
                for cat in month.categories.all()
            ])
            for month in obj.months.all()
        ])


# ---------------- HEAD ----------------
class HeadSerializer(serializers.ModelSerializer):
    months = MonthlyExpenseSerializer(many=True, read_only=True)

    class Meta:
        model = Head
        fields = ['id', 'name', 'type', 'months']


# ---------------- PROJECT ----------------
class ProjectSerializer(serializers.ModelSerializer):
    heads = HeadSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = ['id', 'name', 'heads']


# ---------------- FINANCIAL STATUS ----------------
class FinancialStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialStatus
        fields = ['id', 'name', 'date', 'amount', 'source']


# ---------------- SUPPLIER ----------------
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
        return self.get_total_paid(obj) - self.get_total_received(obj)

    def get_balance_status(self, obj):
        balance = self.get_balance(obj)
        if balance > 0:
            return "Supplier has to pay the company."
        elif balance < 0:
            return "Company has to pay the supplier."
        return "Settled"


# ---------------- SUPPLIER PAYMENTS ----------------
class SupplierPaymentSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)

    class Meta:
        model = SupplierPayment
        fields = [
            "id", "voucher_no", "supplier", "supplier_name",
            "project", "project_name", "amount", "date", "description", "bill_image"
        ]


# ---------------- SUPPLIER BILLS ----------------
class SupplierBillSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)

    class Meta:
        model = SupplierBill
        fields = [
            "id", "bill_no", "supplier", "supplier_name",
            "project", "project_name", "amount", "date", "description", "bill_image"
]