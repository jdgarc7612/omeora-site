(function () {
  'use strict';
  const isProduction = location.origin === 'https://omeora.com';

  const menu = document.querySelector('.mobile-menu');
  if (menu) {
    const toggle = menu.querySelector('summary');
    const panel = menu.querySelector('.mobile-menu-panel');
    const label = toggle.querySelector('.menu-label');
    const syncMenu = () => {
      panel.hidden = !menu.open;
      label.textContent = menu.open ? 'Close' : 'Menu';
    };
    const setMenuOpen = (open) => {
      menu.open = open;
      syncMenu();
    };
    syncMenu();
    // Hide the floating panel explicitly, not just through the native disclosure.
    toggle.addEventListener('click', (event) => {
      event.preventDefault();
      setMenuOpen(!menu.open);
    });
    menu.addEventListener('toggle', syncMenu);
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && menu.open) {
        setMenuOpen(false);
        toggle.focus();
      }
    });
    document.addEventListener('click', (event) => {
      if (menu.open && !menu.contains(event.target)) setMenuOpen(false);
    });
    menu.addEventListener('click', (event) => {
      const link = event.target.closest('a');
      if (!link || event.defaultPrevented || event.button !== 0 ||
          event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const url = new URL(link.href);
      if (url.origin === location.origin && url.pathname === location.pathname && url.hash) {
        const section = document.getElementById(url.hash.slice(1))?.closest('section');
        setMenuOpen(false);
        if (section) {
          section.setAttribute('tabindex', '-1');
          requestAnimationFrame(() => section.focus({preventScroll:true}));
        }
      }
    });
    window.matchMedia('(max-width: 767px) and (orientation: portrait)').addEventListener?.('change', (event) => {
      if (!event.matches) setMenuOpen(false);
    });
  }

  const form = document.querySelector('#join-form');
  if (!form) return;
  const input = form.elements.email, msg = document.querySelector('#msg'), button = form.querySelector('button');
  button.disabled = false;
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (form.elements.website.value) return;
    const email = input.value.trim();
    if (!input.checkValidity() || !email) {
      input.setAttribute('aria-invalid','true');
      msg.textContent = 'Enter a valid email address.';
      input.focus();
      return;
    }
    input.removeAttribute('aria-invalid');
    if (!isProduction) {
      msg.textContent = 'Preview only: no email was submitted.';
      return;
    }
    button.disabled = true;
    msg.textContent = 'Adding you…';
    try {
      const result = await fetch('https://vhdgzetrzcypkanpqzrz.supabase.co/rest/v1/early_access',{
        method:'POST',
        headers:{apikey:'sb_publishable_kBjO_LNoqUfizTNbOVXKQw_dgB4PyVF','Content-Type':'application/json',Prefer:'return=minimal'},
        body:JSON.stringify({email,source:form.dataset.source || 'landing'})
      });
      if (!result.ok && result.status !== 409) throw new Error('request failed');
      msg.textContent = 'Thanks. We’ll email you about early access.';
      form.reset();
    } catch (_) {
      msg.textContent = 'We couldn’t save your email. Please try again.';
    } finally {
      button.disabled = false;
    }
  });
})();
