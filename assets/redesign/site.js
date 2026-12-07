document.getElementById('year').textContent = new Date().getFullYear();

document.getElementById('enquiry')?.addEventListener('submit', e => {
  e.preventDefault();
  const d = new FormData(e.target);

  location.href = 'mailto:enquiries@mercantiworld.com?subject=' +
    encodeURIComponent('Get started — ' + d.get('interest')) +
    '&body=' +
    encodeURIComponent([...d].map(([k, v]) => k + ': ' + v).join('\n\n'));
});
