from django.contrib import admin
from .models import CustomerProfile, BankAccount, LoanApplication, CreditScoreHistory, AIModelLog


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'pan_number', 'pan_verified', 'monthly_income', 'credit_history', 'created_at']
    search_fields = ['full_name', 'pan_number', 'email', 'phone']
    list_filter = ['pan_verified', 'employment_type', 'education', 'credit_history']
    readonly_fields = ['customer_id', 'created_at', 'updated_at']


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ['account_holder_name', 'bank_name', 'account_number', 'account_type', 'is_primary', 'pan_linked']
    list_filter = ['bank_name', 'account_type', 'is_primary', 'pan_linked']
    search_fields = ['account_holder_name', 'account_number', 'ifsc_code']


@admin.register(LoanApplication)
class LoanApplicationAdmin(admin.ModelAdmin):
    list_display = ['application_id', 'customer', 'loan_type', 'loan_amount_requested', 'credit_score', 'status', 'applied_at']
    list_filter = ['status', 'loan_type', 'risk_category']
    search_fields = ['customer__full_name', 'customer__pan_number']
    readonly_fields = ['application_id', 'applied_at']


@admin.register(CreditScoreHistory)
class CreditScoreHistoryAdmin(admin.ModelAdmin):
    list_display = ['customer', 'score', 'model_version', 'score_date']
    list_filter = ['model_version']


@admin.register(AIModelLog)
class AIModelLogAdmin(admin.ModelAdmin):
    list_display = ['loan_application', 'model_version', 'prediction_confidence', 'processing_time_ms', 'created_at']
    readonly_fields = ['created_at']
