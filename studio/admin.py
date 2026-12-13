from django.contrib import admin
from .models import Activity, Allocation, IncomeCategory, Lesson, OtherIncome, Payment, Student

@admin.register(Student, Lesson, Payment, OtherIncome, IncomeCategory)
class RecordAdmin(admin.ModelAdmin):
    list_display = ["__str__", "owner", "created_at"]
    list_filter = ["owner"]
    # Operational records are edited through validated application workflows.
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ["created_at", "owner", "text"]
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
