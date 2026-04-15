from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
import uuid


class CustomerProfile(models.Model):
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]
    EMPLOYMENT_CHOICES = [
        ('salaried', 'Salaried'),
        ('self_employed', 'Self Employed'),
        ('business', 'Business Owner'),
        ('freelance', 'Freelancer'),
        ('retired', 'Retired'),
        ('unemployed', 'Unemployed'),
    ]
    EDUCATION_CHOICES = [
        ('graduate', 'Graduate'),
        ('post_graduate', 'Post Graduate'),
        ('undergraduate', 'Undergraduate'),
        ('diploma', 'Diploma'),
        ('high_school', 'High School'),
    ]
    PROPERTY_CHOICES = [
        ('urban', 'Urban'),
        ('semi_urban', 'Semi-Urban'),
        ('rural', 'Rural'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    customer_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    # PAN Card Details
    pan_number = models.CharField(
        max_length=10,
        unique=True,
        validators=[RegexValidator(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', 'Enter a valid PAN number (e.g. ABCDE1234F)')],
        help_text='10-character alphanumeric PAN number'
    )
    pan_verified = models.BooleanField(default=False)

    # Personal Info
    full_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=10, validators=[RegexValidator(r'^\d{10}$', 'Enter valid 10-digit phone')])
    email = models.EmailField()
    address = models.TextField()
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    pincode = models.CharField(max_length=6)
    property_area = models.CharField(max_length=20, choices=PROPERTY_CHOICES, default='urban')

    # Financial Info
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_CHOICES)
    employer_name = models.CharField(max_length=100, blank=True)
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2)
    co_applicant_income = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    education = models.CharField(max_length=20, choices=EDUCATION_CHOICES)
    dependents = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    married = models.BooleanField(default=False)

    # Credit History
    credit_history = models.BooleanField(default=True, help_text='Has clear credit history (no defaults)')
    existing_loans = models.IntegerField(default=0)
    existing_emi = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Customer Profile'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.pan_number}"

    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )


class BankAccount(models.Model):
    BANK_CHOICES = [
        ('SBI', 'State Bank of India'),
        ('HDFC', 'HDFC Bank'),
        ('ICICI', 'ICICI Bank'),
        ('AXIS', 'Axis Bank'),
        ('PNB', 'Punjab National Bank'),
        ('BOB', 'Bank of Baroda'),
        ('CANARA', 'Canara Bank'),
        ('KOTAK', 'Kotak Mahindra Bank'),
        ('YES', 'Yes Bank'),
        ('INDUSIND', 'IndusInd Bank'),
        ('UNION', 'Union Bank of India'),
        ('IDBI', 'IDBI Bank'),
    ]
    ACCOUNT_TYPE_CHOICES = [
        ('savings', 'Savings Account'),
        ('current', 'Current Account'),
        ('salary', 'Salary Account'),
        ('fd', 'Fixed Deposit'),
        ('rd', 'Recurring Deposit'),
    ]

    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='bank_accounts')
    bank_name = models.CharField(max_length=20, choices=BANK_CHOICES)
    account_number = models.CharField(max_length=20, unique=True)
    ifsc_code = models.CharField(max_length=11, validators=[RegexValidator(r'^[A-Z]{4}0[A-Z0-9]{6}$', 'Invalid IFSC')])
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPE_CHOICES)
    account_holder_name = models.CharField(max_length=100)
    branch_name = models.CharField(max_length=100)
    account_balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    account_opened_date = models.DateField()
    is_primary = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    # Linked to PAN
    pan_linked = models.BooleanField(default=False)

    # 6-month avg balance
    avg_monthly_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    monthly_credits = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    monthly_debits = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    bounce_count = models.IntegerField(default=0, help_text='Cheque/ECS bounces in 12 months')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Bank Account'

    def __str__(self):
        return f"{self.bank_name} - {self.account_number[-4:].rjust(len(self.account_number), '*')}"


class LoanApplication(models.Model):
    LOAN_TYPE_CHOICES = [
        ('home', 'Home Loan'),
        ('personal', 'Personal Loan'),
        ('auto', 'Auto Loan'),
        ('education', 'Education Loan'),
        ('business', 'Business Loan'),
        ('gold', 'Gold Loan'),
        ('lap', 'Loan Against Property'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('conditional', 'Conditionally Approved'),
    ]
    TENURE_CHOICES = [(i, f'{i} Years') for i in range(1, 31)]

    application_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='loan_applications')
    bank_account = models.ForeignKey(BankAccount, on_delete=models.SET_NULL, null=True, related_name='loan_applications')

    loan_type = models.CharField(max_length=20, choices=LOAN_TYPE_CHOICES)
    loan_amount_requested = models.DecimalField(max_digits=12, decimal_places=2)
    loan_amount_approved = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    tenure_years = models.IntegerField(choices=TENURE_CHOICES)
    purpose = models.TextField(blank=True)

    # AI Scoring Results
    credit_score = models.IntegerField(null=True, blank=True)
    ai_approval_probability = models.FloatField(null=True, blank=True)
    risk_category = models.CharField(max_length=20, blank=True)
    emi_estimated = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    interest_rate = models.FloatField(null=True, blank=True)
    dti_ratio = models.FloatField(null=True, blank=True)  # Debt to Income ratio

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    rejection_reason = models.TextField(blank=True)
    conditions = models.TextField(blank=True, help_text='Conditions for conditional approval')
    officer_notes = models.TextField(blank=True)

    applied_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_loans')

    class Meta:
        verbose_name = 'Loan Application'
        ordering = ['-applied_at']

    def __str__(self):
        return f"Loan #{str(self.application_id)[:8]} - {self.customer.full_name}"


class CreditScoreHistory(models.Model):
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='score_history')
    score = models.IntegerField()
    score_date = models.DateTimeField(auto_now_add=True)
    factors_positive = models.JSONField(default=list)
    factors_negative = models.JSONField(default=list)
    model_version = models.CharField(max_length=20, default='v2.1')

    class Meta:
        ordering = ['-score_date']

    def __str__(self):
        return f"{self.customer.full_name} - Score: {self.score}"


class AIModelLog(models.Model):
    loan_application = models.OneToOneField(LoanApplication, on_delete=models.CASCADE, related_name='ai_log')
    model_version = models.CharField(max_length=20, default='v2.1')
    input_features = models.JSONField(default=dict)
    feature_importance = models.JSONField(default=dict)
    prediction_confidence = models.FloatField()
    processing_time_ms = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"AI Log for {self.loan_application}"
