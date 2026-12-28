(() => {
  'use strict';

  const navbar = document.querySelector('.navbar');
  const menuToggle = document.querySelector('#menu-toggle');
  const mainNav = document.querySelector('#main-nav');
  const dropdowns = Array.from(document.querySelectorAll('.nav-dd'));
  const scrollTopBtn = document.querySelector('#scroll-top');
  const form = document.querySelector('#enquiry-form');
  const feedback = document.querySelector('#form-feedback');
  const toastHost = document.querySelector('#toasts');

  function closeMenu() {
    if (!mainNav || !menuToggle) return;
    mainNav.classList.remove('open');
    menuToggle.setAttribute('aria-expanded', 'false');
  }

  function closeDropdowns(except = null) {
    dropdowns.forEach((dd) => {
      if (dd !== except) dd.open = false;
    });
  }

  // Mobile Menu
  if (menuToggle && mainNav) {
    menuToggle.addEventListener('click', () => {
      const open = mainNav.classList.toggle('open');
      menuToggle.setAttribute('aria-expanded', String(open));
      if (!open) closeDropdowns();
    });

    mainNav.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => {
        closeMenu();
        closeDropdowns();
      });
    });
  }

  // Keep only one dropdown open at a time
  dropdowns.forEach((dd) => {
    dd.addEventListener('toggle', () => {
      if (dd.open) closeDropdowns(dd);
    });
  });

  // Close menus on outside click or Escape
  document.addEventListener('click', (event) => {
    if (!event.target.closest('.nav-dd')) closeDropdowns();
    if (mainNav && menuToggle && !event.target.closest('.navbar')) closeMenu();
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      closeDropdowns();
      closeMenu();
    }
  });

  // Dark / Light Theme Toggle (persisted safely in localStorage)
  const themeToggle = document.querySelector('#theme-toggle');
  const rootEl = document.documentElement;
  function applyTheme(theme) {
    if (theme === 'dark') {
      rootEl.setAttribute('data-theme', 'dark');
    } else {
      rootEl.removeAttribute('data-theme');
    }
    if (themeToggle) themeToggle.setAttribute('aria-pressed', String(theme === 'dark'));
  }
  try {
    const saved = localStorage.getItem('mitradeep-theme');
    if (saved === 'dark' || saved === 'light') {
      applyTheme(saved);
    } else if (matchMedia('(prefers-color-scheme: dark)').matches) {
      applyTheme('dark');
    }
  } catch (e) { /* storage disabled */ }

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const next = rootEl.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      try { localStorage.setItem('mitradeep-theme', next); } catch (e) { /* ignore */ }
    });
  }

  // Navbar shadow + Scroll progress bar + Back-to-top + Scroll-spy
  const progressBar = document.querySelector('#scroll-progress');
  const spyLinks = Array.from(document.querySelectorAll('.main-nav > a[href^="#"]'))
    .map((a) => ({ link: a, target: document.querySelector(a.getAttribute('href')) }))
    .filter((item) => item.target);

  function handleScroll() {
    const y = window.scrollY || 0;
    if (navbar) navbar.classList.toggle('scrolled', y > 16);
    if (scrollTopBtn) scrollTopBtn.classList.toggle('visible', y > 480);
    if (progressBar) {
      const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      progressBar.style.width = Math.min(100, (y / max) * 100) + '%';
    }
    const marker = y + 140;
    let active = null;
    spyLinks.forEach(({ link, target }) => {
      if (target.offsetTop <= marker) active = link;
    });
    spyLinks.forEach(({ link }) => link.classList.toggle('active', link === active));
  }
  window.addEventListener('scroll', handleScroll, { passive: true });
  handleScroll();

  // Interactive Hero Dashboard Tabs
  const dashTabs = Array.from(document.querySelectorAll('.dash-tab'));
  const dashPanes = Array.from(document.querySelectorAll('.dash-pane'));
  dashTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      const id = tab.dataset.dashTab;
      dashTabs.forEach((t) => {
        const active = t === tab;
        t.classList.toggle('active', active);
        t.setAttribute('aria-selected', String(active));
      });
      dashPanes.forEach((pane) => {
        const match = pane.dataset.dashPane === id;
        pane.classList.toggle('active', match);
        pane.hidden = !match;
      });
    });
  });

  if (scrollTopBtn) {
    scrollTopBtn.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // Toast helper
  function toast(type, title, message, persistent = false) {
    if (!toastHost) return null;
    const el = document.createElement('div');
    el.className = 'toast ' + type;

    const icon = document.createElement('span');
    icon.className = 'toast-icon';
    icon.textContent = ({ success: '✓', error: '!', warning: '!', info: '↗' })[type] || '•';
    icon.setAttribute('aria-hidden', 'true');

    const body = document.createElement('div');
    const heading = document.createElement('strong');
    const text = document.createElement('p');
    heading.textContent = title;
    text.textContent = message;
    body.append(heading, text);

    const close = document.createElement('button');
    close.type = 'button';
    close.textContent = '×';
    close.setAttribute('aria-label', 'Dismiss notification');
    close.addEventListener('click', () => el.remove());

    el.append(icon, body, close);
    toastHost.append(el);
    while (toastHost.children.length > 4) toastHost.firstElementChild.remove();
    if (!persistent) setTimeout(() => el.remove(), 6000);
    return el;
  }

  // Reveal on scroll
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.remove('pending');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.06, rootMargin: '0px 0px -30px 0px' });

    document.querySelectorAll('.reveal').forEach((el) => {
      el.classList.add('pending');
      observer.observe(el);
    });
  }

  // Animated Stat Counters (respects reduced motion)
  const statVals = Array.from(document.querySelectorAll('.stat-val[data-count]'));
  if (statVals.length && 'IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const statObs = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        statObs.unobserve(el);
        const raw = el.dataset.count || '';
        const match = raw.match(/^(\d+)(.*)$/);
        if (!match || raw.includes('/')) return;
        const target = parseInt(match[1], 10);
        const suffix = match[2];
        const start = performance.now();
        const duration = 850;
        function tick(now) {
          const t = Math.min(1, (now - start) / duration);
          const eased = 1 - Math.pow(1 - t, 3);
          el.textContent = Math.round(eased * target) + suffix;
          if (t < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      });
    }, { threshold: 0.4 });
    statVals.forEach((el) => statObs.observe(el));
  }

  // Product category filter tabs + Live Search
  const filterBtns = Array.from(document.querySelectorAll('.filter-btn'));
  const productCards = Array.from(document.querySelectorAll('#products-grid .product-card'));
  const searchInput = document.querySelector('#product-search');
  const searchClear = document.querySelector('#search-clear');
  const productsCount = document.querySelector('#products-count');
  const productsEmpty = document.querySelector('#products-empty');
  const resetFiltersBtn = document.querySelector('#reset-filters');
  let activeCategory = 'All';

  function applyProductFilters() {
    const query = searchInput ? searchInput.value.trim().toLowerCase() : '';
    if (searchClear) searchClear.hidden = !query;
    let visible = 0;
    productCards.forEach((card) => {
      const catOk = activeCategory === 'All' || card.dataset.category === activeCategory;
      const haystack = card.dataset.search || card.textContent.toLowerCase();
      const qOk = !query || haystack.includes(query);
      const show = catOk && qOk;
      card.classList.toggle('hidden', !show);
      if (show) {
        card.classList.remove('pending');
        visible += 1;
      }
    });
    if (productsCount) {
      productsCount.textContent = `Showing ${visible} of ${productCards.length} software solutions`;
    }
    if (productsEmpty) productsEmpty.hidden = visible !== 0;
  }

  filterBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      activeCategory = btn.dataset.filter || 'All';
      filterBtns.forEach((b) => {
        const active = b === btn;
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', String(active));
      });
      applyProductFilters();
    });
  });

  if (searchInput) searchInput.addEventListener('input', applyProductFilters);
  if (searchClear) {
    searchClear.addEventListener('click', () => {
      searchInput.value = '';
      applyProductFilters();
      searchInput.focus();
    });
  }
  if (resetFiltersBtn) {
    resetFiltersBtn.addEventListener('click', () => {
      activeCategory = 'All';
      if (searchInput) searchInput.value = '';
      filterBtns.forEach((b) => {
        const active = b.dataset.filter === 'All';
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', String(active));
      });
      applyProductFilters();
    });
  }

  // Copy-to-Clipboard for Contact Cards with live checkmark state
  document.querySelectorAll('.copy-btn[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const val = btn.dataset.copy;
      try {
        await navigator.clipboard.writeText(val);
        btn.classList.add('copied');
        setTimeout(() => btn.classList.remove('copied'), 1800);
        toast('success', 'Copied', `${val} copied to clipboard.`);
      } catch (err) {
        toast('info', 'Contact', val);
      }
    });
  });

  // Tactile Click Ripple Effect (respects prefers-reduced-motion)
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.addEventListener('pointerdown', (event) => {
      const target = event.target.closest(
        '.btn, .filter-btn, .dash-tab, .theme-toggle, .copy-btn, .ai-chips button, .ai-action-btn, .ai-form button, .scroll-top'
      );
      if (!target || target.disabled) return;
      if (getComputedStyle(target).overflow !== 'hidden') return;
      const rect = target.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height) * 1.15;
      const wave = document.createElement('span');
      const isLight =
        target.classList.contains('filter-btn') && !target.classList.contains('active')
        || target.classList.contains('btn-white')
        || target.classList.contains('theme-toggle')
        || target.classList.contains('copy-btn')
        || target.classList.contains('scroll-top')
        || target.closest('.ai-chips');
      wave.className = isLight ? 'ripple ripple-dark' : 'ripple';
      wave.style.width = `${size}px`;
      wave.style.height = `${size}px`;
      wave.style.left = `${event.clientX - rect.left - size / 2}px`;
      wave.style.top = `${event.clientY - rect.top - size / 2}px`;
      target.append(wave);
      setTimeout(() => wave.remove(), 600);
    });
  }

  // Smooth Section Arrival Pulse on internal anchor clicks
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener('click', () => {
      const href = anchor.getAttribute('href');
      if (!href || href === '#') return;
      const section = document.querySelector(href);
      if (!section || !section.matches('section')) return;
      section.classList.remove('section-pulse');
      void section.offsetWidth;
      section.classList.add('section-pulse');
      setTimeout(() => section.classList.remove('section-pulse'), 950);
    });
  });

  // Preselect service or software product in enquiry form
  if (form) {
    // Live character counter & inline field validation cues
    const msgField = form.elements.message;
    const msgCount = document.querySelector('#msg-count');
    function updateCharCount() {
      if (!msgField || !msgCount) return;
      const len = msgField.value.length;
      msgCount.textContent = `${len} / 2000`;
      msgCount.classList.toggle('warn', len > 1800);
    }
    if (msgField) {
      msgField.addEventListener('input', updateCharCount);
      updateCharCount();
    }

    form.querySelectorAll('input:not([type="hidden"]), select, textarea').forEach((field) => {
      if (field.name === 'website') return;
      field.addEventListener('blur', () => {
        if (!field.value.trim() && !field.required) {
          field.classList.remove('is-valid', 'is-invalid');
          return;
        }
        const ok = field.checkValidity();
        field.classList.toggle('is-valid', ok);
        field.classList.toggle('is-invalid', !ok);
      });
      field.addEventListener('input', () => {
        if (field.classList.contains('is-invalid') && field.checkValidity()) {
          field.classList.remove('is-invalid');
          field.classList.add('is-valid');
        }
      });
    });
    document.querySelectorAll('[data-service]').forEach((link) => {
      link.addEventListener('click', () => {
        const svc = link.dataset.service;
        const note = link.dataset.note;
        if (svc && form.elements.service) {
          const hasOption = Array.from(form.elements.service.options).some((opt) => opt.value === svc);
          form.elements.service.value = hasOption ? svc : 'Ready-Made Software Product';
        }
        if (note && form.elements.message && !form.elements.message.value.trim()) {
          form.elements.message.value = note;
        }
        closeDropdowns();
        closeMenu();
        toast('info', 'Enquiry selected', `${svc} — complete your details below to send.`);
      });
    });

    if (document.querySelector('.alert-error li')) {
      document.querySelector('#contact').scrollIntoView();
    }

    let lastInvalid = 0;
    form.addEventListener('invalid', () => {
      if (Date.now() - lastInvalid > 1000) {
        lastInvalid = Date.now();
        toast('warning', 'Check your information', 'Please complete all required fields correctly.');
      }
    }, true);

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      if (!form.checkValidity()) {
        form.reportValidity();
        return;
      }

      const button = form.querySelector('button[type="submit"]');
      if (!button || button.disabled) return;
      const originalHtml = button.innerHTML;
      button.disabled = true;
      button.textContent = 'Sending…';
      if (feedback) feedback.textContent = 'Sending your request…';
      const pending = toast('info', 'Sending request', 'Please wait while we save your enquiry.', true);

      try {
        const response = await fetch('/contact', {
          method: 'POST',
          headers: { Accept: 'application/json' },
          body: new URLSearchParams(new FormData(form)),
        });
        const result = await response.json();
        if (!response.ok || !result.ok) {
          const message = (result.errors || ['Unable to save your enquiry.']).join(' ');
          if (feedback) feedback.textContent = message;
          toast(response.status === 422 ? 'warning' : 'error', 'Request not sent', message);
          return;
        }
        form.reset();
        updateCharCount();
        form.querySelectorAll('.is-valid, .is-invalid').forEach((f) => f.classList.remove('is-valid', 'is-invalid'));
        if (feedback) feedback.textContent = result.message;
        toast('success', 'Request received', result.message + ' Thank you for contacting Mitradeep Technologies.');
      } catch (err) {
        const msg = 'Could not confirm submission. Please check your connection before retrying.';
        if (feedback) feedback.textContent = msg;
        toast('error', 'Connection problem', msg);
      } finally {
        if (pending) pending.remove();
        button.disabled = false;
        button.innerHTML = originalHtml;
      }
    });
  }

  const successAlert = document.querySelector('.alert-success');
  const errorAlert = document.querySelector('.alert-error');
  if (successAlert) toast('success', 'Request received', successAlert.textContent.trim());
  if (errorAlert) toast('error', 'Request not sent', errorAlert.textContent.trim());

  // Self-Contained AI Agent Chat Widget (XSS-safe: textContent only)
  const aiToggle = document.querySelector('#ai-toggle');
  const aiPanel = document.querySelector('#ai-panel');
  const aiClose = document.querySelector('#ai-close');
  const aiMessages = document.querySelector('#ai-messages');
  const aiChips = document.querySelector('#ai-chips');
  const aiForm = document.querySelector('#ai-form');
  const aiInput = document.querySelector('#ai-input');
  const aiSend = document.querySelector('#ai-send');

  if (aiToggle && aiPanel && aiMessages && aiForm && aiInput && aiSend) {
    const aiCsrf = aiPanel.dataset.csrf || '';
    const waUrl = aiPanel.dataset.whatsapp || 'https://wa.me/918890427707';

    function setAiOpen(open) {
      aiPanel.hidden = !open;
      aiToggle.setAttribute('aria-expanded', String(open));
      if (open) aiInput.focus();
    }

    aiToggle.addEventListener('click', () => setAiOpen(aiPanel.hidden));
    if (aiClose) aiClose.addEventListener('click', () => setAiOpen(false));
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && !aiPanel.hidden) setAiOpen(false);
    });

    function appendMessage(role, text, extra = {}) {
      const bubble = document.createElement('div');
      bubble.className = 'ai-msg ' + role;
      const p = document.createElement('p');
      p.textContent = text;
      bubble.append(p);

      if (role === 'bot' && (extra.service || extra.whatsapp)) {
        const actions = document.createElement('div');
        actions.className = 'ai-msg-actions';
        if (extra.service && form) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'ai-action-btn';
          btn.textContent = 'Enquire: ' + extra.service;
          btn.addEventListener('click', () => {
            if (form.elements.service) {
              const found = Array.from(form.elements.service.options).some((opt) => opt.value === extra.service);
              form.elements.service.value = found ? extra.service : 'Ready-Made Software Product';
            }
            if (form.elements.message && !form.elements.message.value.trim()) {
              form.elements.message.value = 'Hi Mitradeep team, I would like details about ' + extra.service + '.';
            }
            setAiOpen(false);
            const contact = document.querySelector('#contact');
            if (contact) contact.scrollIntoView({ behavior: 'smooth' });
            toast('info', 'Service selected', extra.service + ' — complete the form to submit.');
          });
          actions.append(btn);
        }
        if (extra.whatsapp) {
          const wa = document.createElement('a');
          wa.className = 'ai-action-btn wa';
          wa.href = waUrl;
          wa.target = '_blank';
          wa.rel = 'noopener noreferrer';
          wa.textContent = 'Chat on WhatsApp ↗';
          actions.append(wa);
        }
        bubble.append(actions);
      }

      aiMessages.append(bubble);
      while (aiMessages.children.length > 40) aiMessages.firstElementChild.remove();
      aiMessages.scrollTop = aiMessages.scrollHeight;
      return bubble;
    }

    function renderChips(list) {
      if (!aiChips || !Array.isArray(list) || !list.length) return;
      aiChips.replaceChildren();
      list.slice(0, 4).forEach((label) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.textContent = label;
        btn.addEventListener('click', () => sendAiQuery(label));
        aiChips.append(btn);
      });
    }

    async function sendAiQuery(rawText) {
      const text = (rawText || '').trim();
      if (!text || aiSend.disabled) return;
      appendMessage('user', text);
      aiInput.value = '';
      aiSend.disabled = true;
      const typing = appendMessage('bot typing', 'Thinking…');

      try {
        const response = await fetch('/api/chat', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Accept: 'application/json',
            'X-CSRF-Token': aiCsrf,
          },
          body: JSON.stringify({ message: text }),
        });
        const data = await response.json();
        typing.remove();
        if (!response.ok || !data.ok) {
          appendMessage('bot', data.error || 'Unable to process your question right now.');
          return;
        }
        appendMessage('bot', data.reply, { service: data.service, whatsapp: Boolean(data.whatsapp) });
        renderChips(data.suggestions);
      } catch (err) {
        typing.remove();
        appendMessage('bot', 'Connection issue. Please try again or reach us on WhatsApp.', { whatsapp: true });
      } finally {
        aiSend.disabled = false;
        aiInput.focus();
      }
    }

    aiForm.addEventListener('submit', (event) => {
      event.preventDefault();
      sendAiQuery(aiInput.value);
    });

    if (aiChips) {
      aiChips.querySelectorAll('button[data-q]').forEach((btn) => {
        btn.addEventListener('click', () => sendAiQuery(btn.dataset.q));
      });
    }
  }
})();
