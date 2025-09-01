from django.contrib import admin
from .models import MonthlySheet, ExpenseHead, SubExpenseHead, ExpenseItem


# ---- Inline for ExpenseItem inside SubExpenseHead ----
class ExpenseItemInline(admin.TabularInline):
    model = ExpenseItem
    extra = 1   # kitni empty rows default me show hongi


# ---- SubExpenseHead Admin (with inline ExpenseItems) ----
class SubExpenseHeadAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "expense_head", "monthly_sheet", "total_sub_expense")
    list_filter = ("expense_head", "monthly_sheet")
    search_fields = ("name",)
    inlines = [ExpenseItemInline]


# ---- Inline for SubExpenseHead inside MonthlySheet ----
class SubExpenseHeadInline(admin.TabularInline):
    model = SubExpenseHead
    extra = 1


# ---- MonthlySheet Admin ----
class MonthlySheetAdmin(admin.ModelAdmin):
    list_display = ("id", "month", "year", "total_monthly_expense", "is_approved", "created_by")
    list_filter = ("year", "is_approved")
    search_fields = ("month", "year")
    inlines = [SubExpenseHeadInline]


# ---- ExpenseHead Admin ----
class ExpenseHeadAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "created_by")
    search_fields = ("name",)


# ---- ExpenseItem Admin (standalone) ----
class ExpenseItemAdmin(admin.ModelAdmin):
    list_display = ("id", "expense_type", "date", "amount", "purchased_by", "paid_at", "approved_by", "sub_expense_head")
    list_filter = ("date", "expense_type")
    search_fields = ("expense_type", "purchased_by", "paid_at", "approved_by")


# ---- Register Models ----
admin.site.register(MonthlySheet, MonthlySheetAdmin)
admin.site.register(ExpenseHead, ExpenseHeadAdmin)
admin.site.register(SubExpenseHead, SubExpenseHeadAdmin)
admin.site.register(ExpenseItem, ExpenseItemAdmin)
