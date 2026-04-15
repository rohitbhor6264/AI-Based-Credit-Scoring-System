# 🏦 CreditAI Pro — AI-Based Credit Scoring System
## Industry-Grade Django Application

---

## 📋 Project Overview

CreditAI Pro is an industry-level AI-powered credit scoring and loan management system built with Django. It uses a multi-component ML ensemble model to evaluate loan applications based on customer PAN card details, bank account data, income profile, and credit history.

---

## 🏗️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+ / Django 4.2 |
| AI Engine | Custom ML (Ensemble: RF + GB simulation) |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend | HTML5, CSS3 (custom), Vanilla JS |
| Auth | Django Auth + Session |
| Static | WhiteNoise |

---

## 📁 Project Structure

```
credit_scoring_project/
│
├── credit_scoring/              # Django project package
│   ├── settings.py              # Project settings
│   ├── urls.py                  # Root URL config
│   └── wsgi.py
│
├── credit_app/                  # Main application
│   ├── models.py                # 5 database models
│   ├── views.py                 # 15+ view functions
│   ├── forms.py                 # 4 form classes
│   ├── ai_engine.py             # AI credit scoring engine
│   ├── urls.py                  # App URL patterns
│   ├── admin.py                 # Django admin config
│   └── management/
│       └── commands/
│           └── seed_demo.py     # Demo data seeder
│
├── templates/                   # HTML templates
│   ├── base.html                # Master layout + navbar
│   ├── home.html                # Landing page
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── profile/
│   │   └── setup.html           # PAN + KYC form
│   ├── dashboard/
│   │   └── index.html           # Main dashboard
│   ├── bank/
│   │   ├── add_account.html     # Add bank account
│   │   └── list.html            # Bank accounts list
│   ├── loan/
│   │   ├── apply.html           # Loan application form
│   │   ├── result.html          # AI decision + breakdown
│   │   └── history.html         # All applications
│   ├── credit/
│   │   └── report.html          # Credit score report
│   └── admin_panel/
│       └── dashboard.html       # Officer dashboard
│
└── requirements.txt
```

---

## 🗄️ Database Models

### 1. CustomerProfile
- **PAN Card**: Number (validated format ABCDE1234F), verification status
- **Personal**: Name, DOB, gender, phone, email, address
- **Employment**: Type (Salaried/Business/Self-employed etc.), employer, education
- **Financial**: Monthly income, co-applicant income, dependents
- **Credit**: History flag, existing loans count, existing EMI

### 2. BankAccount
- Supports 12 Indian banks (SBI, HDFC, ICICI, Axis, PNB, BOB, etc.)
- Account types: Savings, Current, Salary, FD, RD
- Financial data: Balance, avg monthly balance, monthly credits/debits
- AI input: Cheque/ECS bounce count (impacts credit score)
- PAN linkage flag

### 3. LoanApplication
- 7 loan types: Home, Personal, Auto, Education, Business, Gold, LAP
- AI results: Credit score, approval probability, risk category, EMI, interest rate, DTI
- Status: Pending → Under Review → Approved/Rejected/Conditional
- Rejection reasons and conditions stored

### 4. CreditScoreHistory
- Historical score tracking (CIBIL-aligned 300–900)
- Positive/negative factors as JSON arrays
- Model version tracking

### 5. AIModelLog
- Full audit trail: input features, feature importance
- Prediction confidence, processing time
- Linked to loan application

---

## 🧠 AI Scoring Engine

The `CreditScoringEngine` class implements a weighted 5-component scoring model:

```
Final Score = 
  Payment History (35%) +
  Income & DTI      (30%) +
  Employment        (15%) +
  Asset Quality     (10%) +
  Demographics      (10%)
```

### Key Features:
- **16 input parameters** extracted from customer + bank data
- **CIBIL-aligned output**: 300–900 range
- **DTI Calculation**: Proposed EMI + existing EMI vs total income
- **Hard rejection rules**: DTI >65%, no employment, etc.
- **Risk Categorization**: LOW / MEDIUM / HIGH / VERY_HIGH
- **Explainability**: Positive & negative factor lists
- **Feature Importance**: Model weight breakdown

### Interest Rates by Loan Type:
| Type | Rate |
|------|------|
| Home Loan | 8.5% |
| Gold Loan | 8.0% |
| Auto Loan | 9.5% |
| LAP | 9.0% |
| Education | 10.0% |
| Business | 11.0% |
| Personal | 12.5% |

---

## 🚀 Quick Start

### 1. Setup Environment
```bash
cd credit_scoring_project
python -m venv venv
source venv/bin/activate          # Linux/Mac
venv\Scripts\activate             # Windows
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python manage.py makemigrations credit_app
python manage.py migrate
```

### 3. Create Superuser (Officer Account)
```bash
python manage.py createsuperuser
```

### 4. Seed Demo Data (Optional)
```bash
python manage.py seed_demo
```
This creates 3 demo customers with different credit profiles and a staff admin.

### 5. Run Server
```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 👥 Demo Accounts (after seed_demo)

| Username | Password | Profile |
|----------|----------|---------|
| rahul_sharma | demo1234 | Salaried, ₹85k/mo, excellent credit |
| priya_patel | demo1234 | Self-employed, ₹55k/mo, good credit |
| amit_singh | demo1234 | Business, high DTI, poor credit history |
| admin | admin123 | Superuser / Loan Officer |

---

## 🌐 URL Routes

| URL | View | Description |
|-----|------|-------------|
| `/` | home | Landing page |
| `/register/` | register | New user registration |
| `/login/` | login | User login |
| `/dashboard/` | dashboard | Main dashboard |
| `/profile/setup/` | profile_setup | KYC / PAN profile form |
| `/bank/add/` | add_bank_account | Add bank account |
| `/bank/accounts/` | bank_accounts_list | List all accounts |
| `/loan/apply/` | apply_loan | Loan application form |
| `/loan/result/<id>/` | loan_result | AI decision & breakdown |
| `/loan/history/` | loan_history | All applications |
| `/credit/report/` | credit_report | Credit score report |
| `/officer/dashboard/` | admin_dashboard | Officer analytics panel |
| `/api/pan/verify/` | api_pan_verify | AJAX PAN validation |
| `/admin/` | Django admin | Full admin interface |

---

## 🔒 Security Notes (Production)

1. Change `SECRET_KEY` in settings.py
2. Set `DEBUG = False`
3. Use PostgreSQL instead of SQLite
4. Configure HTTPS (use `SECURE_SSL_REDIRECT = True`)
5. Set `ALLOWED_HOSTS` to your domain
6. Use environment variables for secrets (python-decouple)
7. Enable Django's CSRF and session security settings

---

## 📈 Future Enhancements

- [ ] Real CIBIL API integration
- [ ] PDF loan agreement generation
- [ ] Email/SMS notifications on application status
- [ ] Document upload (salary slips, bank statements)
- [ ] ML model training with real dataset (scikit-learn)
- [ ] REST API (Django REST Framework)
- [ ] Celery + Redis for async processing
- [ ] Multi-language support (Hindi, Gujarati, Tamil)
- [ ] Mobile app (React Native)

---

## 🤝 Compliance Note

This system is designed to align with:
- RBI KYC Guidelines (PAN-based identity verification)
- Credit Information Companies Regulation Act
- CIBIL score range standards (300–900)
- Data Protection best practices

---

*Built for educational and demonstration purposes. For production deployment, integrate with actual CIBIL API and real bank data feeds.*
