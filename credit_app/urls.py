from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('profile/setup/', views.profile_setup, name='profile_setup'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Bank
    path('bank/add/', views.add_bank_account, name='add_bank_account'),
    path('bank/accounts/', views.bank_accounts_list, name='bank_accounts'),
    path('bank/delete/<int:pk>/', views.delete_bank_account, name='delete_bank_account'),

    # Loans
    path('loan/apply/', views.apply_loan, name='apply_loan'),
    path('loan/result/<int:pk>/', views.loan_result, name='loan_result'),
    path('loan/history/', views.loan_history, name='loan_history'),

    # Credit Report
    path('credit/report/', views.credit_report, name='credit_report'),

    # Admin
    path('officer/dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Rest APIs (For Decoupled Vercel Frontend)
    path('api/register/', api_views.api_register, name='api_register'),
    path('api/login/', api_views.api_login, name='api_login'),
    path('api/profile/', api_views.api_profile, name='api_profile'),
    path('api/dashboard/', api_views.api_dashboard, name='api_dashboard'),
    path('api/bank/', api_views.api_bank_accounts, name='api_bank_accounts'),
    path('api/bank/delete/<int:pk>/', api_views.api_bank_account_delete, name='api_bank_account_delete'),
    path('api/loan/apply/', api_views.api_loan_apply, name='api_loan_apply'),
    path('api/loan/history/', api_views.api_loan_history, name='api_loan_history'),
    path('api/credit/report/', api_views.api_credit_report, name='api_credit_report'),
    path('api/officer/dashboard/', api_views.api_officer_dashboard, name='api_officer_dashboard'),
    path('api/pan/verify/', api_views.api_pan_verify, name='api_pan_verify'),
]

