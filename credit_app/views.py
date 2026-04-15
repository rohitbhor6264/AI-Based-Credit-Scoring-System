from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Avg
from django.utils import timezone

from .models import CustomerProfile, BankAccount, LoanApplication, CreditScoreHistory, AIModelLog
from .forms import UserRegistrationForm, CustomerProfileForm, BankAccountForm, LoanApplicationForm
from .ai_engine import CreditScoringEngine


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! Please complete your profile.')
            return redirect('profile_setup')
    else:
        form = UserRegistrationForm()
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid credentials. Please try again.')
    return render(request, 'auth/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def profile_setup(request):
    try:
        profile = request.user.profile
        existing = True
    except CustomerProfile.DoesNotExist:
        profile = None
        existing = False

    if request.method == 'POST':
        form = CustomerProfileForm(request.POST, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.pan_verified = True  # Auto-verify for demo
            profile.save()
            messages.success(request, 'Profile saved successfully!')
            return redirect('dashboard')
    else:
        form = CustomerProfileForm(instance=profile)

    return render(request, 'profile/setup.html', {'form': form, 'existing': existing})


@login_required
def dashboard(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        messages.warning(request, 'Please complete your profile first.')
        return redirect('profile_setup')

    bank_accounts = BankAccount.objects.filter(customer=profile)
    loan_applications = LoanApplication.objects.filter(customer=profile).order_by('-applied_at')[:5]
    score_history = CreditScoreHistory.objects.filter(customer=profile).order_by('-score_date')[:6]

    # Stats
    total_loans = LoanApplication.objects.filter(customer=profile).count()
    approved_loans = LoanApplication.objects.filter(customer=profile, status='approved').count()
    pending_loans = LoanApplication.objects.filter(customer=profile, status__in=['pending', 'under_review']).count()
    latest_score = score_history.first()

    context = {
        'profile': profile,
        'bank_accounts': bank_accounts,
        'loan_applications': loan_applications,
        'score_history': score_history,
        'total_loans': total_loans,
        'approved_loans': approved_loans,
        'pending_loans': pending_loans,
        'latest_score': latest_score,
    }
    return render(request, 'dashboard/index.html', context)


@login_required
def add_bank_account(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return redirect('profile_setup')

    if request.method == 'POST':
        form = BankAccountForm(request.POST)
        if form.is_valid():
            account = form.save(commit=False)
            account.customer = profile
            # If marked as primary, unset others
            if account.is_primary:
                BankAccount.objects.filter(customer=profile).update(is_primary=False)
            account.save()
            messages.success(request, f'Bank account added successfully!')
            return redirect('dashboard')
    else:
        form = BankAccountForm()

    return render(request, 'bank/add_account.html', {'form': form})


@login_required
def bank_accounts_list(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return redirect('profile_setup')

    accounts = BankAccount.objects.filter(customer=profile)
    return render(request, 'bank/list.html', {'accounts': accounts, 'profile': profile})


@login_required
def delete_bank_account(request, pk):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return redirect('profile_setup')

    account = get_object_or_404(BankAccount, pk=pk, customer=profile)
    if request.method == 'POST':
        account.delete()
        messages.success(request, 'Bank account removed.')
    return redirect('bank_accounts')


@login_required
def apply_loan(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        messages.warning(request, 'Please complete your profile first.')
        return redirect('profile_setup')

    if not BankAccount.objects.filter(customer=profile, is_active=True).exists():
        messages.warning(request, 'Please add a bank account before applying for a loan.')
        return redirect('add_bank_account')

    if request.method == 'POST':
        form = LoanApplicationForm(profile, request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.customer = profile
            application.status = 'under_review'
            application.save()

            # Run AI scoring
            engine = CreditScoringEngine()
            bank_account = application.bank_account

            try:
                result = engine.score_application(profile, bank_account, application)

                # Update application with AI results
                application.credit_score = result['credit_score']
                application.ai_approval_probability = result['approval_probability']
                application.risk_category = result['risk_category']
                application.emi_estimated = result['proposed_emi']
                application.interest_rate = result['interest_rate']
                application.dti_ratio = result['dti_ratio']
                application.status = result['status']

                if result['status'] == 'approved':
                    application.loan_amount_approved = result['approved_amount']
                elif result['status'] == 'conditional':
                    application.loan_amount_approved = result['approved_amount']
                    application.conditions = "Conditional approval subject to verification of documents."
                else:
                    application.rejection_reason = "; ".join(result['rejection_flags']) or "Does not meet eligibility criteria"

                application.reviewed_at = timezone.now()
                application.save()

                # Save credit score history
                CreditScoreHistory.objects.create(
                    customer=profile,
                    score=result['credit_score'],
                    factors_positive=result['positive_factors'],
                    factors_negative=result['negative_factors'],
                )

                # Save AI log
                AIModelLog.objects.create(
                    loan_application=application,
                    model_version=result['model_version'],
                    input_features=result['input_features'],
                    feature_importance=result['feature_importance'],
                    prediction_confidence=result['approval_probability'],
                    processing_time_ms=result['processing_time_ms'],
                )

                messages.success(request, 'Loan application processed by AI engine!')
                return redirect('loan_result', pk=application.pk)

            except Exception as e:
                application.status = 'pending'
                application.save()
                messages.error(request, f'AI scoring error: {str(e)}')
                return redirect('dashboard')
    else:
        form = LoanApplicationForm(profile)

    return render(request, 'loan/apply.html', {'form': form, 'profile': profile})


@login_required
def loan_result(request, pk):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return redirect('profile_setup')

    application = get_object_or_404(LoanApplication, pk=pk, customer=profile)

    ai_log = None
    try:
        ai_log = application.ai_log
    except AIModelLog.DoesNotExist:
        pass

    context = {
        'application': application,
        'ai_log': ai_log,
        'profile': profile,
    }
    return render(request, 'loan/result.html', context)


@login_required
def loan_history(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return redirect('profile_setup')

    applications = LoanApplication.objects.filter(customer=profile).order_by('-applied_at')
    return render(request, 'loan/history.html', {'applications': applications, 'profile': profile})


@login_required
def credit_report(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return redirect('profile_setup')

    score_history = CreditScoreHistory.objects.filter(customer=profile).order_by('-score_date')[:12]
    latest_score = score_history.first()

    context = {
        'profile': profile,
        'score_history': score_history,
        'latest_score': latest_score,
    }
    return render(request, 'credit/report.html', context)


# --- Admin / Officer Views ---
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('dashboard')

    total_customers = CustomerProfile.objects.count()
    total_applications = LoanApplication.objects.count()
    approved = LoanApplication.objects.filter(status='approved').count()
    rejected = LoanApplication.objects.filter(status='rejected').count()
    pending = LoanApplication.objects.filter(status__in=['pending', 'under_review']).count()

    recent_apps = LoanApplication.objects.select_related('customer').order_by('-applied_at')[:20]
    avg_score = CreditScoreHistory.objects.aggregate(avg=Avg('score'))['avg'] or 0

    context = {
        'total_customers': total_customers,
        'total_applications': total_applications,
        'approved': approved,
        'rejected': rejected,
        'pending': pending,
        'approval_rate': round(approved / total_applications * 100, 1) if total_applications > 0 else 0,
        'recent_apps': recent_apps,
        'avg_score': round(avg_score),
    }
    return render(request, 'admin_panel/dashboard.html', context)


def api_pan_verify(request):
    """AJAX endpoint to simulate PAN verification"""
    pan = request.GET.get('pan', '').upper()
    import re
    if re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', pan):
        # Simulate PAN lookup
        pan_type_map = {
            'P': 'Individual', 'C': 'Company', 'H': 'HUF',
            'F': 'Firm', 'A': 'AOP', 'T': 'Trust'
        }
        pan_type = pan_type_map.get(pan[3], 'Individual')
        return JsonResponse({
            'valid': True,
            'pan_type': pan_type,
            'message': f'PAN verified ✓ - {pan_type} PAN'
        })
    return JsonResponse({'valid': False, 'message': 'Invalid PAN format'})
