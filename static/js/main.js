/**
 * EduPrime SMS - Main JavaScript
 * Developer: ElgonNova Tech Solutions
 */

// ─── THEME TOGGLE ─────────────────────────────────────────────────────────────
function toggleTheme() {
  const html = document.getElementById('htmlRoot') || document.documentElement;
  const isDark = html.getAttribute('data-theme') === 'dark';
  const newTheme = isDark ? 'light' : 'dark';
  html.setAttribute('data-theme', newTheme);
  const icon = document.getElementById('themeIcon');
  if (icon) icon.className = isDark ? 'fas fa-moon' : 'fas fa-sun';
  localStorage.setItem('eduprime-theme', newTheme);
  // Save to server
  fetch('/accounts/toggle-theme/', {
    method: 'POST',
    headers: { 'X-CSRFToken': getCsrf(), 'Content-Type': 'application/json' }
  }).catch(() => {});
}

// ─── INIT ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Apply saved theme
  const saved = localStorage.getItem('eduprime-theme');
  if (saved) {
    const html = document.getElementById('htmlRoot') || document.documentElement;
    html.setAttribute('data-theme', saved);
    const icon = document.getElementById('themeIcon');
    if (icon) icon.className = saved === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
  }

  // Auto-dismiss alerts after 5 seconds
  setTimeout(() => {
    document.querySelectorAll('.alert-toast').forEach(el => {
      el.style.opacity = '0';
      el.style.transition = 'opacity 0.3s ease';
      setTimeout(() => el.remove(), 300);
    });
  }, 5000);

  // Close user dropdown on outside click
  document.addEventListener('click', (e) => {
    const dropdown = document.getElementById('userDropdown');
    if (dropdown && !e.target.closest('.user-menu')) {
      dropdown.classList.remove('open');
    }
  });

  // Global search keyboard shortcut (Ctrl+K)
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      document.getElementById('globalSearch')?.focus();
    }
  });

  // Confirm delete dialogs
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', (e) => {
      if (!confirm(el.getAttribute('data-confirm'))) e.preventDefault();
    });
  });

  // Animate stat values (count up)
  document.querySelectorAll('.stat-value[data-target]').forEach(el => {
    const target = parseInt(el.getAttribute('data-target'));
    if (!isNaN(target)) animateCount(el, target);
  });

  // Set Chart.js defaults
  if (typeof Chart !== 'undefined') {
    Chart.defaults.font.family = "'Plus Jakarta Sans', sans-serif";
    Chart.defaults.font.size = 12;
  }
});

// ─── UTILITIES ────────────────────────────────────────────────────────────────
function getCsrf() {
  return document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
         document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='))?.split('=')[1] || '';
}

function animateCount(el, target) {
  let current = 0;
  const step = Math.ceil(target / 60);
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current.toLocaleString();
    if (current >= target) clearInterval(timer);
  }, 16);
}

// ─── CHART HELPERS ────────────────────────────────────────────────────────────
function isDark() {
  return document.documentElement.getAttribute('data-theme') === 'dark';
}

function chartColors() {
  return {
    grid: isDark() ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)',
    text: isDark() ? '#94a3b8' : '#64748b',
  };
}

// ─── AJAX HELPERS ─────────────────────────────────────────────────────────────
async function apiGet(url) {
  const res = await fetch(url, {
    headers: { 'X-Requested-With': 'XMLHttpRequest' }
  });
  return res.json();
}

async function apiPost(url, data) {
  const res = await fetch(url, {
    method: 'POST',
    headers: {
      'X-CSRFToken': getCsrf(),
      'Content-Type': 'application/json',
      'X-Requested-With': 'XMLHttpRequest',
    },
    body: JSON.stringify(data),
  });
  return res.json();
}

// ─── FORM HELPERS ─────────────────────────────────────────────────────────────
function showLoading(btn) {
  btn.disabled = true;
  btn._original = btn.innerHTML;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Please wait...';
}

function hideLoading(btn) {
  btn.disabled = false;
  btn.innerHTML = btn._original || btn.innerHTML;
}

// Attach to forms with class .ajax-form
document.querySelectorAll('form.ajax-form').forEach(form => {
  form.addEventListener('submit', () => {
    const btn = form.querySelector('button[type=submit]');
    if (btn) showLoading(btn);
  });
});
