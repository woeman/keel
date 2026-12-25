// The drawing behind the orb on the title page.
{
const K = window.Keel;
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
const drawing = `<defs><linearGradient id="brass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9cf8d"/><stop offset=".3" stop-color="#9a7327"/><stop offset=".55" stop-color="#e3c47a"/><stop offset=".8" stop-color="#7a5817"/><stop offset="1" stop-color="#c9a350"/></linearGradient></defs>${bodyPlan()}<circle class="gap" r="1.13"/><circle r="1.045" fill="none" stroke="url(#brass)" stroke-width=".07"/><circle class="thin" r="1.083"/><circle class="thin" r="1.008"/>`;
K.hull = box => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '-2 -2 4 4'); s.setAttribute('class', 'rig'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = drawing; box.prepend(s); };
}
