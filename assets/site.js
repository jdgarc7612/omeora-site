(function () {
  'use strict';
  const isProduction = location.origin === 'https://omeora.com';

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
