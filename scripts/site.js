const menu = document.querySelector('#menu');
const toggle = document.querySelector('.toggle');
toggle.hidden = false;
toggle.addEventListener('click', () => {
  toggle.setAttribute('aria-expanded', String(toggle.getAttribute('aria-expanded') !== 'true'));
});
menu.addEventListener('click', () => toggle.setAttribute('aria-expanded', 'false'));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
    toggle.setAttribute('aria-expanded', 'false');
    toggle.focus();
  }
});

// Only an affirmative choice sets a persistent, first-party cookie.
// A refusal lasts for this tab and is never sent to the server.
const preference = 'pa_cookie_v1';
const banner = document.createElement('aside');
banner.className = 'cookies';
banner.hidden = true;
banner.setAttribute('aria-labelledby', 'cookie-title');
banner.innerHTML = document.documentElement.lang === 'en' ? `
  <div>
    <h2 id="cookie-title">Your cookie preference</h2>
    <p>If you accept, we use one first-party cookie to remember your choice for 180 days.
    If you reject, we remember your choice only in this tab. We use no analytics or advertising cookies.
    <a href="/en/privacy/#cookies">Learn more</a></p>
  </div>
  <div class="choices">
    <button type="button" data-choice="no">Reject</button>
    <button type="button" data-choice="yes">Accept</button>
  </div>` : `
  <div>
    <h2 id="cookie-title">Tu preferencia de cookies</h2>
    <p>Si aceptas, usamos una cookie propia durante 180 días para recordar tu elección.
    Sin cookies, recordamos el rechazo solo en esta pestaña. No usamos analítica ni publicidad.
    <a href="/privacidad/#cookies">Ver detalles</a></p>
  </div>
  <div class="choices">
    <button type="button" data-choice="no">Rechazar</button>
    <button type="button" data-choice="yes">Aceptar</button>
  </div>`;
document.body.append(banner);

function hasChoice() {
  try {
    if (document.cookie.split(';').some(item => item.trim() === preference + '=yes')) return true;
  } catch { /* Storage may be disabled. */ }
  try {
    return sessionStorage.getItem(preference) === 'no';
  } catch {
    return false;
  }
}

function showBanner(open) {
  banner.hidden = !open;
  document.documentElement.style.setProperty('--cookie-space', open ? banner.offsetHeight + 'px' : '0px');
}

let opener;
document.querySelectorAll('.preferences').forEach(button => {
  button.hidden = false;
  button.addEventListener('click', () => {
    opener = button;
    showBanner(true);
    banner.querySelector('button').focus({preventScroll: true});
  });
});

banner.addEventListener('click', event => {
  const choice = event.target.dataset.choice;
  if (!choice) return;
  const accepted = choice === 'yes';
  const secure = location.protocol === 'https:' ? '; Secure' : '';
  const lifetime = accepted ? 180 * 86400 : 0;
  try {
    document.cookie = preference + '=' + (accepted ? 'yes' : '') +
      '; Path=/; Max-Age=' + lifetime + '; SameSite=Lax' + secure;
  } catch { /* Do not block browsing if cookies are disabled. */ }
  try {
    if (accepted) sessionStorage.removeItem(preference);
    else sessionStorage.setItem(preference, 'no');
  } catch { /* The prompt may reappear on the next page. */ }
  showBanner(false);
  opener?.focus({preventScroll: true});
  opener = null;
});

window.addEventListener('resize', () => showBanner(!banner.hidden));
window.addEventListener('pageshow', () => showBanner(!hasChoice()));
showBanner(!hasChoice());

// Equivalent sections share fragment IDs across languages.
const languageLink = document.querySelector('.language');
function syncSection() {
  const id = location.hash.slice(1);
  languageLink.hash = id && document.getElementById(id) ? id : '';
}
window.addEventListener('hashchange', syncSection);
syncSection();
