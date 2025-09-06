# serializers.py
from rest_framework import serializers
from .models import Project, Head, DailyExpense, MonthlyExpense, Category, SubCategory, Staff, Bill , FinancialStatus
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


class StaffSerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Staff
        fields = ['id', 'name', 'total_amount']

    def get_total_amount(self, obj):
        total = obj.bills.aggregate(total=Sum('amount'))['total'] or 0
        return total


class SubCategorySerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    staff = StaffSerializer(many=True, read_only=True, source='staff_members')  # <- correct related_name

    class Meta:
        model = SubCategory
        fields = ['id', 'title', 'total_amount', 'staff']

    def get_total_amount(self, obj):
        return sum([s.bills.aggregate(total=Sum('amount'))['total'] or 0 for s in obj.staff_members.all()])


class CategorySerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    subcategories = SubCategorySerializer(many=True, read_only=True)  # remove source

    class Meta:
        model = Category
        fields = ['id', 'title', 'total_amount', 'subcategories']

    def get_total_amount(self, obj):
        return sum([
            sum([s.bills.aggregate(total=Sum('amount'))['total'] or 0 for s in sub.staff_members.all()])
            for sub in obj.subcategories.all()
        ])


class MonthlyExpenseSerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    categories = CategorySerializer(many=True, read_only=True)

    class Meta:
        model = MonthlyExpense
        fields = ['id', 'title', 'total_amount', 'categories']

    def get_total_amount(self, obj):
        # sum directly from categories → subcategories → staff → bills
        return sum([
            sum([
                sum([s.bills.aggregate(total=Sum('amount'))['total'] or 0 for s in sub.staff_members.all()])
                for sub in cat.subcategories.all()
            ])
            for cat in obj.categories.all()
        ])


class DailyExpenseSerializer(serializers.ModelSerializer):
    total_amount = serializers.SerializerMethodField()
    months = MonthlyExpenseSerializer(many=True, read_only=True)

    class Meta:
        model = DailyExpense
        fields = ['id', 'title', 'total_amount', 'months']

    def get_total_amount(self, obj):
        # sum directly from months → categories → subcategories → staff → bills
        return sum([
            sum([
                sum([
                    sum([s.bills.aggregate(total=Sum('amount'))['total'] or 0 for s in sub.staff_members.all()])
                    for sub in cat.subcategories.all()
                ])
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
