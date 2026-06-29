from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Avg
from decimal import Decimal
import datetime
import re

from .models import CustomerProfile, BankAccount, LoanApplication, CreditScoreHistory, AIModelLog
from .ai_engine import CreditScoringEngine


def clean_decimal(val):
    if val is None:
        return 0.0
    return float(val)


def serialize_profile(profile):
    return {
        'id': profile.id,
        'customer_id': str(profile.customer_id),
        'pan_number': profile.pan_number,
        'pan_verified': profile.pan_verified,
        'full_name': profile.full_name,
        'date_of_birth': profile.date_of_birth.strftime('%Y-%m-%d'),
        'gender': profile.gender,
        'phone': profile.phone,
        'email': profile.email,
        'address': profile.address,
        'city': profile.city,
        'state': profile.state,
        'pincode': profile.pincode,
        'property_area': profile.property_area,
        'employment_type': profile.employment_type,
        'employer_name': profile.employer_name,
        'monthly_income': clean_decimal(profile.monthly_income),
        'co_applicant_income': clean_decimal(profile.co_applicant_income),
        'education': profile.education,
        'dependents': profile.dependents,
        'married': profile.married,
        'credit_history': profile.credit_history,
        'existing_loans': profile.existing_loans,
        'existing_emi': clean_decimal(profile.existing_emi),
        'age': profile.age,
    }


def serialize_bank(acc):
    return {
        'id': acc.id,
        'bank_name': acc.bank_name,
        'bank_name_display': acc.get_bank_name_display(),
        'account_number': acc.account_number,
        'account_number_masked': f"{acc.account_number[-4:].rjust(len(acc.account_number), '*')}",
        'ifsc_code': acc.ifsc_code,
        'account_type': acc.account_type,
        'account_type_display': acc.get_account_type_display(),
        'account_holder_name': acc.account_holder_name,
        'branch_name': acc.branch_name,
        'account_balance': clean_decimal(acc.account_balance),
        'account_opened_date': acc.account_opened_date.strftime('%Y-%m-%d'),
        'is_primary': acc.is_primary,
        'is_active': acc.is_active,
        'pan_linked': acc.pan_linked,
        'avg_monthly_balance': clean_decimal(acc.avg_monthly_balance),
        'bounce_count': acc.bounce_count,
    }


def serialize_loan(loan):
    return {
        'id': loan.id,
        'application_id': str(loan.application_id),
        'loan_type': loan.loan_type,
        'loan_type_display': loan.get_loan_type_display(),
        'loan_amount_requested': clean_decimal(loan.loan_amount_requested),
        'loan_amount_approved': clean_decimal(loan.loan_amount_approved) if loan.loan_amount_approved else 0.0,
        'tenure_years': loan.tenure_years,
        'bank_account_id': loan.bank_account.id if loan.bank_account else None,
        'bank_name': loan.bank_account.get_bank_name_display() if loan.bank_account else 'N/A',
        'status': loan.status,
        'status_display': loan.get_status_display(),
        'applied_at': loan.applied_at.strftime('%Y-%m-%d %H:%M:%S') if loan.applied_at else None,
        'credit_score': loan.credit_score,
        'ai_approval_probability': loan.ai_approval_probability,
        'risk_category': loan.risk_category,
        'interest_rate': float(loan.interest_rate) if loan.interest_rate else None,
        'emi_estimated': clean_decimal(loan.emi_estimated),
        'dti_ratio': float(loan.dti_ratio) if loan.dti_ratio else None,
        'rejection_reason': loan.rejection_reason,
        'conditions': loan.conditions,
    }


@api_view(['POST'])
@permission_classes([AllowAny])
def api_register(request):
    username = request.data.get('username')
    password = request.data.get('password')
    email = request.data.get('email')
    
    if not username or not password or not email:
        return Response({'error': 'Please provide username, password and email'}, status=status.HTTP_400_BAD_REQUEST)
        
    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
    user = User.objects.create_user(username=username, password=password, email=email)
    token, _ = Token.objects.get_or_create(user=user)
    
    return Response({
        'token': token.key,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff
        },
        'has_profile': False
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def api_login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response({'error': 'Please provide username and password'}, status=status.HTTP_400_BAD_REQUEST)
        
    user = authenticate(username=username, password=password)
    if not user:
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        
    token, _ = Token.objects.get_or_create(user=user)
    has_profile = CustomerProfile.objects.filter(user=user).exists()
    
    return Response({
        'token': token.key,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff
        },
        'has_profile': has_profile
    })


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_profile(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        profile = None
        
    if request.method == 'GET':
        if not profile:
            return Response({'has_profile': False}, status=status.HTTP_200_OK)
        return Response({
            'has_profile': True,
            'profile': serialize_profile(profile)
        })
        
    elif request.method == 'POST':
        data = request.data
        pan_number = data.get('pan_number', '').upper()
        full_name = data.get('full_name')
        date_of_birth = data.get('date_of_birth')
        gender = data.get('gender')
        phone = data.get('phone')
        email = data.get('email')
        address = data.get('address')
        city = data.get('city')
        state = data.get('state')
        pincode = data.get('pincode')
        property_area = data.get('property_area', 'urban')
        employment_type = data.get('employment_type')
        employer_name = data.get('employer_name', '')
        monthly_income = data.get('monthly_income')
        co_applicant_income = data.get('co_applicant_income', 0)
        education = data.get('education')
        dependents = data.get('dependents', 0)
        married = str(data.get('married')).lower() in ['true', '1', 'yes', 'on']
        credit_history = str(data.get('credit_history')).lower() in ['true', '1', 'yes', 'on']
        existing_loans = data.get('existing_loans', 0)
        existing_emi = data.get('existing_emi', 0)
        
        # Validation
        if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', pan_number):
            return Response({'error': 'Invalid PAN format. Must be 5 letters, 4 numbers, 1 letter (e.g. ABCDE1234F).'}, status=status.HTTP_400_BAD_REQUEST)
            
        if CustomerProfile.objects.filter(pan_number=pan_number).exclude(user=request.user).exists():
            return Response({'error': 'PAN number is already registered with another account.'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            dob_parsed = datetime.datetime.strptime(str(date_of_birth), '%Y-%m-%d').date()
        except Exception:
            return Response({'error': 'Invalid date of birth format. Use YYYY-MM-DD.'}, status=status.HTTP_400_BAD_REQUEST)
            
        if profile is None:
            profile = CustomerProfile.objects.create(
                user=request.user,
                pan_number=pan_number,
                pan_verified=True,
                full_name=full_name,
                date_of_birth=dob_parsed,
                gender=gender,
                phone=phone,
                email=email,
                address=address,
                city=city,
                state=state,
                pincode=pincode,
                property_area=property_area,
                employment_type=employment_type,
                employer_name=employer_name,
                monthly_income=Decimal(str(monthly_income)),
                co_applicant_income=Decimal(str(co_applicant_income)),
                education=education,
                dependents=int(dependents),
                married=married,
                credit_history=credit_history,
                existing_loans=int(existing_loans),
                existing_emi=Decimal(str(existing_emi))
            )
        else:
            profile.pan_number = pan_number
            profile.full_name = full_name
            profile.date_of_birth = dob_parsed
            profile.gender = gender
            profile.phone = phone
            profile.email = email
            profile.address = address
            profile.city = city
            profile.state = state
            profile.pincode = pincode
            profile.property_area = property_area
            profile.employment_type = employment_type
            profile.employer_name = employer_name
            profile.monthly_income = Decimal(str(monthly_income))
            profile.co_applicant_income = Decimal(str(co_applicant_income))
            profile.education = education
            profile.dependents = int(dependents)
            profile.married = married
            profile.credit_history = credit_history
            profile.existing_loans = int(existing_loans)
            profile.existing_emi = Decimal(str(existing_emi))
            profile.save()
            
        return Response({
            'success': True,
            'profile': serialize_profile(profile)
        })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_dashboard(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return Response({'has_profile': False}, status=status.HTTP_200_OK)
        
    bank_accounts = BankAccount.objects.filter(customer=profile)
    loan_applications = LoanApplication.objects.filter(customer=profile).order_by('-applied_at')[:5]
    score_history = CreditScoreHistory.objects.filter(customer=profile).order_by('-score_date')[:6]
    
    total_loans = LoanApplication.objects.filter(customer=profile).count()
    approved_loans = LoanApplication.objects.filter(customer=profile, status='approved').count()
    pending_loans = LoanApplication.objects.filter(customer=profile, status__in=['pending', 'under_review']).count()
    
    latest_score_obj = score_history.first()
    latest_score = latest_score_obj.score if latest_score_obj else None
    
    return Response({
        'has_profile': True,
        'profile': serialize_profile(profile),
        'bank_accounts': [serialize_bank(b) for b in bank_accounts],
        'recent_applications': [serialize_loan(l) for l in loan_applications],
        'score_history': [{
            'score': h.score,
            'date': h.score_date.strftime('%Y-%m-%d')
        } for h in score_history],
        'stats': {
            'total_loans': total_loans,
            'approved_loans': approved_loans,
            'pending_loans': pending_loans,
            'latest_score': latest_score
        }
    })


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_bank_accounts(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return Response({'error': 'Please complete your profile first.'}, status=status.HTTP_400_BAD_REQUEST)
        
    if request.method == 'GET':
        accounts = BankAccount.objects.filter(customer=profile)
        return Response([serialize_bank(a) for a in accounts])
        
    elif request.method == 'POST':
        data = request.data
        bank_name = data.get('bank_name')
        account_number = data.get('account_number')
        ifsc_code = data.get('ifsc_code', '').upper()
        account_type = data.get('account_type')
        account_holder_name = data.get('account_holder_name')
        branch_name = data.get('branch_name')
        account_balance = data.get('account_balance', 0)
        account_opened_date = data.get('account_opened_date')
        is_primary = str(data.get('is_primary')).lower() in ['true', '1', 'yes', 'on']
        avg_monthly_balance = data.get('avg_monthly_balance', 0)
        bounce_count = data.get('bounce_count', 0)
        
        try:
            opened_date_parsed = datetime.datetime.strptime(str(account_opened_date), '%Y-%m-%d').date()
        except Exception:
            return Response({'error': 'Invalid account opened date format. Use YYYY-MM-DD.'}, status=status.HTTP_400_BAD_REQUEST)
            
        if BankAccount.objects.filter(account_number=account_number).exists():
            return Response({'error': 'Account number is already registered.'}, status=status.HTTP_400_BAD_REQUEST)
            
        if is_primary:
            BankAccount.objects.filter(customer=profile).update(is_primary=False)
            
        account = BankAccount.objects.create(
            customer=profile,
            bank_name=bank_name,
            account_number=account_number,
            ifsc_code=ifsc_code,
            account_type=account_type,
            account_holder_name=account_holder_name,
            branch_name=branch_name,
            account_balance=Decimal(str(account_balance)),
            account_opened_date=opened_date_parsed,
            is_primary=is_primary,
            pan_linked=True,
            avg_monthly_balance=Decimal(str(avg_monthly_balance)),
            bounce_count=int(bounce_count)
        )
        
        return Response(serialize_bank(account), status=status.HTTP_201_CREATED)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def api_bank_account_delete(request, pk):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return Response({'error': 'Please complete your profile first.'}, status=status.HTTP_400_BAD_REQUEST)
        
    account = get_object_or_404(BankAccount, pk=pk, customer=profile)
    account.delete()
    return Response({'success': True, 'message': 'Bank account removed.'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_loan_apply(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return Response({'error': 'Please complete your profile first.'}, status=status.HTTP_400_BAD_REQUEST)
        
    bank_account_id = request.data.get('bank_account_id')
    if not bank_account_id:
        return Response({'error': 'Please select a bank account.'}, status=status.HTTP_400_BAD_REQUEST)
        
    bank_account = get_object_or_404(BankAccount, pk=bank_account_id, customer=profile, is_active=True)
    
    loan_type = request.data.get('loan_type')
    loan_amount_requested = request.data.get('loan_amount_requested')
    tenure_years = request.data.get('tenure_years')
    
    if not loan_type or not loan_amount_requested or not tenure_years:
        return Response({'error': 'Please provide loan type, amount requested and tenure.'}, status=status.HTTP_400_BAD_REQUEST)
        
    application = LoanApplication.objects.create(
        customer=profile,
        bank_account=bank_account,
        loan_type=loan_type,
        loan_amount_requested=Decimal(str(loan_amount_requested)),
        tenure_years=int(tenure_years),
        status='under_review'
    )
    
    engine = CreditScoringEngine()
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
        
        return Response({
            'success': True,
            'application': serialize_loan(application),
            'scoring_result': {
                'status': result['status'],
                'credit_score': result['credit_score'],
                'risk_category': result['risk_category'],
                'approved_amount': result['approved_amount'],
                'interest_rate': result['interest_rate'],
                'proposed_emi': result['proposed_emi'],
                'dti_ratio': result['dti_ratio'],
                'positive_factors': result['positive_factors'],
                'negative_factors': result['negative_factors'],
                'component_scores': result['component_scores'],
                'processing_time_ms': result['processing_time_ms']
            }
        })
    except Exception as e:
        application.status = 'pending'
        application.save()
        return Response({'error': f'AI scoring engine error: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_loan_history(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return Response({'error': 'Please complete your profile first.'}, status=status.HTTP_400_BAD_REQUEST)
        
    applications = LoanApplication.objects.filter(customer=profile).order_by('-applied_at')
    return Response([serialize_loan(a) for a in applications])


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_credit_report(request):
    try:
        profile = request.user.profile
    except CustomerProfile.DoesNotExist:
        return Response({'error': 'Please complete your profile first.'}, status=status.HTTP_400_BAD_REQUEST)
        
    score_history = CreditScoreHistory.objects.filter(customer=profile).order_by('-score_date')[:12]
    latest_score_obj = score_history.first()
    
    latest_score = {
        'id': latest_score_obj.id,
        'score': latest_score_obj.score,
        'date': latest_score_obj.score_date.strftime('%Y-%m-%d'),
        'factors_positive': latest_score_obj.factors_positive,
        'factors_negative': latest_score_obj.factors_negative
    } if latest_score_obj else None
    
    history_data = []
    for h in score_history:
        history_data.append({
            'id': h.id,
            'score': h.score,
            'date': h.score_date.strftime('%Y-%m-%d'),
            'factors_positive': h.factors_positive,
            'factors_negative': h.factors_negative
        })
        
    recent_application = LoanApplication.objects.filter(customer=profile, status__in=['approved', 'rejected', 'conditional']).order_by('-applied_at').first()
    ai_log = None
    if recent_application:
        try:
            ai_log_obj = recent_application.ai_log
            ai_log = {
                'model_version': ai_log_obj.model_version,
                'prediction_confidence': ai_log_obj.prediction_confidence,
                'processing_time_ms': ai_log_obj.processing_time_ms,
                'feature_importance': ai_log_obj.feature_importance,
                'input_features': ai_log_obj.input_features,
            }
        except AIModelLog.DoesNotExist:
            pass
            
    return Response({
        'profile': serialize_profile(profile),
        'latest_score': latest_score,
        'history': history_data,
        'ai_log': ai_log
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_officer_dashboard(request):
    if not request.user.is_staff:
        return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
    total_customers = CustomerProfile.objects.count()
    total_applications = LoanApplication.objects.count()
    approved = LoanApplication.objects.filter(status='approved').count()
    rejected = LoanApplication.objects.filter(status='rejected').count()
    pending = LoanApplication.objects.filter(status__in=['pending', 'under_review']).count()
    conditional = LoanApplication.objects.filter(status='conditional').count()
    
    recent_apps = LoanApplication.objects.select_related('customer').order_by('-applied_at')[:30]
    avg_score = CreditScoreHistory.objects.aggregate(avg=Avg('score'))['avg'] or 0
    
    serialized_apps = []
    for a in recent_apps:
        app_serialized = serialize_loan(a)
        app_serialized['customer_name'] = a.customer.full_name
        app_serialized['customer_pan'] = a.customer.pan_number
        serialized_apps.append(app_serialized)
        
    return Response({
        'stats': {
            'total_customers': total_customers,
            'total_applications': total_applications,
            'approved': approved,
            'rejected': rejected,
            'pending': pending,
            'conditional': conditional,
            'approval_rate': round(approved / total_applications * 100, 1) if total_applications > 0 else 0,
            'avg_score': round(avg_score)
        },
        'recent_applications': serialized_apps
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def api_pan_verify(request):
    pan = request.GET.get('pan', '').upper()
    if re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', pan):
        pan_type_map = {
            'P': 'Individual', 'C': 'Company', 'H': 'HUF',
            'F': 'Firm', 'A': 'AOP', 'T': 'Trust'
        }
        pan_type = pan_type_map.get(pan[3], 'Individual')
        return Response({
            'valid': True,
            'pan_type': pan_type,
            'message': f'PAN verified ✓ - {pan_type} PAN'
        })
    return Response({'valid': False, 'message': 'Invalid PAN format'}, status=status.HTTP_400_BAD_REQUEST)
