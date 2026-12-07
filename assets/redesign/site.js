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
      status.textContent = 'Thank you for getting in touch. We’ll be in touch shortly.';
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
