from rest_framework import serializers
from .models import Project, Head, DailyExpense, MonthlyExpense, Category, SubCategory, Bill, FinancialStatus
from django.utils import timezone
from django.db.models import Sum


class BillSerializer(serializers.ModelSerializer):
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
        return sum([
            sub.bills.aggregate(total=Sum('amount'))['total'] or 0
            for sub in obj.subcategories.all()
        ])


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
