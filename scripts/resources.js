const search = document.querySelector('.guide-search input');
const statusLine = document.querySelector('.count');
const buttons = [...document.querySelectorAll('.chips button')];
const guides = [...document.querySelectorAll('.catalog .card')];
const en = document.documentElement.lang === 'en';
const fold = text => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
let topic = '';

function filterGuides() {
  const term = fold(search.value);
  let count = 0;
  for (const guide of guides) {
    guide.hidden = (topic && guide.dataset.topic !== topic) ||
      !fold(guide.querySelector('div').textContent).includes(term);
    if (!guide.hidden) count++;
  }
  statusLine.textContent = count
    ? (en ? count + ' of ' + guides.length + ' guides' : count + ' de ' + guides.length + ' guías')
    : (en ? 'No matches. Try another search or topic.' : 'Sin resultados. Prueba otra búsqueda o tema.');
}

for (const button of buttons) {
  button.addEventListener('click', () => {
    topic = button.dataset.topic;
    for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
    filterGuides();
  });
}
search.addEventListener('input', filterGuides);
search.hidden = document.querySelector('.chips').hidden = false;
filterGuides();
