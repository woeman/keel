// The drawing that sits behind the orb in each look, and the signal flags.
{
const K = window.Keel, look = document.documentElement.dataset.look; K.look = look;
const f2 = v => +v.toFixed(3);
// A ship's body plan: the hull's cross-sections seen end on, aft half on the left, forward half on the right. One unit is the orb's radius.
const bodyPlan = () => {
  const B = 1.52, keel = 1.6, top = -1.22, n = 48;
  // Each station: breadth, how sharp the section is (0 full, 1 a V), and how much higher its deck sits.
  const fwd = [[1, 0, 0], [.985, .16, .02], [.95, .34, .05], [.87, .54, .1], [.72, .76, .17], [.5, 1, .25]], aft = [[1, 0, 0], [.975, .24, .01], [.93, .46, .03], [.86, .66, .06], [.77, .84, .1], [.66, 1, .15]];
  const half = (z, [w, v], bow) => B * w * ((1 - (1 - z) ** (4.6 - 2.3 * v)) ** (.52 + v * (bow ? .75 : 1.5)) * (1 - .1 * v) + .1 * v * z ** 3);
  const line = (s, side) => { let d = ''; const t = top - s[2]; for (let i = 0; i <= n; i++) { const z = (i / n) ** 2.4; d += (i ? 'L' : 'M') + f2(side * (.05 + half(z, s, side > 0))) + ' ' + f2(keel + (t - keel) * z); } return d; };
  const end = (s, side) => [side * (.05 + half(1, s, side > 0)), top - s[2]];
  const deck = side => 'M' + (side > 0 ? fwd : aft).map(s => end(s, side).map(f2).join(' ')).join('L') + `L0 ${f2(top - (side > 0 ? .33 : .21))}`;
  const wl = [.14, .3, .46, .62, .78].map(z => { const y = f2(keel + (top - keel) * z); return `<line class="wl" x1="-1.68" x2="1.68" y1="${y}" y2="${y}"/>`; }).join('');
  const but = [-1.05, -.52, .52, 1.05].map(x => `<line class="wl" x1="${x}" x2="${x}" y1="-1.42" y2="${keel + .06}"/>`).join('');
  const mid = line(fwd[0], 1) + 'L' + end(aft[0], -1).map(f2).join(' ') + line(aft[0], -1).split('L').reverse().slice(0, -1).map(p => 'L' + p).join('') + 'Z';
  return `<path class="wash1" d="${mid}"/>${wl}${but}<line class="cl" x1="0" x2="0" y1="-1.66" y2="1.95"/>${fwd.map((s, i) => `<path class="st${i ? '' : ' mid'}" d="${line(s, 1)}"/>`).join('')}${aft.map((s, i) => `<path class="st${i ? '' : ' mid'}" d="${line(s, -1)}"/>`).join('')}<path class="deck" d="${deck(1)}"/><path class="deck" d="${deck(-1)}"/><rect class="oak" x="-.075" y="${keel - .02}" width=".15" height=".24"/><path class="grain" d="M-.075 ${keel + .05}L.075 ${keel - .01}M-.075 ${keel + .12}L.075 ${keel + .06}M-.075 ${keel + .19}L.075 ${keel + .13}"/>${fwd.slice(2).map((s, i) => { const [x, y] = end(s, 1); return `<text x="${f2(x + .03)}" y="${f2(y - .05)}">${i + 1}</text>`; }).join('')}${aft.slice(2).map((s, i) => { const [x, y] = end(s, -1); return `<text x="${f2(x - .03)}" y="${f2(y - .05)}" text-anchor="end">${8 - i}</text>`; }).join('')}`;
};
const ticks = (r, a, b, n, big) => Array.from({ length: n }, (_, i) => { const t = i / n * Math.PI * 2, q = i % big ? a : b; return `M${f2(Math.sin(t) * r)} ${f2(-Math.cos(t) * r)}L${f2(Math.sin(t) * (r + q))} ${f2(-Math.cos(t) * (r + q))}`; }).join('');
const RIG = {
  plan: () => `<defs><linearGradient id="brass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9cf8d"/><stop offset=".3" stop-color="#9a7327"/><stop offset=".55" stop-color="#e3c47a"/><stop offset=".8" stop-color="#7a5817"/><stop offset="1" stop-color="#c9a350"/></linearGradient></defs>${bodyPlan()}<circle class="gap" r="1.13"/><circle r="1.045" fill="none" stroke="url(#brass)" stroke-width=".07"/><circle class="thin" r="1.083"/><circle class="thin" r="1.008"/>`,
  flag: () => '<circle r="1.05" fill="#fff"/><circle r="1.05" fill="none" stroke="#0d1017" stroke-width=".022"/>',
  dock: () => `<path d="M-1.6 0H-1.1M1.1 0H1.6" stroke="#fbf3ea" stroke-width=".11"/><circle r="1.1" fill="none" stroke="#fbf3ea" stroke-width=".13"/><text class="reg" x="-1.38" y="-.14" text-anchor="middle">K</text><text class="reg" x="1.38" y="-.14" text-anchor="middle">L</text>`
};
if (look) K.rig = box => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '-2 -2 4 4'); s.setAttribute('class', 'rig'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = RIG[look](); box.prepend(s); };

if (look === 'dock') K.trim = root => { const d = document.createElement('div'); d.className = 'draught'; d.setAttribute('aria-hidden', 'true'); d.innerHTML = ['6M', 8, 6, 4, 2, '5M'].map(v => `<span>${v}</span>`).join(''); K.$('.home', root).append(d); };

// International signal flags. The four in the corner spell Keel; each family of questions flies the flag of its own initial.
const Y = '#ffd100', U = '#0a3f9e', R = '#cf1f2b', B = '#0d1017', W = '#fff', r = (x, y, w, h, c) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`, bg = c => r(0, 0, 12, 10, c);
const FLAG = {
  K: bg(U) + r(0, 0, 6, 10, Y), E: bg(U) + r(0, 5, 12, 5, R), L: bg(Y) + r(6, 0, 6, 5, B) + r(0, 5, 6, 5, B),
  human: bg(W) + r(3.6, 3, 4.8, 4, U), power: bg(U) + '<path d="M0 0L12 10M12 0L0 10" stroke="#fff" stroke-width="2"/>', credit: bg(U) + r(0, 2, 12, 6, W) + r(0, 4, 12, 2, R), place: bg(R) + r(0, 0, 6, 10, W), risk: bg(Y) + '<circle cx="6" cy="5" r="2.6" fill="#0d1017"/>',
  markets: bg(W) + '<path d="M6 0L12 5L6 10L0 5Z" fill="#cf1f2b"/>', name: bg(R) + r(4.8, 0, 2.4, 10, Y) + r(0, 3.8, 12, 2.4, Y), money: bg(R) + '<path d="M0 0V10H12Z" fill="#ffd100"/>', italy: '<path d="M0 0H6V10H0Z" fill="#fff"/><path d="M6 0H12L9.4 5L12 10H6Z" fill="#0a3f9e"/>', nerve: bg(U) + r(4, 3.2, 4, 3.6, W)
};
if (look === 'flag') {
  K.flag = k => `<svg class="flag" viewBox="-.25 -.25 12.5 10.5" aria-hidden="true">${FLAG[k]}${k === 'italy' ? '<path d="M0 0H12L9.4 5L12 10H0Z" fill="none" stroke="#0d1017" stroke-width=".5"/>' : '<rect width="12" height="10" fill="none" stroke="#0d1017" stroke-width=".5"/>'}</svg>`;
  K.$('.mark').innerHTML = `<span class="hoist">${['K', 'E', 'E', 'L'].map(K.flag).join('')}</span><span>Keel</span>`;
}
}
