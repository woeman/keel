// Keeping Keel on a phone or computer, and bringing an installed copy up to date.
{
const K = window.Keel, { $, esc } = K, V = K.views; let ask = null, done = false, opened = Date.now();
const running = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true, ua = navigator.userAgent;
const kind = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'apple' : /Android/.test(ua) ? 'android' : 'computer';
const again = () => { if (main.dataset.view === 'install') K.go(true); }, main = $('#main');
addEventListener('beforeinstallprompt', e => { e.preventDefault(); ask = e; again(); });
addEventListener('appinstalled', () => { ask = null; done = true; again(); });
// Only on Keel's own site: a copy shown inside Claude has no use for it.
if ('serviceWorker' in navigator && isSecureContext && !window.claude) navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).catch(() => {});

const HOW = {
  android: ['On an Android phone', ['Open this page in *Chrome*.', 'Tap the three dots at the top right.', 'Tap *Install and create shortcut*, or *Add to Home screen*, then *Install*.']],
  apple: ['On an iPhone or iPad', ['Open this page in *Safari*.', 'Tap the *Share* button. If you cannot see it, tap the page menu by the address first.', 'Scroll down and tap *Add to Home Screen*.', 'Leave *Open as Web App* on, then tap *Add*.'], 'On an iPhone or iPad the installed Keel keeps its own notes, separate from the ones typed in Safari. Copy anything you want to carry over.'],
  computer: ['On a computer', ['Open this page in *Chrome* or *Edge*.', 'Click the install button at the right of the address bar.', 'Click *Install*.'], 'In Safari on a Mac, open the File menu and choose Add to Dock.']
};
const steps = k => { const [, s, n] = HOW[k]; return `<ol class="outline">${s.map(t => `<li>${esc(t).replace(/\*(.+?)\*/g, '<b>$1</b>')}</li>`).join('')}</ol>${n ? `<p class="small dim">${n}</p>` : ''}`; };
V.install = { title: 'Keel on your phone', html: () => `<div class="page"><div class="appcard"><img src="icons/icon-192.png" width="96" height="96" alt="The Keel icon"><div><h1>${running ? 'You are in the app' : done ? 'Keel is installed' : 'Keel on your phone'}</h1></div></div><div class="read">
  <p class="lede">${running ? 'This is the installed Keel. It brings itself up to date whenever it is opened with a connection.' : done ? 'Look for its icon with your other apps.' : 'It gets its own icon, opens full screen, and still opens without a connection. There is no app store and nothing to pay.'}</p>
  ${running || done ? '' : ask ? '<p style="margin-top:1.6rem"><button class="btn main" id="put">Install Keel</button></p>' : `<h2 style="margin:2rem 0 .8rem">${HOW[kind][0]}</h2>${steps(kind)}`}
  ${running ? '' : `<div class="asks" style="margin-top:2rem">${Object.keys(HOW).filter(k => ask || k !== kind).map(k => `<details><summary>${HOW[k][0]}</summary><div>${steps(k)}</div></details>`).join('')}</div>`}</div></div>`,
  mount(root) { const b = $('#put', root); if (b) b.onclick = async () => { const e = ask; ask = null; e.prompt(); try { done = (await e.userChoice).outcome === 'accepted'; } catch {} again(); }; } };

// An installed Keel can sit open for days. When it is picked up again hours later, open the newest version, but never while someone is reading or writing.
const fresh = () => { if (document.hidden || !navigator.onLine || Date.now() - opened < 3 * 36e5 || !['home', 'questions'].includes(main.dataset.view) || /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName)) return; opened = Date.now(); location.reload(); };
document.addEventListener('visibilitychange', fresh); addEventListener('hashchange', () => setTimeout(fresh));
}
