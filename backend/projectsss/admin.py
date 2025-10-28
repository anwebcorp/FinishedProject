from django.contrib import admin
from .models import (
    Project, Head, DailyExpense, MonthlyExpense,
    Category, SubCategory, Bill, BillImage, FinancialStatus,
    Supplier, SupplierPayment, SupplierBill
)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Head)
class HeadAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "type", "project")
    list_filter = ("type", "project")
    search_fields = ("name",)


@admin.register(DailyExpense)
class DailyExpenseAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "head")
    search_fields = ("title",)
    list_filter = ("head",)


@admin.register(MonthlyExpense)
class MonthlyExpenseAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "daily_expense")
    search_fields = ("title",)
    list_filter = ("daily_expense",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "month")
    search_fields = ("title",)
    list_filter = ("month",)


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category")
    search_fields = ("title",)
    list_filter = ("category",)

class BillImageInline(admin.TabularInline):
    model = BillImage
    extra = 1


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('id', 'voucher_no', 'date', 'amount', 'approved_by', 'month', 'category', 'subcategory')
    search_fields = ('voucher_no', 'description', 'approved_by')
    list_filter = ('date', 'month', 'category')
    inlines = [BillImageInline]


@admin.register(FinancialStatus)
class FinancialStatusAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "amount", "date", "source", "head")
    list_filter = ("source", "date", "head")
    search_fields = ("name",)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "head")
    search_fields = ("name",)
    list_filter = ("head",)


@admin.register(SupplierPayment)
class SupplierPaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "voucher_no", "supplier", "project", "amount", "date")
    search_fields = ("voucher_no", "description")
    list_filter = ("supplier", "project", "date")


@admin.register(SupplierBill)
class SupplierBillAdmin(admin.ModelAdmin):
    list_display = ("id", "bill_no", "supplier", "project", "amount", "date")
    search_fields = ("bill_no", "description")
    list_filter = ("supplier", "project", "date")
