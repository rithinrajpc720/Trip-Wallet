/* Trip Wallet — main.js */

// =========================================
// Theme toggle (dark/light)
// =========================================
(function () {
  const stored = localStorage.getItem('tw-theme');
  if (stored === 'dark') {
    document.documentElement.setAttribute('data-theme', 'dark');
  }
})();

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  if (current === 'dark') {
    document.documentElement.removeAttribute('data-theme');
    localStorage.setItem('tw-theme', 'light');
  } else {
    document.documentElement.setAttribute('data-theme', 'dark');
    localStorage.setItem('tw-theme', 'dark');
  }
}
window.toggleTheme = toggleTheme;

// =========================================
// AOS init
// =========================================
document.addEventListener('DOMContentLoaded', function () {
  if (typeof AOS !== 'undefined') {
    AOS.init({ duration: 800, once: true, offset: 50 });
  }
});

// =========================================
// Toast helper
// =========================================
function showToast(message, type = 'success') {
  let container = document.querySelector('.tw-toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'tw-toast-container';
    document.body.appendChild(container);
  }
  const toast = document.createElement('div');
  toast.className = `tw-toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(-20px)';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}
window.showToast = showToast;

// =========================================
// Animate budget bars on load
// =========================================
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.budget-bar .fill').forEach((el) => {
    const target = el.getAttribute('data-fill') || el.style.width || '0%';
    el.style.width = '0%';
    setTimeout(() => {
      el.style.width = target;
      const pct = parseFloat(target);
      if (pct >= 80) el.classList.add('danger');
      else if (pct >= 50) el.classList.add('high');
      else if (pct >= 30) el.classList.add('medium');
    }, 100);
  });
});

// =========================================
// GSAP count-up
// =========================================
function countUp(el, target, duration = 1.5, suffix = '', prefix = '') {
  if (typeof gsap === 'undefined') {
    el.textContent = `${prefix}${target}${suffix}`;
    return;
  }
  const obj = { val: 0 };
  gsap.to(obj, {
    val: target,
    duration: duration,
    ease: 'power2.out',
    onUpdate: () => {
      el.textContent = prefix + Math.floor(obj.val).toLocaleString() + suffix;
    },
  });
}

document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-countup]').forEach((el) => {
    const target = parseFloat(el.getAttribute('data-countup')) || 0;
    const suffix = el.getAttribute('data-suffix') || '';
    const prefix = el.getAttribute('data-prefix') || '';
    countUp(el, target, 1.5, suffix, prefix);
  });
});

// =========================================
// DataTables init
// =========================================
document.addEventListener('DOMContentLoaded', function () {
  if (typeof jQuery !== 'undefined' && typeof jQuery.fn.DataTable !== 'undefined') {
    jQuery('.tw-datatable').DataTable({
      pageLength: 10,
      lengthMenu: [5, 10, 25, 50, 100],
      order: [[0, 'desc']],
      language: { search: '🔍 Search:', emptyTable: '✈️ No data yet — go log your first expense!' },
    });
  }
});

// =========================================
// Auto-resize textarea
// =========================================
document.addEventListener('input', function (e) {
  if (e.target.tagName === 'TEXTAREA' && e.target.classList.contains('auto-resize')) {
    e.target.style.height = 'auto';
    e.target.style.height = e.target.scrollHeight + 'px';
  }
});

// =========================================
// Password strength meter
// =========================================
function updatePasswordStrength(input, meter) {
  const val = input.value;
  let score = 0;
  if (val.length >= 6) score += 1;
  if (val.length >= 10) score += 1;
  if (/[A-Z]/.test(val)) score += 1;
  if (/[0-9]/.test(val)) score += 1;
  if (/[^A-Za-z0-9]/.test(val)) score += 1;
  const labels = ['Very weak', 'Weak', 'Fair', 'Good', 'Strong', 'Excellent'];
  const colors = ['#EF233C', '#EF233C', '#FFAA00', '#FFD166', '#06D6A0', '#06D6A0'];
  meter.style.width = (score * 20) + '%';
  meter.style.background = colors[score];
  const label = meter.parentElement.querySelector('.strength-label');
  if (label) label.textContent = labels[score];
}
window.updatePasswordStrength = updatePasswordStrength;

document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-password-meter]').forEach((input) => {
    const meterId = input.getAttribute('data-password-meter');
    const meter = document.querySelector(meterId);
    if (meter) {
      input.addEventListener('input', () => updatePasswordStrength(input, meter));
    }
  });
});

// =========================================
// NProgress on form submit
// =========================================
document.addEventListener('submit', function (e) {
  if (typeof NProgress !== 'undefined') {
    NProgress.configure({ showSpinner: false, trickleSpeed: 200 });
    NProgress.start();
  }
});

// =========================================
// Confirm before destructive actions
// =========================================
document.addEventListener('click', function (e) {
  const trigger = e.target.closest('[data-confirm]');
  if (trigger) {
    if (!confirm(trigger.getAttribute('data-confirm') || 'Are you sure?')) {
      e.preventDefault();
      e.stopPropagation();
    }
  }
});

// =========================================
// Category selector for expense form
// =========================================
document.addEventListener('click', function (e) {
  const btn = e.target.closest('.cat-icon-btn');
  if (btn) {
    const wrapper = btn.closest('.cat-icon-grid');
    if (!wrapper) return;
    wrapper.querySelectorAll('.cat-icon-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    const hidden = document.getElementById('category_hidden');
    if (hidden) hidden.value = btn.getAttribute('data-cat-id');
  }
});

// =========================================
// Split type toggle for expense form
// =========================================
function onSplitTypeChange() {
  const val = document.querySelector('input[name="split_type"]:checked')?.value;
  document.querySelectorAll('.split-section').forEach((s) => (s.style.display = 'none'));
  const target = document.getElementById(`split-${val}`);
  if (target) target.style.display = '';
  recalcSplitPreview();
}
window.onSplitTypeChange = onSplitTypeChange;

function recalcSplitPreview() {
  const amount = parseFloat(document.getElementById('id_amount')?.value || 0);
  const splitType = document.querySelector('input[name="split_type"]:checked')?.value;
  const preview = document.getElementById('split-preview');
  if (!preview) return;
  preview.innerHTML = '';
  if (!amount || !splitType) return;
  if (splitType === 'equal') {
    const checked = document.querySelectorAll('input[name="split_user_ids"]:checked');
    if (!checked.length) return;
    const share = (amount / checked.length).toFixed(2);
    checked.forEach((cb) => {
      const name = cb.getAttribute('data-name');
      const div = document.createElement('div');
      div.className = 'flex justify-between mb-2';
      div.innerHTML = `<span>${name}</span><strong>₹${share}</strong>`;
      preview.appendChild(div);
    });
  } else if (splitType === 'percentage') {
    document.querySelectorAll('[data-percent-for]').forEach((inp) => {
      const pct = parseFloat(inp.value || 0);
      if (pct > 0) {
        const name = inp.getAttribute('data-name');
        const due = (amount * pct / 100).toFixed(2);
        const div = document.createElement('div');
        div.className = 'flex justify-between mb-2';
        div.innerHTML = `<span>${name} (${pct}%)</span><strong>₹${due}</strong>`;
        preview.appendChild(div);
      }
    });
  } else if (splitType === 'custom') {
    let total = 0;
    document.querySelectorAll('[data-amount-for]').forEach((inp) => {
      const amt = parseFloat(inp.value || 0);
      if (amt > 0) {
        const name = inp.getAttribute('data-name');
        total += amt;
        const div = document.createElement('div');
        div.className = 'flex justify-between mb-2';
        div.innerHTML = `<span>${name}</span><strong>₹${amt.toFixed(2)}</strong>`;
        preview.appendChild(div);
      }
    });
    const diff = (total - amount).toFixed(2);
    const summary = document.createElement('div');
    summary.className = Math.abs(total - amount) < 0.01 ? 'text-success-strong' : 'text-danger-strong';
    summary.innerHTML = `<strong>Total: ₹${total.toFixed(2)} ${Math.abs(total - amount) < 0.01 ? '✓' : `(off by ₹${diff})`}</strong>`;
    preview.appendChild(summary);
  } else if (splitType === 'only_me') {
    preview.innerHTML = `<div>You will pay ₹${amount.toFixed(2)} alone (personal expense)</div>`;
  }
}
window.recalcSplitPreview = recalcSplitPreview;

document.addEventListener('input', function (e) {
  if (e.target.matches('#id_amount, [data-percent-for], [data-amount-for]') || e.target.matches('input[name="split_user_ids"]')) {
    recalcSplitPreview();
  }
});

document.addEventListener('change', function (e) {
  if (e.target.matches('input[name="split_type"]') || e.target.matches('input[name="split_user_ids"]')) {
    onSplitTypeChange();
  }
});

document.addEventListener('DOMContentLoaded', function () {
  if (document.querySelector('input[name="split_type"]:checked')) {
    onSplitTypeChange();
  }
});

// =========================================
// Chatbot quick prompts
// =========================================
function setQuickPrompt(text) {
  const ta = document.querySelector('#chat-input');
  if (ta) {
    ta.value = text;
    ta.focus();
  }
}
window.setQuickPrompt = setQuickPrompt;

// =========================================
// Chatbot send
// =========================================
async function sendChatMessage() {
  const ta = document.querySelector('#chat-input');
  if (!ta) return;
  const message = ta.value.trim();
  if (!message) return;
  const sessionId = document.querySelector('#session-id')?.value;
  const csrf = document.querySelector('[name=csrfmiddlewaretoken]')?.value;
  const messages = document.querySelector('#chat-messages');
  // append user msg
  const userDiv = document.createElement('div');
  userDiv.className = 'chat-msg user';
  userDiv.textContent = message;
  messages.appendChild(userDiv);
  // append loading AI
  const aiDiv = document.createElement('div');
  aiDiv.className = 'chat-msg ai';
  aiDiv.innerHTML = '<em>✈️ Thinking...</em>';
  messages.appendChild(aiDiv);
  ta.value = '';
  ta.style.height = 'auto';
  messages.scrollTop = messages.scrollHeight;
  try {
    const res = await fetch('/chatbot/send/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrf,
      },
      body: JSON.stringify({ message, session_id: sessionId }),
    });
    const data = await res.json();
    aiDiv.textContent = data.reply || 'No response.';
    messages.scrollTop = messages.scrollHeight;
  } catch (err) {
    aiDiv.textContent = 'Sorry, I had trouble responding. Please try again.';
  }
}
window.sendChatMessage = sendChatMessage;

document.addEventListener('keydown', function (e) {
  if (e.target.id === 'chat-input' && e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendChatMessage();
  }
});
