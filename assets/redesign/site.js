document.getElementById('year').textContent = new Date().getFullYear();

const enquiry = document.getElementById('enquiry');

// FormSubmit handles the native POST and confirmation page.
enquiry?.addEventListener('submit', () => {
  const button = enquiry.querySelector('button[type="submit"]');
  button.disabled = true;
  button.textContent = 'Sending your enquiry…';
  document.getElementById('enquiry-status').textContent = 'Sending…';
});

window.addEventListener('pageshow', () => {
  if (!enquiry) return;
  const button = enquiry.querySelector('button[type="submit"]');
  button.disabled = false;
  button.textContent = "Let's talk about your project ↗";
  document.getElementById('enquiry-status').textContent = '';
});
