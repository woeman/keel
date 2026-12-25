// Lets Keel open without a connection once it has been opened with one.
// The network always comes first, so a new version shows the next time Keel is opened. The saved copy is only for when the network fails or is very slow.
// Nothing written in Keel is kept here. That stays in the browser's own storage, and this file never touches it.
'use strict';
const APP = 'keel-app', EXTRA = 'keel-extra', ROOT = self.registration.scope, WAIT = 5000;
// Files the page asks for later: the numbers, the orb's glass and the Python runner. A name that no longer exists is skipped.
const LATER = ['library.json', 'study.json', 'map.json', 'mining.json', 'deposits.json', 'figures.json', 'code.json', 'mining-code.json', 'art/glass.jpg', 'skulpt.min.js', 'skulpt-stdlib.js'].map(f => ROOT + f);
const ask = url => fetch(url, { cache: 'no-cache' }); // check with the server, not with the browser's ten-minute copy
const parts = html => [...new Set([...html.matchAll(/(?:src|href)="(?!https?:|\/\/|#|data:)([^"#]+)"/g)].map(m => new URL(m[1], ROOT).href).filter(u => u.startsWith(ROOT)))];
const saved = new Set(); // windows that were opened from the saved copy

// Save the page and everything it uses as one set. Nothing is written until every file has arrived, so the saved copy never mixes two versions.
async function keep(page) {
  const want = parts(await page.clone().text()); if (!want.some(u => u.endsWith('/start.js'))) return;
  const got = await Promise.all([...want.map(async u => { const r = await ask(u); if (!r.ok) throw new Error(u); return [u, r]; }), ...LATER.map(async u => { const r = await ask(u); return r.ok ? [u, r] : null; })]);
  const c = await caches.open(APP), all = [[ROOT, page], ...got.filter(Boolean)], names = new Set(all.map(a => a[0]));
  await Promise.all(all.map(([u, r]) => c.put(u, r)));
  for (const k of await c.keys()) if (!names.has(k.url)) await c.delete(k);
}
const old = async url => (await caches.open(APP)).match(url);

async function page(e) {
  const copy = await old(ROOT), net = ask(ROOT).then(r => { if (!r.ok) throw new Error(r.status); return r; });
  e.waitUntil(net.then(r => keep(r.clone())).catch(() => {}));
  if (!copy) return net;
  const useCopy = () => { if (e.resultingClientId) saved.add(e.resultingClientId); return copy; };
  return Promise.race([net.then(r => r.clone()), new Promise(r => setTimeout(r, WAIT)).then(useCopy)]).catch(useCopy);
}
// A page that came from the saved copy gets its files from there too. Otherwise the network answers, and the saved file only steps in when the network fails.
async function part(e, url) {
  if (saved.has(e.clientId)) { const c = await old(url); if (c) return c; }
  try { return await ask(url); } catch (x) { const c = await old(url); if (c) return c; throw x; }
}
// Lettering hardly changes: the saved copy at once, and a fresh one for next time.
async function letters(e) {
  const c = await caches.open(EXTRA), copy = await c.match(e.request.url), net = fetch(e.request.url, { mode: 'cors', credentials: 'omit' }).then(r => { if (r.ok) e.waitUntil(c.put(e.request.url, r.clone())); return r; });
  if (!copy) return net; e.waitUntil(net.catch(() => {})); return copy;
}
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(ask(ROOT).then(r => { if (!r.ok) throw new Error(r.status); return keep(r); })); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(a => Promise.all(a.filter(k => k.startsWith('keel-') && k !== APP && k !== EXTRA).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url); if (r.method !== 'GET' || r.headers.has('range')) return;
  if (u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com') return e.respondWith(letters(e));
  if (!u.href.startsWith(ROOT)) return;
  const at = u.href.slice(ROOT.length).replace(/[?#].*$/, '');
  if (r.mode === 'navigate') { if (at === '' || at === 'index.html') e.respondWith(page(e)); return; }
  if (/\.(js|json|css|jpg|png|svg|webmanifest)$/.test(at)) e.respondWith(part(e, ROOT + at));
});
