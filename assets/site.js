(function () {
  'use strict';
  const GA = 'G-17V966FWCZ';
  const KEY = 'omeora_site_analytics_v1';
  const isProduction = location.origin === 'https://omeora.com';
  const isSecure = location.protocol === 'https:';
  const privacySignal = () => navigator.globalPrivacyControl === true;
  const optOutFlag = 'ga-disable-' + GA;
  let loaded = false;
  function choice() {
    try { return localStorage.getItem(KEY); } catch (_) { return null; }
  }
  function remember(value) {
    try { localStorage.setItem(KEY, value); } catch (_) { /* block by default on the next page */ }
  }
  function optionalAnalytics() {
    if (loaded || !isProduction || privacySignal()) return;
    loaded = true;
    window[optOutFlag] = false;
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    gtag('consent', 'default', {
      ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted'
    });
    gtag('js', new Date());
    let referrer = '';
    try { referrer = new URL(document.referrer).origin; } catch (_) {}
    // Do not report query strings, form fields, or fragment contents.
    gtag('config', GA, {
      allow_google_signals: false, allow_ad_personalization_signals: false,
      send_page_view: false, cookie_domain: 'none', cookie_prefix: 'omeora_site'
    });
    gtag('event','page_view',{
      page_location: location.origin + location.pathname,
      page_referrer: referrer
    });
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA;
    document.head.append(script);
  }
  function disableAnalytics() {
    window[optOutFlag] = true;
    for (const entry of document.cookie.split(';')) {
      const key = entry.split('=')[0].trim();
      if (/^omeora_site_ga(?:_|$)/.test(key)) {
        document.cookie = key+'=; Max-Age=0; Path=/; SameSite=Lax'+(isSecure?'; Secure':'');
      }
    }
  }
  if (choice() === 'granted' && !privacySignal()) optionalAnalytics();
  else disableAnalytics();
  const dialog = document.createElement('dialog');
  dialog.className = 'consent-dialog';
  dialog.setAttribute('aria-labelledby','cookie-heading');
  dialog.innerHTML = '<h2 id="cookie-heading">Cookie settings</h2><p id="cookie-info"></p><p><a href="/privacy/">Website privacy</a></p><form method="dialog"><button value="denied">Keep analytics off</button><button value="granted">Allow analytics</button><button value="close" data-close>Close</button></form>';
  document.body.append(dialog);
  function openSettings(modal) {
    if (dialog.open) dialog.close();
    dialog.returnValue = '';
    dialog.querySelector('#cookie-info').textContent = privacySignal() ?
      'Analytics is off because your browser sends a Global Privacy Control signal.' :
      'Help us understand which pages people use. Analytics is optional and off unless you allow it. Current setting: '+
        (choice()==='granted'?'on.':'off.');
    dialog.querySelector('[value="granted"]').disabled = privacySignal();
    if (modal) dialog.showModal(); else dialog.show();
  }
  dialog.addEventListener('close', () => {
    if (dialog.open) return;
    const selected = dialog.returnValue;
    if (selected === 'denied') {
      remember('denied'); disableAnalytics();
    } else if (selected === 'granted' && !privacySignal()) {
      remember('granted');
      if (loaded) window[optOutFlag] = false; else optionalAnalytics();
    }
  });
  document.querySelectorAll('[data-cookie-settings]').forEach((button) => {
    button.addEventListener('click', () => openSettings(true));
  });
  // No automatic pop-up: analytics is already off. Choices remain available in each footer.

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
