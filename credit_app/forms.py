from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import CustomerProfile, BankAccount, LoanApplication
import datetime


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class CustomerProfileForm(forms.ModelForm):
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        initial=datetime.date(1990, 1, 1)
    )

    class Meta:
        model = CustomerProfile
        exclude = ['user', 'customer_id', 'pan_verified', 'created_at', 'updated_at']
        widgets = {
            'pan_number': forms.TextInput(attrs={
                'class': 'form-control pan-input',
                'placeholder': 'ABCDE1234F',
                'maxlength': '10',
                'style': 'text-transform:uppercase; letter-spacing: 2px; font-weight: bold;'
            }),
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'As per PAN Card'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-digit mobile number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control', 'maxlength': '6'}),
            'property_area': forms.Select(attrs={'class': 'form-select'}),
            'employment_type': forms.Select(attrs={'class': 'form-select'}),
            'employer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'monthly_income': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'}),
            'co_applicant_income': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '1000'}),
            'education': forms.Select(attrs={'class': 'form-select'}),
            'dependents': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '10'}),
            'married': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'credit_history': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'existing_loans': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'existing_emi': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
        }

    def clean_pan_number(self):
        pan = self.cleaned_data['pan_number'].upper()
        import re
        if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', pan):
            raise forms.ValidationError("Invalid PAN format. Use: ABCDE1234F")
        return pan


class BankAccountForm(forms.ModelForm):
    account_opened_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
    )

    class Meta:
        model = BankAccount
        exclude = ['customer', 'created_at']
        widgets = {
            'bank_name': forms.Select(attrs={'class': 'form-select'}),
            'account_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter full account number'}),
            'ifsc_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. SBIN0001234', 'style': 'text-transform:uppercase'}),
            'account_type': forms.Select(attrs={'class': 'form-select'}),
            'account_holder_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'As per bank records'}),
            'branch_name': forms.TextInput(attrs={'class': 'form-control'}),
            'account_balance': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'avg_monthly_balance': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'monthly_credits': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'monthly_debits': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '100'}),
            'bounce_count': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'max': '100'}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'pan_linked': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class LoanApplicationForm(forms.ModelForm):
    class Meta:
        model = LoanApplication
        fields = ['loan_type', 'loan_amount_requested', 'tenure_years', 'bank_account', 'purpose']
        widgets = {
            'loan_type': forms.Select(attrs={'class': 'form-select'}),
            'loan_amount_requested': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '10000', 'step': '10000',
                'placeholder': 'Amount in INR'
            }),
            'tenure_years': forms.Select(attrs={'class': 'form-select'}),
            'bank_account': forms.Select(attrs={'class': 'form-select'}),
            'purpose': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief purpose of the loan...'}),
        }

    def __init__(self, customer, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['bank_account'].queryset = BankAccount.objects.filter(
            customer=customer, is_active=True
        )
        self.fields['bank_account'].empty_label = "Select Bank Account"
