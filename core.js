// Keel's shared pieces: small helpers, saved writing, and the list of screens.
{
const K = window.Keel = { views: {}, data: {} };
K.$ = (s, r = document) => r.querySelector(s);
K.$$ = (s, r = document) => [...r.querySelectorAll(s)];
const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
K.esc = s => String(s ?? '').replace(/[&<>"']/g, c => map[c]);
// Straight quotes to printed ones, then escape.
K.t = s => K.esc(String(s ?? '').replace(/(^|[\s(\[“])'/g, '$1‘').replace(/'/g, '’').replace(/(^|[\s(\[‘])"/g, '$1“').replace(/"/g, '”').replace(/ - /g, ' – '));
K.link = (u, label) => /^https:\/\//.test(u || '') ? `<a href="${K.esc(u)}" target="_blank" rel="noopener">${label}</a>` : label;
// A colour or font from the style sheet, for things drawn on a canvas.
K.tok = n => getComputedStyle(document.documentElement).getPropertyValue('--' + n).trim();
K.calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
K.signed = (v, d = 2) => (v < 0 ? '−' : '+') + Math.abs(v).toFixed(d);
K.byId = Object.fromEntries(QUESTIONS.map(q => [q.id, q]));
K.fam = Object.fromEntries(FAMILIES.map(f => [f.id, f]));
K.status = { worked: 'Worked on real data', figures: 'First chart drawn', plan: 'Planned' };
K.by = { W: 'Will’s idea', G: 'Grew from Will’s idea', T: 'Came up in conversation' };
K.level = ['', 'Good first project', 'Take it early', 'Take it midway', 'Leave it for later', 'Hardest, leave it for last'];
K.pill = q => `<span class="pill ${q.status}">${K.status[q.status]}</span>`;
const jar = {};
K.load = name => jar[name] ||= fetch(name).then(r => { if (!r.ok) throw Error(name + ' ' + r.status); return r.json(); }).catch(e => { delete jar[name]; throw e; });

// ---- saved writing. Kept in this browser. The store below is only there when the page runs inside Claude.
const PRE = 'keel:'; let col = null, ready = false; const timers = {}, seen = {};
const read = k => { try { return JSON.parse(localStorage.getItem(PRE + k)) || seen[k] || null; } catch { return seen[k] || null; } };
const keep = (k, v) => { seen[k] = v; try { localStorage.setItem(PRE + k, JSON.stringify(v)); return true; } catch { return false; } };
K.get = k => read(k)?.text ?? '';
K.set = (k, text) => { const v = { text, at: Date.now() }; keep(k, v); push(k); document.dispatchEvent(new CustomEvent('keel:saved', { detail: k })); };
function push(k, wait = 900) {
  clearTimeout(timers[k]); if (!ready) return;
  timers[k] = setTimeout(async () => { const v = read(k); if (!v) return; try { await col.doc(k).set({ text: v.text, at: v.at }); K.where = 'both'; } catch { K.where = 'device'; } tell(k); }, wait);
}
const tell = k => K.$$(`[data-for="${k}"]`).forEach(e => { e.textContent = K.get(k) ? (K.where === 'both' ? 'Saved to your account.' : 'Saved on this device.') : ''; });
K.where = 'device';
if (window.claude?.use) window.claude.use('db').then(db => {
  if (!db) return; col = db.collection('writing');
  col.onSnapshot(s => {
    const far = {}; s.docs.forEach(d => { const v = d.data(); if (typeof v?.text === 'string') far[d.id] = v; });
    for (const [k, v] of Object.entries(far)) { const mine = read(k); if (!mine || v.at > mine.at) { keep(k, { text: v.text, at: v.at }); K.$$(`[data-keep="${k}"]`).forEach(f => { if (f !== document.activeElement) f.value = v.text; }); document.dispatchEvent(new CustomEvent('keel:saved', { detail: k })); } }
    if (!ready && !s.metadata?.fromCache) { ready = true; K.where = 'both'; try { for (let i = 0; i < localStorage.length; i++) { const n = localStorage.key(i); if (!n?.startsWith(PRE)) continue; const k = n.slice(PRE.length), v = read(k); if (v?.at && (!far[k] || v.at > far[k].at)) push(k, 200 + i * 60); } } catch {} }
  }, () => { ready = false; K.where = 'device'; });
}).catch(() => {});
// A writing box: <textarea data-keep="key">. One listener serves them all.
document.addEventListener('input', e => { const k = e.target.dataset?.keep; if (k) { K.set(k, e.target.value); tell(k); } });
K.box = (k, label, hint = '', extra = '') => `<label><span class="small soft">${K.esc(label)}</span><textarea data-keep="${k}" placeholder="${K.esc(hint)}" ${extra}>${K.esc(K.get(k))}</textarea></label><p class="saved" data-for="${k}" role="status">${K.get(k) ? 'Saved.' : ''}</p>`;
K.words = s => (s.trim().match(/\S+/g) || []).length;

// Handing over a file needs the reader's own press. Inside Claude it goes through Claude, and anywhere else it is an ordinary browser download.
// The link to the file is let go after a minute, not at once, because phones can still be reading it.
const plain = { save: async ({ filename, data }) => { const a = document.createElement('a'), url = URL.createObjectURL(data); a.href = url; a.download = filename; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 60000); } };
K.downloads = window.claude?.use ? window.claude.use('downloads').catch(() => null) : Promise.resolve(plain);
K.copy = async (text, note) => { try { await navigator.clipboard.writeText(text); note.textContent = 'Copied.'; } catch { note.textContent = 'This browser did not allow the copy. Select the text and copy it by hand.'; } };

// ---- tooltip
const tip = K.$('.tip');
K.tip = (html, x, y) => { if (!html) { tip.hidden = true; return; } tip.innerHTML = html; tip.hidden = false; const b = tip.getBoundingClientRect(); tip.style.left = Math.max(8, Math.min(innerWidth - b.width - 8, x + 14)) + 'px'; tip.style.top = (y - b.height - 14 < 8 ? y + 22 : y - b.height - 14) + 'px'; };
document.addEventListener('scroll', () => K.tip(), { passive: true });
}
