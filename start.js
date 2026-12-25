// Which screen is showing.
{
const K = window.Keel, { $, $$ } = K, main = $('#main'); let leave = null, was = null; const spot = {};
const route = () => { const h = decodeURIComponent(location.hash.slice(1)); if (h.startsWith('q-') && K.byId[h.slice(2)]) return ['q', h.slice(2), h]; if (h === 'chapter-1') return ['chapter', null, h]; return K.views[h] && h !== 'q' && h !== 'chapter' ? [h, null, h] : ['home', null, 'home']; };
K.go = again => { const [v, id, h] = route(); if (h === was && !again) return; if (was) spot[was] = scrollY; leave?.(); leave = null; K.tip(); const back = K.popped; K.popped = false;
  const view = K.views[v]; main.innerHTML = view.html(id); main.dataset.view = v; leave = view.mount?.(main.firstElementChild.parentElement, id) || null;
  document.title = v === 'home' ? view.title : (typeof view.title === 'function' ? view.title(id) : view.title) + ' · Keel';
  const tab = { q: 'questions', chapter: 'workbook' }[v] || v; $$('.bar nav a').forEach(a => a.getAttribute('href') === '#' + tab ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  if (!again) { scrollTo({ top: back && spot[h] || 0, behavior: 'instant' }); if (was !== null) main.focus({ preventScroll: true }); } was = h; };
addEventListener('popstate', () => { K.popped = true; }); addEventListener('hashchange', () => K.go());
document.addEventListener('click', e => { if (e.target.closest?.('a[href^="#"]')) K.link1 = performance.now(); }, true);
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
K.go();
}
