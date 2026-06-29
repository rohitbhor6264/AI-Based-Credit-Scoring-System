// Global Configuration & Utilities
const CONFIG = {
  get apiBaseUrl() {
    return localStorage.getItem('api_base_url') || 'https://rohitbhor-ai-based-credit-scoring-system.hf.space';
  },
  set apiBaseUrl(url) {
    let cleanUrl = url.trim();
    if (cleanUrl.endsWith('/')) cleanUrl = cleanUrl.slice(0, -1);
    localStorage.setItem('api_base_url', cleanUrl);
  }
};

// Auth Helpers
function getToken() { return localStorage.getItem('auth_token'); }
function setToken(token) { localStorage.setItem('auth_token', token); }
function clearAuth() { localStorage.removeItem('auth_token'); localStorage.removeItem('auth_user'); }
function getUser() { try { return JSON.parse(localStorage.getItem('auth_user')); } catch(e) { return null; } }
function setUser(user) { localStorage.setItem('auth_user', JSON.stringify(user)); }

function requireAuth() {
  if (!getToken()) { window.location.href = 'login.html'; }
}

// API Fetch Wrapper
async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { 'Authorization': `Token ${token}` } : {}),
    ...(options.headers || {})
  };
  const res = await fetch(CONFIG.apiBaseUrl + path, { ...options, headers });
  if (res.status === 401) { clearAuth(); window.location.href = 'login.html'; }
  return res;
}

// Render Navbar (matches original Django base.html navbar)
function renderNavbar(activePage) {
  const user = getUser();
  const navEl = document.getElementById('navbar');
  if (!navEl || !user) return;
  const links = [
    { href: 'dashboard.html', id: 'dashboard', icon: '📊', label: 'Dashboard' },
    { href: 'bank.html',      id: 'bank',      icon: '🏛️', label: 'Bank Accounts' },
    { href: 'apply.html',     id: 'apply',     icon: '📋', label: 'Apply Loan' },
    { href: 'history.html',   id: 'history',   icon: '📁', label: 'Loan History' },
    { href: 'report.html',    id: 'report',    icon: '📈', label: 'Credit Report' },
  ];
  const initials = ((user.first_name?.[0] || '') + (user.last_name?.[0] || '')).toUpperCase() || user.username?.[0]?.toUpperCase() || '?';
  navEl.innerHTML = `
    <a href="dashboard.html" class="nav-brand">
      <div class="logo-icon">🏦</div>
      AI Based Credit <span>AI</span> Pro
    </a>
    <div class="nav-links">
      ${links.map(l => `<a href="${l.href}" class="nav-link${activePage === l.id ? ' active' : ''}">${l.icon} ${l.label}</a>`).join('')}
    </div>
    <div class="nav-user">
      <div class="nav-avatar">${initials}</div>
      <a href="profile.html" class="btn btn-outline" style="padding:6px 12px;font-size:0.8rem;">Profile</a>
      <button onclick="logout()" class="btn btn-outline" style="padding:6px 12px;font-size:0.8rem;">Logout</button>
    </div>`;
}

function logout() {
  clearAuth();
  window.location.href = 'index.html';
}

// Auto-dismiss alerts after 4s
document.addEventListener('DOMContentLoaded', () => {
  setTimeout(() => {
    document.querySelectorAll('.alert').forEach(el => {
      el.style.transition = 'opacity 0.3s';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 300);
    });
  }, 4000);
});
