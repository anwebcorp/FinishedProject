from django.contrib import admin
from .models import (
    Project, Head, DailyExpense, MonthlyExpense, 
    Category, SubCategory, Bill, FinancialStatus , Supplier, SupplierPayment, SupplierBill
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


@admin.register(MonthlyExpense)
class MonthlyExpenseAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "daily_expense")
    search_fields = ("title",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "month")
    search_fields = ("title",)


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category")
    search_fields = ("title",)


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = (
        "id", "voucher_no", "subcategory", "date", "amount",
        "expense_type", "purchased_by", "approved_by"
    )
    list_filter = ("date", "expense_type", "subcategory")
    search_fields = ("voucher_no", "purchased_by", "approved_by")


@admin.register(FinancialStatus)
class FinancialStatusAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "amount", "source", "date", "head")
    list_filter = ("source", "date")
    search_fields = ("name",)



@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "head")   # supplier list me show
    search_fields = ("name",)
    list_filter = ("head",)


@admin.register(SupplierPayment)
class SupplierPaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "voucher_no", "supplier", "project", "amount", "date")
    search_fields = ("voucher_no", "supplier__name", "project__name")
    list_filter = ("project", "supplier")
    ordering = ("-date",)


@admin.register(SupplierBill)
class SupplierBillAdmin(admin.ModelAdmin):
    list_display = ("id", "bill_no", "supplier", "project", "amount", "date")
    search_fields = ("bill_no", "supplier__name", "project__name")
    list_filter = ("project", "supplier")
    ordering = ("-date",)    
