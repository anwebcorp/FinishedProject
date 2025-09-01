from rest_framework import serializers
from .models import MonthlySheet, ExpenseHead, SubExpenseHead, ExpenseItem

class ExpenseItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseItem
        fields = '__all__'

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        request = self.context.get('request')
        if instance.bill_image and hasattr(instance.bill_image, 'url'):
            if request is not None:
                representation['bill_image'] = request.build_absolute_uri(instance.bill_image.url)
            else:
                representation['bill_image'] = instance.bill_image.url
        else:
            representation['bill_image'] = None
        return representation

class SubExpenseHeadSerializer(serializers.ModelSerializer):
    items = ExpenseItemSerializer(many=True, read_only=True)
    expense_head_name = serializers.CharField(source='expense_head.name', read_only=True)
    total_sub_expense = serializers.SerializerMethodField()
    expense_head = serializers.PrimaryKeyRelatedField(queryset=ExpenseHead.objects.all())
    monthly_sheet = serializers.PrimaryKeyRelatedField(queryset=MonthlySheet.objects.all())

    class Meta:
        model = SubExpenseHead
        fields = [
            'id', 'name', 'total_sub_expense', 'expense_head', 'monthly_sheet', 'expense_head_name', 'items'
        ]

    def get_total_sub_expense(self, obj):
        return sum(item.amount for item in obj.items.all())

class ExpenseHeadTotalSerializer(serializers.ModelSerializer):  # <-- This is the new name
    total_expense = serializers.SerializerMethodField()
    sub_heads_in_head = serializers.SerializerMethodField()

    class Meta:
        model = ExpenseHead
        fields = ['id', 'name', 'total_expense', 'sub_heads_in_head']

    def get_total_expense(self, obj):
        monthly_sheet = self.context.get('monthly_sheet')
        total = 0
        if not monthly_sheet:
            return total
        
        sub_heads = obj.sub_heads.filter(monthly_sheet=monthly_sheet)
        for sh in sub_heads:
            total += sum(item.amount for item in sh.items.all())
        return total

    def get_sub_heads_in_head(self, obj):
        monthly_sheet = self.context.get('monthly_sheet')
        if not monthly_sheet:
            return []
        sub_heads = obj.sub_heads.filter(monthly_sheet=monthly_sheet).prefetch_related('items')
        return SubExpenseHeadSerializer(sub_heads, many=True, context=self.context).data

class MonthlySheetSerializer(serializers.ModelSerializer):
    sub_heads_in_sheet = SubExpenseHeadSerializer(many=True, read_only=True)
    main_heads_in_sheet = serializers.SerializerMethodField()
    total_monthly_expense = serializers.SerializerMethodField()

    class Meta:
        model = MonthlySheet
        fields = [
            'id', 'month', 'year', 'total_monthly_expense', 'is_approved',
            'sub_heads_in_sheet', 'main_heads_in_sheet'
        ]

    def get_main_heads_in_sheet(self, obj):
        heads = ExpenseHead.objects.all()
        return ExpenseHeadTotalSerializer(  # <-- This is the new name
            heads, many=True, context={'monthly_sheet': obj, **self.context}
        ).data

    def get_total_monthly_expense(self, obj):
        return sum(sub_head.total_sub_expense for sub_head in obj.sub_heads_in_sheet.all())