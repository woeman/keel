// The orb on the title page. The drawing engine is Gaffa's own (orb-engine.js), used here in its glass look.
{
const K = window.Keel, { $ } = K;
K.orb = onSpin => {
  const art = window.NhuumArt, calm = K.calm(), box = document.createElement('div'); box.className = 'fig';
  box.innerHTML = '<canvas aria-hidden="true"></canvas><button type="button" class="grip" aria-label="The orb. Press it, or flick it, for a random question"></button>';
  K.rig?.(box); const canvas = $('canvas', box), grip = $('.grip', box), wash = K.$('.wash'), r = Math.random;
  const world = { seed: Math.floor(r() * 1e9), count: 12, weights: [3, 3, 3, 3], dominant: 0, flow: .6, pace: .5, undo: .1, notes: .2, help: 0, night: .3, challenge: .4, trace: Array.from({ length: 12 }, r), etch: Array.from({ length: 60 }, () => r() * .6), weather: Math.floor(r() * 4), intensity: .5 + r() * .24, wind: r() * 1.7 - .85 };
  const ctx = art && canvas.getContext('2d');
  if (!ctx) { grip.onclick = onSpin; return { el: box, spin: onSpin, stop() {} }; }
  let turn = r() * 6.28, pitch = .12, force = 0, vel = 0, active = -1, x = 0, y = 0, dx = 0, dy = 0, stamp = 0, last = 0, t = r() * 20, raf = 0, timer = 0, seen = true, lit = false, wait = 0, moved = 0, lifted = 0, over = false;
  const wake = () => { if (!raf && seen && !over && !document.hidden) { clearTimeout(timer); raf = requestAnimationFrame(draw); } };
  function draw(at) {
    raf = 0; if (!canvas.isConnected) { if (lit) wash.style.opacity = 0; return; }
    const dt = last ? Math.min(.15, (at - last) / 1000) : 0; last = at; t += dt;
    const w = canvas.clientWidth, hh = canvas.clientHeight; if (!w) { timer = setTimeout(wake, 200); return; }
    const k = Math.min(devicePixelRatio || 1, 2, 960 / w); if (canvas.width !== Math.round(w * k)) { canvas.width = Math.round(w * k); canvas.height = Math.round(hh * k); }
    force += ((active === -1 ? 0 : 1) - force) * (1 - Math.exp(-dt * 4.8));
    if (active === -1 && !calm) { turn += dt * (vel + .064); vel *= Math.exp(-dt * 1.38); pitch *= Math.exp(-dt * .44); }
    const strength = calm ? 0 : Math.max(force, Math.min(1, Math.abs(vel) * .29)), tint = strength > .01 ? art.pigments(dx, dy) : undefined;
    if (tint) { const b = grip.getBoundingClientRect(); wash.style.setProperty('--dye', tint.map(v => Math.round(Math.min(255, Math.max(0, 1.5 * v - 115)))).join(' ')); wash.style.setProperty('--light', (b.left + b.width * (.5 + dx / 2)).toFixed() + 'px ' + (b.top + b.height * (.5 + dy / 2)).toFixed() + 'px'); wash.style.opacity = strength.toFixed(3); lit = true; }
    else if (lit) { wash.style.opacity = 0; lit = false; }
    try { art.orb(ctx, { ...world, pageTint: tint, theme: 'glass', frame: 1 / 1.1, t: calm ? 3.2 : t, turn, pitch, force, dx, dy, speed: Math.min(1, Math.abs(vel) / 4), rare: -1, rareProgress: 0, intensity: calm ? .14 : world.intensity }); box.classList.add('on'); } catch { box.classList.remove('on'); return; }
    if (calm) return;
    const fps = active !== -1 || Math.abs(vel) > .23 || force > .05 ? 40 : 16; timer = setTimeout(wake, Math.max(0, 1000 / fps - (performance.now() - at)));
  }
  const touch = e => { const b = grip.getBoundingClientRect(); dx = Math.max(-1, Math.min(1, (e.clientX - b.left) / b.width * 2 - 1)); dy = Math.max(-1, Math.min(1, (e.clientY - b.top) / b.height * 2 - 1)); x = e.clientX; y = e.clientY; stamp = performance.now(); wake(); };
  grip.onpointerdown = e => { if (active !== -1) return; clearTimeout(wait); active = e.pointerId; moved = 0; try { grip.setPointerCapture(active); } catch {} touch(e); vel = 0; };
  grip.onpointermove = e => { if (e.pointerId !== active) return; const ax = e.clientX - x, ay = e.clientY - y; moved += Math.abs(ax) + Math.abs(ay); turn += ax * .016; pitch = Math.max(-1.35, Math.min(1.35, pitch - ay * .012)); vel = .32 * vel + .68 * Math.max(-8, Math.min(8, (Math.abs(ax) > Math.abs(ay) ? ax : ay) * 16 / Math.max(8, performance.now() - stamp))); touch(e); };
  const lift = e => { if (e.pointerId !== active) return; active = -1; lifted = performance.now(); if (performance.now() - stamp > 140) vel *= .15; wake(); if (e.type === 'pointerup' && (moved < 8 || moved > 60 || Math.abs(vel) > 1)) spin(moved < 8 ? 7.5 : 0); };
  grip.onpointerup = grip.onpointercancel = grip.onlostpointercapture = lift;
  grip.onclick = () => { if (performance.now() - lifted > 700) spin(7.5); };
  function spin(push) { if (push) { vel = push; dx = .5 * Math.sign(push); dy = -.4; } wake(); clearTimeout(wait); wait = setTimeout(() => { if (box.isConnected) onSpin(); }, calm ? 60 : 800); }
  let eye, size; if (window.IntersectionObserver) { eye = new IntersectionObserver(a => { seen = a.at(-1).isIntersecting; last = 0; wake(); }); eye.observe(box); size = new ResizeObserver(wake); size.observe(canvas); }
  document.addEventListener('visibilitychange', wake); art.preload('glass').then(wake, wake); wake();
  return { el: box, spin: (way = 1) => spin(7.5 * way), stop() { over = true; clearTimeout(timer); clearTimeout(wait); cancelAnimationFrame(raf); eye?.disconnect(); size?.disconnect(); document.removeEventListener('visibilitychange', wake); wash.style.opacity = 0; } };
};
}
