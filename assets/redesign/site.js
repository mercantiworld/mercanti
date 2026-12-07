document.getElementById('year').textContent = new Date().getFullYear();

const enquiry = document.getElementById('enquiry');

enquiry?.addEventListener('submit', async event => {
  event.preventDefault();

  const button = enquiry.querySelector('button[type="submit"]');
  const status = document.getElementById('enquiry-status');
  const originalLabel = button.textContent;
  const data = new FormData(enquiry);

  if (button.disabled) return;

  button.disabled = true;
  button.textContent = 'Sending your enquiry…';
  status.textContent = 'Sending…';

  try {
    const response = await fetch('https://formsubmit.co/ajax/enquiries@mercantiworld.com', {
      method: 'POST',
      headers: { Accept: 'application/json' },
      body: data
    });

    const result = await response.json();

    if (!response.ok || (result.success !== true && result.success !== 'true')) {
      throw new Error('Submission unsuccessful');
    }

    enquiry.reset();
    status.textContent = 'Thank you for getting in touch. We’ll be in touch shortly.';
  } catch {
    status.textContent = 'We couldn’t confirm your enquiry was sent. Please try again or email enquiries@mercantiworld.com directly.';
  } finally {
    button.disabled = false;
    button.textContent = originalLabel;
  }
});
