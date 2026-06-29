// Global Configuration & Utilities
const CONFIG = {
  get apiBaseUrl() {
    return localStorage.getItem('api_base_url') || 'https://rohitbhor-ai-based-credit-scoring-system.hf.space';
  },
  set apiBaseUrl(url) {
    let cleanUrl = url.trim();
    if (cleanUrl.endsWith('/')) {
      cleanUrl = cleanUrl.slice(0, -1);
    }
    localStorage.setItem('api_base_url', cleanUrl);
  }
};

// Auth Helpers
function getToken() {
  return localStorage.getItem('auth_token');
}

function setToken(token) {
  localStorage.setItem('auth_token', token);
}

function clearAuth() {
  localStorage.removeItem('auth_token');
  localStorage.removeItem('auth_user');
}

function getUser() {
  try {
    return JSON.parse(localStorage.getItem('auth_user'));
  } catch(e) {
    return null;
  }
}

function setUser(user) {
  localStorage.setItem('auth_user', JSON.stringify(user));
}

// Global API Fetch Wrapper
async function apiFetch(endpoint, options = {}) {
  const url = `${CONFIG.apiBaseUrl}${endpoint}`;
  
  // Setup headers
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {})
  };
  
  const token = getToken();
  if (token) {
    headers['Authorization'] = `Token ${token}`;
  }
  
  const fetchOptions = {
    ...options,
    headers
  };
  
  try {
    const response = await fetch(url, fetchOptions);
    
    // Handle auth expiry
    if (response.status === 401) {
      clearAuth();
      if (!window.location.pathname.endsWith('login.html') && !window.location.pathname.endsWith('register.html')) {
        window.location.href = 'login.html';
      }
      throw new Error('Session expired. Please login again.');
    }
    
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || data.detail || 'An error occurred');
    }
    return data;
  } catch (error) {
    console.error(`API Error (${endpoint}):`, error);
    throw error;
  }
}

// Inject Settings Modal dynamically to prevent duplication
function injectSettingsModal() {
  const modalHTML = `
    <div id="settings-modal" class="modal">
      <div class="modal-content">
        <button class="modal-close" onclick="toggleSettingsModal()">&times;</button>
        <h3 style="margin-bottom: 1.5rem; font-family: var(--font-title);">Developer Settings</h3>
        <div class="form-group">
          <label for="settings-api-url">Backend API Base URL</label>
          <input type="text" id="settings-api-url" class="form-control" placeholder="http://127.0.0.1:8000">
          <small style="color: var(--text-muted); display: block; margin-top: 0.5rem;">
            Configure this to your Hugging Face Space URL (e.g. <code>https://username-space.hf.space</code>).
          </small>
        </div>
        <button onclick="saveSettings()" class="btn btn-primary btn-full">Save Changes</button>
      </div>
    </div>
  `;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
}

function toggleSettingsModal() {
  const modal = document.getElementById('settings-modal');
  if (modal) {
    const urlInput = document.getElementById('settings-api-url');
    if (urlInput) {
      urlInput.value = CONFIG.apiBaseUrl;
    }
    modal.classList.toggle('open');
  }
}

function saveSettings() {
  const urlInput = document.getElementById('settings-api-url');
  if (urlInput) {
    CONFIG.apiBaseUrl = urlInput.value;
    showAlert('Settings updated successfully!', 'success');
    toggleSettingsModal();
    setTimeout(() => window.location.reload(), 1000);
  }
}

// Alert banner utilities
function showAlert(message, type = 'info') {
  // Remove existing alert
  const oldAlert = document.getElementById('alert-banner');
  if (oldAlert) oldAlert.remove();
  
  const alertContainer = document.createElement('div');
  alertContainer.id = 'alert-banner';
  alertContainer.className = `alert alert-${type}`;
  alertContainer.style.position = 'fixed';
  alertContainer.style.top = '1.5rem';
  alertContainer.style.right = '1.5rem';
  alertContainer.style.zIndex = '9999';
  alertContainer.style.boxShadow = 'var(--shadow-lg)';
  alertContainer.style.minWidth = '300px';
  
  let icon = '<svg width="20" height="20" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"></path></svg>';
  if (type === 'success') {
    icon = '<svg width="20" height="20" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path></svg>';
  } else if (type === 'error') {
    icon = '<svg width="20" height="20" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"></path></svg>';
  }
  
  alertContainer.innerHTML = `${icon} <div>${message}</div>`;
  document.body.appendChild(alertContainer);
  
  // Auto-remove after 4 seconds
  setTimeout(() => {
    alertContainer.style.opacity = '0';
    alertContainer.style.transition = 'opacity 0.5s';
    setTimeout(() => alertContainer.remove(), 500);
  }, 4000);
}

// Check auth page redirects
function initAuthGuard() {
  const token = getToken();
  const path = window.location.pathname;
  const isAuthPage = path.endsWith('login.html') || path.endsWith('register.html') || path.endsWith('index.html') || path === '/' || path === '';
  
  if (!token && !isAuthPage) {
    window.location.href = 'login.html';
  } else if (token && (path.endsWith('login.html') || path.endsWith('register.html'))) {
    window.location.href = 'dashboard.html';
  }
}

// Global page initialization
document.addEventListener('DOMContentLoaded', () => {
  injectSettingsModal();
  initAuthGuard();
  setupGlobalEvents();
  
  // Route to page-specific logic
  const path = window.location.pathname;
  if (path.endsWith('login.html')) {
    setupLogin();
  } else if (path.endsWith('register.html')) {
    setupRegister();
  } else if (path.endsWith('dashboard.html')) {
    loadDashboard();
  } else if (path.endsWith('profile.html')) {
    loadProfile();
  } else if (path.endsWith('bank.html')) {
    loadBankAccounts();
  } else if (path.endsWith('apply.html')) {
    loadLoanApplyForm();
  } else if (path.endsWith('history.html')) {
    loadLoanHistory();
  } else if (path.endsWith('report.html')) {
    loadCreditReport();
  } else if (path.endsWith('index.html') || path === '/' || path === '') {
    setupLandingPage();
  }
});

function setupGlobalEvents() {
  // Bind settings button click
  const settingsBtn = document.getElementById('nav-settings-btn');
  if (settingsBtn) {
    settingsBtn.addEventListener('click', (e) => {
      e.preventDefault();
      toggleSettingsModal();
    });
  }
  
  // Bind logout button click
  const logoutBtn = document.getElementById('nav-logout-btn');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', (e) => {
      e.preventDefault();
      clearAuth();
      showAlert('Logged out successfully', 'success');
      setTimeout(() => {
        window.location.href = 'index.html';
      }, 1000);
    });
  }
}

// PAGE MODULES

// 1. Landing Page
function setupLandingPage() {
  const token = getToken();
  const heroActions = document.querySelector('.hero-actions');
  const navAuthSection = document.getElementById('nav-auth-section');
  
  if (token) {
    if (heroActions) {
      heroActions.innerHTML = `
        <a href="dashboard.html" class="btn btn-primary">Go to Dashboard</a>
        <a href="apply.html" class="btn btn-secondary">Apply for Loan</a>
      `;
    }
    if (navAuthSection) {
      navAuthSection.innerHTML = `
        <a href="dashboard.html" class="nav-link">Dashboard</a>
        <button id="nav-logout-btn-landing" class="nav-btn" style="background: var(--bg-card); border: 1px solid var(--border-card);">Logout</button>
      `;
      document.getElementById('nav-logout-btn-landing').addEventListener('click', () => {
        clearAuth();
        window.location.reload();
      });
    }
  }
}

// 2. Login Page
function setupLogin() {
  const form = document.getElementById('login-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const submitBtn = form.querySelector('button[type="submit"]');
      const oldText = submitBtn.innerText;
      submitBtn.disabled = true;
      submitBtn.innerText = 'Signing in...';
      
      const username = document.getElementById('username').value;
      const password = document.getElementById('password').value;
      
      try {
        const response = await apiFetch('/api/login/', {
          method: 'POST',
          body: JSON.stringify({ username, password })
        });
        
        setToken(response.token);
        setUser(response.user);
        
        showAlert('Successfully signed in!', 'success');
        setTimeout(() => {
          if (response.has_profile) {
            window.location.href = 'dashboard.html';
          } else {
            window.location.href = 'profile.html';
          }
        }, 1000);
      } catch (err) {
        showAlert(err.message, 'error');
        submitBtn.disabled = false;
        submitBtn.innerText = oldText;
      }
    });
  }
}

// 3. Register Page
function setupRegister() {
  const form = document.getElementById('register-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const submitBtn = form.querySelector('button[type="submit"]');
      const oldText = submitBtn.innerText;
      submitBtn.disabled = true;
      submitBtn.innerText = 'Creating account...';
      
      const username = document.getElementById('username').value;
      const email = document.getElementById('email').value;
      const password = document.getElementById('password').value;
      
      try {
        const response = await apiFetch('/api/register/', {
          method: 'POST',
          body: JSON.stringify({ username, email, password })
        });
        
        setToken(response.token);
        setUser(response.user);
        
        showAlert('Account created successfully! Please configure your profile.', 'success');
        setTimeout(() => {
          window.location.href = 'profile.html';
        }, 1500);
      } catch (err) {
        showAlert(err.message, 'error');
        submitBtn.disabled = false;
        submitBtn.innerText = oldText;
      }
    });
  }
}

// 4. Customer Profile Page
async function loadProfile() {
  const form = document.getElementById('profile-form');
  if (!form) return;
  
  const loading = document.getElementById('profile-loading');
  
  try {
    const data = await apiFetch('/api/profile/');
    if (loading) loading.style.display = 'none';
    form.style.display = 'block';
    
    if (data.has_profile) {
      const p = data.profile;
      document.getElementById('pan_number').value = p.pan_number;
      document.getElementById('full_name').value = p.full_name;
      document.getElementById('date_of_birth').value = p.date_of_birth;
      document.getElementById('gender').value = p.gender;
      document.getElementById('phone').value = p.phone;
      document.getElementById('email').value = p.email;
      document.getElementById('address').value = p.address;
      document.getElementById('city').value = p.city;
      document.getElementById('state').value = p.state;
      document.getElementById('pincode').value = p.pincode;
      document.getElementById('property_area').value = p.property_area;
      document.getElementById('employment_type').value = p.employment_type;
      document.getElementById('employer_name').value = p.employer_name;
      document.getElementById('monthly_income').value = p.monthly_income;
      document.getElementById('co_applicant_income').value = p.co_applicant_income;
      document.getElementById('education').value = p.education;
      document.getElementById('dependents').value = p.dependents;
      document.getElementById('married').checked = p.married;
      document.getElementById('credit_history').checked = p.credit_history;
      document.getElementById('existing_loans').value = p.existing_loans;
      document.getElementById('existing_emi').value = p.existing_emi;
    }
  } catch (err) {
    if (loading) loading.style.display = 'none';
    form.style.display = 'block'; // Show empty form for new profile
    showAlert('Ready to setup new profile details.', 'info');
  }
  
  // Form submission handler
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const submitBtn = form.querySelector('button[type="submit"]');
    const oldText = submitBtn.innerText;
    submitBtn.disabled = true;
    submitBtn.innerText = 'Saving Profile...';
    
    const bodyData = {
      pan_number: document.getElementById('pan_number').value,
      full_name: document.getElementById('full_name').value,
      date_of_birth: document.getElementById('date_of_birth').value,
      gender: document.getElementById('gender').value,
      phone: document.getElementById('phone').value,
      email: document.getElementById('email').value,
      address: document.getElementById('address').value,
      city: document.getElementById('city').value,
      state: document.getElementById('state').value,
      pincode: document.getElementById('pincode').value,
      property_area: document.getElementById('property_area').value,
      employment_type: document.getElementById('employment_type').value,
      employer_name: document.getElementById('employer_name').value,
      monthly_income: parseFloat(document.getElementById('monthly_income').value || 0),
      co_applicant_income: parseFloat(document.getElementById('co_applicant_income').value || 0),
      education: document.getElementById('education').value,
      dependents: parseInt(document.getElementById('dependents').value || 0),
      married: document.getElementById('married').checked,
      credit_history: document.getElementById('credit_history').checked,
      existing_loans: parseInt(document.getElementById('existing_loans').value || 0),
      existing_emi: parseFloat(document.getElementById('existing_emi').value || 0)
    };
    
    try {
      await apiFetch('/api/profile/', {
        method: 'POST',
        body: JSON.stringify(bodyData)
      });
      
      showAlert('Profile saved successfully!', 'success');
      setTimeout(() => {
        window.location.href = 'dashboard.html';
      }, 1000);
    } catch (err) {
      showAlert(err.message, 'error');
      submitBtn.disabled = false;
      submitBtn.innerText = oldText;
    }
  });
}

// 5. Dashboard Page
async function loadDashboard() {
  try {
    const data = await apiFetch('/api/dashboard/');
    
    if (!data.has_profile) {
      showAlert('Please set up your profile to activate the dashboard.', 'info');
      setTimeout(() => window.location.href = 'profile.html', 1500);
      return;
    }
    
    // Hide loader
    document.getElementById('dashboard-loading').style.display = 'none';
    document.getElementById('dashboard-content').style.display = 'block';
    
    // Render Stats
    document.getElementById('stat-total-loans').innerText = data.stats.total_loans;
    document.getElementById('stat-approved-loans').innerText = data.stats.approved_loans;
    document.getElementById('stat-pending-loans').innerText = data.stats.pending_loans;
    document.getElementById('stat-credit-score').innerText = data.stats.latest_score || 'N/A';
    
    // Welcome Greeting
    document.getElementById('user-welcome-name').innerText = data.profile.full_name;
    
    // Render Bank Accounts List
    const bankList = document.getElementById('dashboard-banks-list');
    if (data.bank_accounts.length === 0) {
      bankList.innerHTML = `
        <div class="text-muted" style="text-align: center; padding: 2rem 0;">
          No bank accounts connected yet.<br>
          <a href="bank.html" class="btn btn-secondary" style="margin-top: 1rem; padding: 0.4rem 1rem; font-size: 0.85rem;">Connect Account</a>
        </div>
      `;
    } else {
      bankList.innerHTML = data.bank_accounts.map(acc => `
        <div style="display:flex; justify-content:space-between; align-items:center; padding: 0.75rem 0; border-bottom: 1px solid rgba(255,255,255,0.03);">
          <div>
            <div style="font-weight:600;">${acc.bank_name_display}</div>
            <div style="font-size:0.8rem; color:var(--text-secondary);">${acc.account_type_display} (${acc.account_number_masked})</div>
          </div>
          <div style="text-align:right;">
            <div style="font-weight:700; color:var(--color-primary);">₹${acc.account_balance.toLocaleString()}</div>
            <div style="font-size:0.75rem; color:var(--text-muted);">Avg: ₹${acc.avg_monthly_balance.toLocaleString()}</div>
          </div>
        </div>
      `).join('');
    }
    
    // Render Recent Applications Table
    const tableBody = document.getElementById('recent-loans-tbody');
    if (data.recent_applications.length === 0) {
      tableBody.innerHTML = `
        <tr>
          <td colspan="6" class="text-muted" style="text-align: center; padding: 2.5rem 0;">
            No loan applications found.<br>
            <a href="apply.html" class="btn btn-primary" style="margin-top: 1rem;">Apply for your First Loan</a>
          </td>
        </tr>
      `;
    } else {
      tableBody.innerHTML = data.recent_applications.map(app => `
        <tr>
          <td><span style="font-weight:600;">#${app.application_id.slice(0, 8)}</span></td>
          <td>${app.loan_type_display}</td>
          <td style="font-weight:700;">₹${app.loan_amount_requested.toLocaleString()}</td>
          <td><span class="badge badge-${app.status}">${app.status_display}</span></td>
          <td style="font-weight:600; color:var(--color-primary);">${app.credit_score || 'N/A'}</td>
          <td>${app.applied_at ? app.applied_at.split(' ')[0] : 'N/A'}</td>
        </tr>
      `).join('');
    }
  } catch (err) {
    showAlert(err.message, 'error');
  }
}

// 6. Connected Banks Page
async function loadBankAccounts() {
  const listContainer = document.getElementById('banks-list');
  const addForm = document.getElementById('bank-form');
  
  if (listContainer) {
    try {
      const accounts = await apiFetch('/api/bank/');
      document.getElementById('banks-loading').style.display = 'none';
      
      if (accounts.length === 0) {
        listContainer.innerHTML = `
          <div class="card" style="text-align:center; padding: 3rem 1.5rem; color:var(--text-secondary);">
            <svg width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" style="margin: 0 auto 1rem; opacity: 0.5;">
              <path stroke-linecap="round" stroke-linejoin="round" d="M12 21v-8.25M15.75 21v-8.25M8.25 21v-8.25M3 9l9-6 9 6m-1.5 12V10.332A48.36 48.36 0 0012 9.75c-2.551 0-5.056.2-7.5.582V21M3 21h18M12 6.75h.008v.008H12V6.75z" />
            </svg>
            <p>No connected bank accounts found.</p>
            <p style="font-size:0.85rem; margin-top:0.25rem;">Use the form to securely link a bank account via PAN identifier verification.</p>
          </div>
        `;
      } else {
        listContainer.innerHTML = accounts.map(acc => `
          <div class="card" style="margin-bottom:1rem; display:flex; justify-content:space-between; align-items:center;">
            <div>
              <div style="display:flex; align-items:center; gap:0.5rem;">
                <h3 style="font-family:var(--font-title); font-size:1.15rem;">${acc.bank_name_display}</h3>
                ${acc.is_primary ? '<span class="badge badge-approved" style="font-size:0.65rem;">Primary</span>' : ''}
              </div>
              <div style="font-size:0.875rem; color:var(--text-secondary); margin-top:0.25rem;">
                ${acc.account_type_display} &bull; Route (IFSC): ${acc.ifsc_code}
              </div>
              <div style="font-size:0.875rem; color:var(--text-muted); margin-top:0.1rem;">
                Acct: ${acc.account_number_masked} &bull; Holder: ${acc.account_holder_name}
              </div>
            </div>
            <div style="text-align:right; display:flex; flex-direction:column; align-items:flex-end; gap:0.5rem;">
              <div>
                <div style="font-weight:800; font-size:1.25rem; color:var(--color-primary);">₹${acc.account_balance.toLocaleString()}</div>
                <div style="font-size:0.75rem; color:var(--text-muted);">Avg Bal: ₹${acc.avg_monthly_balance.toLocaleString()}</div>
              </div>
              <button onclick="deleteBankAccount(${acc.id})" class="btn btn-danger" style="padding: 0.35rem 0.75rem; font-size:0.8rem;">Remove</button>
            </div>
          </div>
        `).join('');
      }
    } catch (err) {
      showAlert(err.message, 'error');
    }
  }
  
  if (addForm) {
    addForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const submitBtn = addForm.querySelector('button[type="submit"]');
      const oldText = submitBtn.innerText;
      submitBtn.disabled = true;
      submitBtn.innerText = 'Linking account...';
      
      const bodyData = {
        bank_name: document.getElementById('bank_name').value,
        account_number: document.getElementById('account_number').value,
        ifsc_code: document.getElementById('ifsc_code').value,
        account_type: document.getElementById('account_type').value,
        account_holder_name: document.getElementById('account_holder_name').value,
        branch_name: document.getElementById('branch_name').value,
        account_balance: parseFloat(document.getElementById('account_balance').value || 0),
        account_opened_date: document.getElementById('account_opened_date').value,
        is_primary: document.getElementById('is_primary').checked,
        avg_monthly_balance: parseFloat(document.getElementById('avg_monthly_balance').value || 0),
        bounce_count: parseInt(document.getElementById('bounce_count').value || 0)
      };
      
      try {
        await apiFetch('/api/bank/', {
          method: 'POST',
          body: JSON.stringify(bodyData)
        });
        showAlert('Bank account linked successfully!', 'success');
        setTimeout(() => window.location.reload(), 1000);
      } catch (err) {
        showAlert(err.message, 'error');
        submitBtn.disabled = false;
        submitBtn.innerText = oldText;
      }
    });
  }
}

async function deleteBankAccount(id) {
  if (confirm('Are you sure you want to remove this bank account?')) {
    try {
      await apiFetch(`/api/bank/delete/${id}/`, {
        method: 'DELETE'
      });
      showAlert('Bank account disconnected.', 'success');
      setTimeout(() => window.location.reload(), 1000);
    } catch (err) {
      showAlert(err.message, 'error');
    }
  }
}

// 7. Apply Loan Page
async function loadLoanApplyForm() {
  const form = document.getElementById('loan-apply-form');
  const bankSelect = document.getElementById('bank_account_id');
  if (!form || !bankSelect) return;
  
  try {
    const banks = await apiFetch('/api/bank/');
    if (banks.length === 0) {
      showAlert('You must connect a bank account before applying for a loan.', 'error');
      setTimeout(() => window.location.href = 'bank.html', 2000);
      return;
    }
    
    bankSelect.innerHTML = banks.map(b => `
      <option value="${b.id}" ${b.is_primary ? 'selected' : ''}>
        ${b.bank_name_display} - Acct: ${b.account_number_masked} (Bal: ₹${b.account_balance.toLocaleString()})
      </option>
    `).join('');
  } catch (err) {
    showAlert(err.message, 'error');
  }
  
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    // Hide form, show scoring loading animations
    form.style.display = 'none';
    const loader = document.getElementById('scoring-loader');
    const resultDiv = document.getElementById('scoring-result-card');
    loader.style.display = 'block';
    
    // Cycle mock processing phases to engage user
    const statusText = document.getElementById('loader-status');
    const phases = [
      'Extracting banking statements...',
      'Retrieving PAN records & credit reports...',
      'Calculating Debt-to-Income (DTI) ratio...',
      'Evaluating stability & running ML ensembles...'
    ];
    
    let phaseIndex = 0;
    const interval = setInterval(() => {
      if (phaseIndex < phases.length) {
        statusText.innerText = phases[phaseIndex++];
      }
    }, 900);
    
    const bodyData = {
      bank_account_id: parseInt(bankSelect.value),
      loan_type: document.getElementById('loan_type').value,
      loan_amount_requested: parseFloat(document.getElementById('loan_amount_requested').value),
      tenure_years: parseInt(document.getElementById('tenure_years').value)
    };
    
    try {
      const res = await apiFetch('/api/loan/apply/', {
        method: 'POST',
        body: JSON.stringify(bodyData)
      });
      
      clearInterval(interval);
      setTimeout(() => {
        loader.style.display = 'none';
        resultDiv.style.display = 'block';
        renderScoringResult(res.scoring_result, bodyData.loan_amount_requested);
      }, 3500); // 3.5s dramatic delay
    } catch (err) {
      clearInterval(interval);
      loader.style.display = 'none';
      form.style.display = 'block';
      showAlert(err.message, 'error');
    }
  });
}

function renderScoringResult(res, requestedAmount) {
  // Badge Status
  const statusBadge = document.getElementById('res-status-badge');
  statusBadge.className = `badge badge-${res.status}`;
  statusBadge.innerText = res.status.toUpperCase();
  
  // Dial Gauge Animation
  const dialFill = document.getElementById('dial-fill');
  const scoreNum = document.getElementById('score-number');
  
  const targetScore = res.credit_score;
  scoreNum.innerText = targetScore;
  
  // Calculate stroke dashoffset (300 is 440 offset, 900 is 0 offset)
  // formula: Dashoffset = 440 - ((Score - 300) / 600) * 440
  const percentage = (targetScore - 300) / 600;
  const offset = 440 - (percentage * 440);
  
  // Dynamic color matching
  let statusColor = 'var(--color-conditional)';
  if (res.status === 'approved') statusColor = 'var(--color-approved)';
  else if (res.status === 'rejected') statusColor = 'var(--color-rejected)';
  
  document.getElementById('score-grad-start').setAttribute('stop-color', statusColor);
  document.getElementById('score-grad-end').setAttribute('stop-color', statusColor);
  
  // Trigger SVG stroke anim
  setTimeout(() => {
    dialFill.style.strokeDashoffset = offset;
  }, 100);
  
  // Details
  document.getElementById('res-risk-category').innerText = res.risk_category;
  document.getElementById('res-approved-amount').innerText = `₹${res.approved_amount.toLocaleString()}`;
  document.getElementById('res-interest-rate').innerText = `${res.interest_rate}%`;
  document.getElementById('res-estimated-emi').innerText = `₹${res.proposed_emi.toLocaleString()}/mo`;
  document.getElementById('res-dti-ratio').innerText = `${res.dti_ratio}%`;
  
  // Positive Factors
  const posList = document.getElementById('res-positive-factors');
  if (res.positive_factors.length === 0) {
    posList.innerHTML = '<li class="text-muted">None noted</li>';
  } else {
    posList.innerHTML = res.positive_factors.map(f => `
      <li class="factor-item factor-positive">
        <svg width="18" height="18" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path></svg>
        <span>${f}</span>
      </li>
    `).join('');
  }
  
  // Negative Factors
  const negList = document.getElementById('res-negative-factors');
  if (res.negative_factors.length === 0) {
    negList.innerHTML = '<li class="text-muted">None noted</li>';
  } else {
    negList.innerHTML = res.negative_factors.map(f => `
      <li class="factor-item factor-negative">
        <svg width="18" height="18" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm-1-4a1 1 0 112 0 1 1 0 01-2 0zm1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"></path></svg>
        <span>${f}</span>
      </li>
    `).join('');
  }
}

// 8. Loan History Page
async function loadLoanHistory() {
  const tbody = document.getElementById('history-tbody');
  if (!tbody) return;
  
  try {
    const apps = await apiFetch('/api/loan/history/');
    document.getElementById('history-loading').style.display = 'none';
    
    if (apps.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" class="text-muted" style="text-align:center; padding:3rem 0;">
            No loan applications recorded.<br>
            <a href="apply.html" class="btn btn-primary" style="margin-top:1rem;">Apply for a Loan</a>
          </td>
        </tr>
      `;
    } else {
      tbody.innerHTML = apps.map(app => `
        <tr>
          <td><span style="font-weight:600;">#${app.application_id.slice(0, 8)}</span></td>
          <td>${app.loan_type_display}</td>
          <td style="font-weight:700;">₹${app.loan_amount_requested.toLocaleString()}</td>
          <td>₹${app.loan_amount_approved.toLocaleString()}</td>
          <td><span class="badge badge-${app.status}">${app.status_display}</span></td>
          <td style="font-weight:600; color:var(--color-primary);">${app.credit_score || 'N/A'}</td>
          <td>${app.applied_at ? app.applied_at.split(' ')[0] : 'N/A'}</td>
        </tr>
      `).join('');
    }
  } catch (err) {
    showAlert(err.message, 'error');
  }
}

// 9. Credit Report Page
async function loadCreditReport() {
  const loading = document.getElementById('report-loading');
  const content = document.getElementById('report-content');
  if (!content) return;
  
  try {
    const data = await apiFetch('/api/credit/report/');
    if (loading) loading.style.display = 'none';
    content.style.display = 'block';
    
    // Handle no history state
    if (!data.latest_score) {
      content.innerHTML = `
        <div class="card" style="text-align:center; padding: 4rem 2rem; color:var(--text-secondary);">
          <svg width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" style="margin: 0 auto 1.5rem; opacity: 0.5;">
            <path stroke-linecap="round" stroke-linejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
          </svg>
          <h3>No credit score history available yet</h3>
          <p style="margin-top: 0.5rem; font-size: 0.95rem;">You need to submit at least one loan application to generate an AI credit score analysis.</p>
          <a href="apply.html" class="btn btn-primary" style="margin-top:1.5rem; width:auto; display:inline-flex;">Apply for Loan</a>
        </div>
      `;
      return;
    }
    
    // Score dial
    const score = data.latest_score.score;
    document.getElementById('report-score').innerText = score;
    const percentage = (score - 300) / 600;
    const offset = 440 - (percentage * 440);
    
    let color = 'var(--color-conditional)';
    if (score >= 750) color = 'var(--color-approved)';
    else if (score < 550) color = 'var(--color-rejected)';
    
    document.getElementById('report-score-start').setAttribute('stop-color', color);
    document.getElementById('report-score-end').setAttribute('stop-color', color);
    
    setTimeout(() => {
      document.getElementById('report-dial-fill').style.strokeDashoffset = offset;
    }, 100);
    
    // Factors
    document.getElementById('report-pos-factors').innerHTML = data.latest_score.factors_positive.map(f => `
      <li class="factor-item factor-positive">
        <svg width="18" height="18" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path></svg>
        <span>${f}</span>
      </li>
    `).join('');
    
    document.getElementById('report-neg-factors').innerHTML = data.latest_score.factors_negative.map(f => `
      <li class="factor-item factor-negative">
        <svg width="18" height="18" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm-1-4a1 1 0 112 0 1 1 0 01-2 0zm1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"></path></svg>
        <span>${f}</span>
      </li>
    `).join('');
    
    // Initialize Charts
    renderScoreHistoryChart(data.history);
    
    if (data.ai_log) {
      document.getElementById('ai-radar-container').style.display = 'block';
      renderRadarChart(data.ai_log.input_features);
    }
  } catch (err) {
    if (loading) loading.style.display = 'none';
    showAlert(err.message, 'error');
  }
}

function renderScoreHistoryChart(history) {
  const ctx = document.getElementById('scoreHistoryChart').getContext('2d');
  
  // Sort history ascending by date
  const sorted = [...history].sort((a,b) => new Date(a.date) - new Date(b.date));
  
  const labels = sorted.map(h => h.date);
  const scores = sorted.map(h => h.score);
  
  new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Credit Score',
        data: scores,
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.3,
        fill: true,
        borderWidth: 3,
        pointBackgroundColor: '#8b5cf6',
        pointBorderColor: '#fff',
        pointHoverRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          min: 300,
          max: 900,
          grid: {
            color: 'rgba(255, 255, 255, 0.05)'
          },
          ticks: {
            color: '#9ca3af'
          }
        },
        x: {
          grid: {
            display: false
          },
          ticks: {
            color: '#9ca3af'
          }
        }
      },
      plugins: {
        legend: {
          display: false
        }
      }
    }
  });
}

function renderRadarChart(features) {
  const ctx = document.getElementById('featureRadarChart').getContext('2d');
  
  // Extract and label primary component attributes
  const labels = [
    'Payment History',
    'Debt Service Capacity (DTI)',
    'Employment Stability',
    'Education Score',
    'Asset Backing',
    'Demographics'
  ];
  
  const data = [
    features.credit_history * 100,
    (1 - features.dti_ratio) * 100, // Invert so higher is better
    features.employment_score * 100,
    features.education_score * 100,
    features.avg_monthly_balance * 100,
    features.age * 100
  ];
  
  new Chart(ctx, {
    type: 'radar',
    data: {
      labels,
      datasets: [{
        label: 'Feature Strength %',
        data,
        backgroundColor: 'rgba(139, 92, 246, 0.2)',
        borderColor: '#8b5cf6',
        borderWidth: 2,
        pointBackgroundColor: '#3b82f6',
        pointHoverRadius: 5
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          angleLines: {
            color: 'rgba(255, 255, 255, 0.08)'
          },
          grid: {
            color: 'rgba(255, 255, 255, 0.08)'
          },
          pointLabels: {
            color: '#9ca3af',
            font: {
              size: 11
            }
          },
          ticks: {
            display: false
          },
          min: 0,
          max: 100
        }
      },
      plugins: {
        legend: {
          display: false
        }
      }
    }
  });
}
