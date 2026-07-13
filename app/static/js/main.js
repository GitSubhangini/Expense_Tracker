/**
 * ExpenseFlow — Main JavaScript
 * Theme, toast notifications, sidebar toggle, and UI utilities.
 */

// ── Theme ─────────────────────────────────────────────────────────
const Theme = (() => {
  const KEY = 'ef-theme';
  const root = document.documentElement;

  function get() {
    return localStorage.getItem(KEY) || document.body.dataset.serverTheme || 'dark';
  }

  function apply(theme) {
    root.setAttribute('data-theme', theme);
    localStorage.setItem(KEY, theme);
    const btn = document.getElementById('themeToggle');
    if (btn) btn.textContent = theme === 'dark' ? '☀️' : '🌙';
  }

  function toggle() {
    const current = get();
    const next = current === 'dark' ? 'light' : 'dark';
    apply(next);
    // Persist to server
    fetch('/profile/theme', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
      body: JSON.stringify({ theme: next }),
    }).catch(() => {});
  }

  function init() {
    apply(get());
  }

  return { init, toggle, get };
})();

// ── CSRF Helper ───────────────────────────────────────────────────
function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute('content') : '';
}

// ── Toast Notifications ───────────────────────────────────────────
const Toast = (() => {
  const ICONS = {
    success: '✅',
    danger:  '❌',
    warning: '⚠️',
    info:    'ℹ️',
  };
  const COLORS = {
    success: '#10b981',
    danger:  '#ef4444',
    warning: '#f59e0b',
    info:    '#3b82f6',
  };

  function show(message, type = 'info', title = null, duration = 4000) {
    let container = document.querySelector('.toast-container');
    if (!container) {
      container = document.createElement('div');
      container.className = 'toast-container';
      document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.style.setProperty('--toast-color', COLORS[type] || COLORS.info);
    toast.innerHTML = `
      <span class="toast-icon">${ICONS[type] || ICONS.info}</span>
      <div class="toast-body">
        ${title ? `<div class="toast-title">${title}</div>` : ''}
        <div class="toast-message">${message}</div>
      </div>
      <button class="toast-close" onclick="this.parentElement.remove()">×</button>
    `;
    container.appendChild(toast);

    if (duration > 0) {
      setTimeout(() => {
        toast.style.animation = 'fadeOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
      }, duration);
    }
  }

  return { show };
})();

// ── Sidebar Toggle (mobile) ───────────────────────────────────────
function initSidebar() {
  const sidebar = document.querySelector('.sidebar');
  const toggle  = document.getElementById('mobileToggle');
  if (!sidebar || !toggle) return;

  toggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });

  document.addEventListener('click', (e) => {
    if (!sidebar.contains(e.target) && !toggle.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
}

// ── Auto-dismiss Flask flash messages ─────────────────────────────
function initFlashMessages() {
  document.querySelectorAll('[data-flash-message]').forEach(el => {
    const type = el.dataset.flashType || 'info';
    Toast.show(el.dataset.flashMessage, type);
  });
}

// ── Delete confirmation ───────────────────────────────────────────
function confirmDelete(formId, itemName = 'this item') {
  if (confirm(`Are you sure you want to delete ${itemName}? This cannot be undone.`)) {
    document.getElementById(formId).submit();
  }
}

// ── Number counter animation ──────────────────────────────────────
function animateCounters() {
  document.querySelectorAll('[data-count]').forEach(el => {
    const end    = parseFloat(el.dataset.count);
    const prefix = el.dataset.prefix || '';
    const suffix = el.dataset.suffix || '';
    const decimals = el.dataset.decimals ? parseInt(el.dataset.decimals) : 0;
    const duration = 1200;
    const start    = 0;
    const startTime = performance.now();

    function step(ts) {
      const elapsed  = ts - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased    = 1 - Math.pow(1 - progress, 3); // ease-out-cubic
      const value    = start + (end - start) * eased;
      el.textContent = prefix + value.toFixed(decimals).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + suffix;
      if (progress < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  });
}

// ── Initialize ────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  Theme.init();
  initSidebar();
  initFlashMessages();

  const themeBtn = document.getElementById('themeToggle');
  if (themeBtn) themeBtn.addEventListener('click', () => Theme.toggle());

  // Animate counters when visible
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounters();
        observer.disconnect();
      }
    });
  });
  const firstStat = document.querySelector('[data-count]');
  if (firstStat) observer.observe(firstStat);

  // Password toggle
  document.querySelectorAll('.password-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const input = btn.previousElementSibling || btn.parentElement.querySelector('input');
      if (input) {
        input.type = input.type === 'password' ? 'text' : 'password';
        btn.textContent = input.type === 'password' ? '👁️' : '🙈';
      }
    });
  });

  // Filter form auto-submit on select change
  document.querySelectorAll('[data-auto-submit]').forEach(el => {
    el.addEventListener('change', () => el.closest('form').submit());
  });
});
