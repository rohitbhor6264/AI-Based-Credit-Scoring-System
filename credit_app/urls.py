from django.urls import path
from . import views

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

    # API
    path('api/pan/verify/', views.api_pan_verify, name='api_pan_verify'),
]
