"""
Management command: python manage.py seed_demo
Creates demo users and sample data for testing
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from credit_app.models import CustomerProfile, BankAccount, LoanApplication, CreditScoreHistory, AIModelLog
from credit_app.ai_engine import CreditScoringEngine
from django.utils import timezone
import datetime
import random


SAMPLE_CUSTOMERS = [
    {
        'username': 'rahul_sharma', 'first_name': 'Rahul', 'last_name': 'Sharma', 'email': 'rahul@demo.com',
        'pan': 'ABCPS1234R', 'dob': '1988-05-14', 'gender': 'M', 'phone': '9876543210',
        'city': 'Mumbai', 'state': 'Maharashtra', 'pincode': '400001',
        'employment': 'salaried', 'education': 'post_graduate', 'income': 85000, 'co_income': 45000,
        'employer': 'Infosys Ltd', 'married': True, 'dependents': 2,
        'credit_history': True, 'existing_loans': 1, 'existing_emi': 15000, 'property_area': 'urban',
        'bank': {'bank': 'HDFC', 'acno': '50100123456789', 'ifsc': 'HDFC0001234', 'type': 'salary',
                 'balance': 125000, 'avg': 80000, 'credits': 90000, 'debits': 65000, 'bounces': 0},
    },
    {
        'username': 'priya_patel', 'first_name': 'Priya', 'last_name': 'Patel', 'email': 'priya@demo.com',
        'pan': 'BCDPQ5678P', 'dob': '1992-11-22', 'gender': 'F', 'phone': '9765432109',
        'city': 'Ahmedabad', 'state': 'Gujarat', 'pincode': '380001',
        'employment': 'self_employed', 'education': 'graduate', 'income': 55000, 'co_income': 0,
        'employer': 'Patel Textiles', 'married': False, 'dependents': 0,
        'credit_history': True, 'existing_loans': 0, 'existing_emi': 0, 'property_area': 'semi_urban',
        'bank': {'bank': 'SBI', 'acno': '31024567890123', 'ifsc': 'SBIN0001567', 'type': 'current',
                 'balance': 78000, 'avg': 55000, 'credits': 65000, 'debits': 48000, 'bounces': 1},
    },
    {
        'username': 'amit_singh', 'first_name': 'Amit', 'last_name': 'Singh', 'email': 'amit@demo.com',
        'pan': 'CEFAS9012A', 'dob': '1985-03-07', 'gender': 'M', 'phone': '9654321098',
        'city': 'Delhi', 'state': 'Delhi', 'pincode': '110001',
        'employment': 'business', 'education': 'graduate', 'income': 120000, 'co_income': 30000,
        'employer': 'Singh Enterprises Pvt Ltd', 'married': True, 'dependents': 3,
        'credit_history': False, 'existing_loans': 3, 'existing_emi': 45000, 'property_area': 'urban',
        'bank': {'bank': 'ICICI', 'acno': '004001234567', 'ifsc': 'ICIC0000400', 'type': 'current',
                 'balance': 250000, 'avg': 180000, 'credits': 150000, 'debits': 120000, 'bounces': 3},
    },
]


class Command(BaseCommand):
    help = 'Seed demo data for CreditAI Pro'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding demo data...')
        engine = CreditScoringEngine()

        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@creditai.com', 'admin123')
            self.stdout.write('  ✅ Superuser: admin / admin123')

        for data in SAMPLE_CUSTOMERS:
            if User.objects.filter(username=data['username']).exists():
                self.stdout.write(f'  ⚠️  {data["username"]} already exists, skipping.')
                continue

            user = User.objects.create_user(
                username=data['username'],
                email=data['email'],
                password='demo1234',
                first_name=data['first_name'],
                last_name=data['last_name'],
            )

            profile = CustomerProfile.objects.create(
                user=user,
                pan_number=data['pan'],
                pan_verified=True,
                full_name=f"{data['first_name']} {data['last_name']}",
                date_of_birth=datetime.datetime.strptime(data['dob'], '%Y-%m-%d').date(),
                gender=data['gender'],
                phone=data['phone'],
                email=data['email'],
                address=f"123, Sample Street, {data['city']}",
                city=data['city'],
                state=data['state'],
                pincode=data['pincode'],
                property_area=data['property_area'],
                employment_type=data['employment'],
                employer_name=data['employer'],
                monthly_income=data['income'],
                co_applicant_income=data['co_income'],
                education=data['education'],
                dependents=data['dependents'],
                married=data['married'],
                credit_history=data['credit_history'],
                existing_loans=data['existing_loans'],
                existing_emi=data['existing_emi'],
            )

            b = data['bank']
            bank = BankAccount.objects.create(
                customer=profile,
                bank_name=b['bank'],
                account_number=b['acno'],
                ifsc_code=b['ifsc'],
                account_type=b['type'],
                account_holder_name=f"{data['first_name']} {data['last_name']}",
                branch_name=f"{data['city']} Main Branch",
                account_balance=b['balance'],
                account_opened_date=datetime.date(2018, 1, 1),
                is_primary=True,
                pan_linked=True,
                avg_monthly_balance=b['avg'],
                monthly_credits=b['credits'],
                monthly_debits=b['debits'],
                bounce_count=b['bounces'],
            )

            # Apply for a sample loan
            loan_types = ['home', 'personal', 'auto']
            amounts = [500000, 200000, 800000]
            for i, (lt, amt) in enumerate(zip(loan_types[:1], amounts[:1])):
                app = LoanApplication(
                    customer=profile,
                    bank_account=bank,
                    loan_type=lt,
                    loan_amount_requested=amt,
                    tenure_years=5 + i * 3,
                    purpose=f'Sample {lt} loan application',
                    status='under_review',
                )
                app.save()

                result = engine.score_application(profile, bank, app)
                app.credit_score = result['credit_score']
                app.ai_approval_probability = result['approval_probability'] * 100
                app.risk_category = result['risk_category']
                app.emi_estimated = result['proposed_emi']
                app.interest_rate = result['interest_rate']
                app.dti_ratio = result['dti_ratio']
                app.status = result['status']
                if result['status'] in ('approved', 'conditional'):
                    app.loan_amount_approved = result['approved_amount']
                elif result['status'] == 'rejected':
                    app.rejection_reason = "; ".join(result['rejection_flags']) or "Eligibility criteria not met"
                app.reviewed_at = timezone.now()
                app.save()

                CreditScoreHistory.objects.create(
                    customer=profile,
                    score=result['credit_score'],
                    factors_positive=result['positive_factors'],
                    factors_negative=result['negative_factors'],
                )

                AIModelLog.objects.create(
                    loan_application=app,
                    model_version=result['model_version'],
                    input_features={k: str(v) for k, v in result['input_features'].items()},
                    feature_importance=result['feature_importance'],
                    prediction_confidence=result['approval_probability'],
                    processing_time_ms=result['processing_time_ms'],
                )

            self.stdout.write(f'  ✅ Created: {data["username"]} (password: demo1234)')

        self.stdout.write('')
        self.stdout.write('🎉 Demo data seeded successfully!')
        self.stdout.write('')
        self.stdout.write('Demo accounts:')
        self.stdout.write('  👤 rahul_sharma / demo1234 — Salaried, good profile')
        self.stdout.write('  👤 priya_patel   / demo1234 — Self-employed, moderate profile')
        self.stdout.write('  👤 amit_singh    / demo1234 — Business, high DTI, bad credit')
        self.stdout.write('  🔐 admin          / admin123  — Superuser / Staff officer')
