// Mobile menu
const toggle = document.querySelector('.menu-toggle');
if (toggle) {
  toggle.addEventListener('click', () => {
    const open = document.body.classList.toggle('menu-open');
    toggle.setAttribute('aria-expanded', open);
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && document.body.classList.contains('menu-open')) toggle.click();
  });
}

// Full-size view of the home page portrait
const zoomable = document.querySelector('[data-lightbox]');
if (zoomable && window.HTMLDialogElement) {
  const img = zoomable.querySelector('img');
  const dialog = document.createElement('dialog');
  dialog.className = 'lightbox';
  dialog.innerHTML = '<img alt=""><button type="button" aria-label="Close">×</button>';
  dialog.querySelector('img').src = img.currentSrc || img.src;
  dialog.querySelector('img').alt = img.alt;
  document.body.append(dialog);
  zoomable.addEventListener('click', () => dialog.showModal());
  dialog.addEventListener('click', () => dialog.close());
}

// Portfolio: tiles rise into view as you scroll
const grid = document.querySelector('.portfolio-grid');
if (grid) {
  const items = [...grid.children];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Stagger tiles in the same row: left first, then middle, then right
  const setColumns = () => items.forEach((li) =>
    li.style.setProperty('--col', Math.round(li.offsetLeft / (li.offsetWidth || 1)) % 3));
  setColumns();
  if (reduced || !('IntersectionObserver' in window)) {
    items.forEach((li) => li.classList.add('in'));
  } else {
    const observer = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add('in'); observer.unobserve(e.target); }
    }), { threshold: 0.15 });
    items.forEach((li) => observer.observe(li));
  }
}

// Project pages: Escape closes the project and goes back to the portfolio
const closeProject = document.querySelector('.close-project');
if (closeProject) {
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !document.body.classList.contains('menu-open')) closeProject.click();
  });
}
