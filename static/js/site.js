(() => {
  'use strict';

  const qs = (selector, root = document) => root.querySelector(selector);
  const qsa = (selector, root = document) => [...root.querySelectorAll(selector)];

  // Responsive navigation.
  const navToggle = qs('.nav-toggle');
  const nav = qs('.main-nav');
  if (navToggle && nav) {
    const closeNav = () => {
      nav.classList.remove('open');
      navToggle.setAttribute('aria-expanded', 'false');
    };
    navToggle.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      navToggle.setAttribute('aria-expanded', String(open));
    });
    qsa('.main-nav > a').forEach(link => link.addEventListener('click', closeNav));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') closeNav();
    });
    document.addEventListener('click', event => {
      if (!nav.contains(event.target) && !navToggle.contains(event.target) && nav.classList.contains('open')) closeNav();
    });
  }

  // Mobile service submenu without breaking desktop hover/focus behavior.
  qsa('.nav-item.has-menu > a').forEach(link => {
    link.addEventListener('click', event => {
      if (window.matchMedia('(max-width: 900px)').matches) {
        const parent = link.closest('.nav-item');
        if (!parent.classList.contains('menu-open')) {
          event.preventDefault();
          parent.classList.add('menu-open');
        }
      }
    });
  });

  // Homepage freight-mode tabs.
  qsa('[data-mode-tabs]').forEach(group => {
    const scope = group.closest('form') || group.parentElement;
    const input = qs('[data-mode-input]', scope);
    qsa('button[data-mode]', group).forEach(button => {
      button.addEventListener('click', () => {
        qsa('button[data-mode]', group).forEach(item => item.classList.remove('active'));
        button.classList.add('active');
        if (input) input.value = button.dataset.mode || 'multi';
      });
    });
  });

  // Quote dimension helper.
  const quoteForm = qs('[data-quote-form]');
  if (quoteForm) {
    const length = qs('[name="length_cm"]', quoteForm);
    const width = qs('[name="width_cm"]', quoteForm);
    const height = qs('[name="height_cm"]', quoteForm);
    const volume = qs('[name="volume_m3"]', quoteForm);
    const result = qs('[data-volume-result]', quoteForm);
    const resultValue = qs('[data-volume-value]', quoteForm);
    const useVolume = qs('[data-use-volume]', quoteForm);
    let calculated = null;

    const calculate = () => {
      const values = [length, width, height].map(input => input ? Number.parseFloat(input.value) : NaN);
      if (values.every(v => Number.isFinite(v) && v > 0)) {
        calculated = values.reduce((a, b) => a * b, 1) / 1_000_000;
        if (resultValue) resultValue.textContent = calculated.toFixed(3);
        if (result) result.hidden = false;
      } else {
        calculated = null;
        if (result) result.hidden = true;
      }
    };
    [length, width, height].filter(Boolean).forEach(input => input.addEventListener('input', calculate));
    if (useVolume && volume) useVolume.addEventListener('click', () => {
      if (calculated !== null) {
        volume.value = calculated.toFixed(3);
        volume.focus();
      }
    });

    quoteForm.addEventListener('submit', () => {
      const button = qs('[data-submit-button]', quoteForm);
      if (button) {
        button.disabled = true;
        button.dataset.originalText = button.textContent;
        button.textContent = 'Submitting…';
        // Re-enable if browser-side constraint validation prevents submission.
        setTimeout(() => {
          button.disabled = false;
          button.textContent = button.dataset.originalText || 'Submit Quote Request →';
        }, 7000);
      }
    });
  }

  // Password visibility toggle.
  qsa('[data-password-toggle]').forEach(button => {
    button.addEventListener('click', () => {
      const wrap = button.closest('.password-wrap');
      const input = wrap ? qs('input', wrap) : null;
      if (!input) return;
      const visible = input.type === 'text';
      input.type = visible ? 'password' : 'text';
      button.textContent = visible ? 'Show' : 'Hide';
      button.setAttribute('aria-label', visible ? 'Show password' : 'Hide password');
    });
  });

  // Clipboard helpers with safe fallback.
  const copyText = async text => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    const ok = document.execCommand('copy');
    area.remove();
    return ok;
  };

  qsa('[data-copy-trigger]').forEach(button => {
    button.addEventListener('click', async () => {
      const box = button.closest('[data-copy-value]');
      if (!box) return;
      try {
        await copyText(box.dataset.copyValue || '');
        const old = button.textContent;
        button.textContent = 'Copied';
        setTimeout(() => button.textContent = old, 1400);
      } catch (_) {}
    });
  });
  qsa('[data-copy-text]').forEach(button => {
    button.addEventListener('click', async () => {
      try {
        await copyText(button.dataset.copyText || '');
        const old = button.textContent;
        button.textContent = 'Copied';
        setTimeout(() => button.textContent = old, 1200);
      } catch (_) {}
    });
  });

  // Accordion: allow one open item per group for easier scanning.
  qsa('[data-accordion]').forEach(group => {
    qsa('details', group).forEach(item => {
      item.addEventListener('toggle', () => {
        if (!item.open) return;
        qsa('details', group).forEach(other => {
          if (other !== item) other.open = false;
        });
      });
    });
  });

  // Dismiss Django messages.
  qsa('.message-close').forEach(button => {
    button.addEventListener('click', () => {
      const message = button.closest('.message');
      if (message) message.remove();
    });
  });

  // Scroll reveal. Content stays visible if JS is unavailable or motion is reduced.
  const reveals = qsa('.reveal');
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -50px', threshold: 0.08 });
    reveals.forEach(node => observer.observe(node));
  } else {
    reveals.forEach(node => node.classList.add('is-visible'));
  }

  // Back to top.
  const backTop = qs('.back-top');
  if (backTop) {
    const update = () => backTop.classList.toggle('visible', window.scrollY > 700);
    update();
    window.addEventListener('scroll', update, { passive: true });
    backTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  // Essential-cookie notice. Does not activate analytics by itself.
  const banner = qs('[data-cookie-banner]');
  const accept = qs('[data-cookie-accept]');
  if (banner && accept) {
    let acknowledged = false;
    try { acknowledged = localStorage.getItem('lightex_cookie_notice') === '1'; } catch (_) {}
    if (!acknowledged) banner.hidden = false;
    accept.addEventListener('click', () => {
      try { localStorage.setItem('lightex_cookie_notice', '1'); } catch (_) {}
      banner.hidden = true;
    });
  }

  // External links opened in a new tab receive opener protection even if content is edited later.
  qsa('a[target="_blank"]').forEach(link => {
    const rel = new Set((link.getAttribute('rel') || '').split(/\s+/).filter(Boolean));
    rel.add('noopener');
    rel.add('noreferrer');
    link.setAttribute('rel', [...rel].join(' '));
  });
})();
