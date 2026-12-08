document.getElementById('year').textContent = new Date().getFullYear();

const enquiry = document.getElementById('enquiry');

enquiry?.addEventListener('submit', async event => {
  event.preventDefault();

  const button = enquiry.querySelector('button[type="submit"]');
  const status = document.getElementById('enquiry-status');
  const originalLabel = button.textContent;

  if (button.disabled) return;

  const data = new FormData(enquiry);
  button.disabled = true;
  button.textContent = 'Sending your enquiry…';
  status.textContent = 'Sending…';

  try {
    const response = await fetch(enquiry.action, {
      method: enquiry.method,
      headers: { Accept: 'application/json' },
      body: data
    });

    if (response.status === 429) {
      status.textContent = 'Too many requests. Please wait a moment and try again.';
    } else if (response.ok) {
      enquiry.reset();
      status.textContent = 'Thank you for your enquiry. We’ll be in touch shortly.';
    } else {
      throw new Error('Submission unsuccessful');
    }
  } catch {
    status.textContent = 'We couldn’t confirm your enquiry was sent. Please try again or email enquiries@mercantiworld.com directly.';
  } finally {
    button.disabled = false;
    button.textContent = originalLabel;
  }
});


/* Optional analytics: no Google requests until affirmative consent. */
(() => {
  const id = 'G-4KB3B9XTDG';
  const key = 'mercanti-analytics-v1';
  let choice;
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved && saved.expires > Date.now() && ['accepted','rejected'].includes(saved.choice)) choice = saved.choice;
  } catch {}
  window['ga-disable-' + id] = choice !== 'accepted';
  let loaded = false;
  function enable() {
    window['ga-disable-' + id] = false;
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', id, { allow_google_signals: false, allow_ad_personalization_signals: false });
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(script);
  }
  function disable() {
    window['ga-disable-' + id] = true;
    for (const item of document.cookie.split(';')) {
      const name = item.split('=')[0].trim();
      if (!/^_ga(?:_|$)|^_gid$|^_gat(?:_|$)/.test(name)) continue;
      for (const domain of ['', '; domain=' + location.hostname, '; domain=mercantiworld.com']) {
        document.cookie = name + '=; Max-Age=0; path=/' + domain;
      }
    }
  }
  const panel = document.createElement('section');
  panel.className = 'cookie-panel';
  panel.setAttribute('aria-labelledby', 'cookie-heading');
  panel.hidden = true;
  panel.innerHTML = '<h2 id="cookie-heading">Your privacy matters</h2><p>With your permission, Google Analytics uses cookies to help us understand how our website is used. You can accept or reject optional analytics cookies and change your choice at any time. We remember your preference for six months.</p><p><a href="privacy.pdf">Privacy policy</a> · <a href="https://policies.google.com/technologies/partner-sites">How Google uses data</a></p><div class="cookie-actions"><button type="button" data-choice="accepted">Accept analytics</button><button type="button" data-choice="rejected">Reject optional</button></div>';
  document.body.append(panel);
  const preferences = document.createElement('button');
  preferences.type = 'button';
  preferences.className = 'cookie-preferences';
  preferences.textContent = 'Cookie preferences';
  preferences.setAttribute('aria-controls', 'cookie-heading');
  document.querySelector('.footerlinks')?.append(preferences);
  preferences.addEventListener('click', () => {
    panel.hidden = false;
    panel.querySelector('button').focus();
  });
  panel.addEventListener('click', event => {
    const next = event.target.closest('button[data-choice]')?.dataset.choice;
    if (!next) return;
    const wasLoaded = loaded;
    choice = next;
    try { localStorage.setItem(key, JSON.stringify({choice, expires: Date.now() + 180 * 86400000})); } catch {}
    if (next === 'accepted') enable(); else disable();
    panel.hidden = true;
    preferences.focus({preventScroll:true});
    if (next === 'rejected' && wasLoaded) location.reload();
  });
  if (choice === 'accepted') enable();
  else { disable(); if (!choice) panel.hidden = false; }
})();
