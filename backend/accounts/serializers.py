from rest_framework import serializers
from .models import MonthlySheet, ExpenseHead, SubExpenseHead, ExpenseItem

class ExpenseItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseItem
        fields = '__all__'
        read_only_fields = ['sub_expense_head']

class SubExpenseHeadSerializer(serializers.ModelSerializer):
    items = ExpenseItemSerializer(many=True, read_only=True)
    expense_head_name = serializers.CharField(source='expense_head.name', read_only=True)

    class Meta:
        model = SubExpenseHead
        fields = ['id', 'name', 'total_sub_expense', 'expense_head_name', 'items']
        read_only_fields = ['monthly_sheet', 'expense_head']

class MonthlySheetSerializer(serializers.ModelSerializer):
    sub_heads_in_sheet = SubExpenseHeadSerializer(many=True, read_only=True)
    
    class Meta:
        model = MonthlySheet
        fields = ['id', 'month', 'year', 'total_monthly_expense', 'is_approved', 'sub_heads_in_sheet']

class ExpenseHeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseHead
        fields = ['id', 'name']
