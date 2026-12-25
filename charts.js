// Charts, drawn at the width they are given so the words never shrink.
{
const K = window.Keel, C = K.chart = {}, { esc } = K;
const nice = (lo, hi, n = 4) => { const s = (hi - lo) / n, p = 10 ** Math.floor(Math.log10(s)), k = [1, 2, 2.5, 5, 10].find(m => m * p >= s) * p, out = []; for (let v = Math.ceil(lo / k - 1e-9) * k; v <= hi + 1e-9; v += k) out.push(+v.toFixed(8)); return out; };
const num = v => (v < 0 ? '−' : '') + (Math.abs(v) >= 1000 ? Math.abs(Math.round(v)).toLocaleString('en-AU') : String(+Math.abs(v).toFixed(2)));
C.num = num;
// frame(o): title, sub, legend [[name, colour]], note, table {head, rows}, and draw(width) => svg inside. Returns the figure.
C.frame = o => {
  const f = document.createElement('figure'); f.className = 'chart';
  f.innerHTML = `${o.title ? `<p class="charttitle">${esc(o.title)}</p>` : ''}${o.sub ? `<p class="chartsub">${esc(o.sub)}</p>` : ''}${o.legend ? `<ul class="legend">${o.legend.map(([n, c]) => `<li><i style="background:${c}"></i>${esc(n)}</li>`).join('')}</ul>` : ''}<div class="plot"></div>${o.note ? `<figcaption>${o.html ? o.note : esc(o.note)}</figcaption>` : ''}${o.table ? `<details><summary>Show the numbers</summary><div class="scroll"><table><thead><tr>${o.table.head.map((h, i) => `<th class="${i ? 'n' : ''}" scope="col">${esc(h)}</th>`).join('')}</tr></thead><tbody>${o.table.rows.map(r => `<tr>${r.map((c, i) => `<td class="${i ? 'n' : ''}">${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details>` : ''}`;
  const plot = f.querySelector('.plot'); let w0 = 0;
  const draw = force => { const w = Math.round(plot.clientWidth || K.testWidth || 0); if (!w || (w === w0 && !force)) return; w0 = w; const r = o.draw(w); plot.innerHTML = `<svg width="${w}" height="${r.h}" viewBox="0 0 ${w} ${r.h}" role="img" aria-label="${esc(o.label || o.title || '')}">${r.svg}</svg>`; r.after?.(plot.firstChild, w); };
  f.redraw = () => draw(true); if (window.ResizeObserver) new ResizeObserver(() => draw()).observe(plot); queueMicrotask(draw); return f;
};
const hover = (svg, pick) => { const at = e => { const b = svg.getBoundingClientRect(), r = pick(e.clientX - b.left, e.clientY - b.top); K.tip(r, e.clientX, e.clientY); }; svg.addEventListener('pointermove', at); svg.addEventListener('pointerdown', at); svg.addEventListener('pointerleave', () => { pick(-1e4, -1e4); K.tip(); }); };

// lines: series [{n, c, p:[[x, y]], gap}], x ticks [[value, label]]
C.lines = o => C.frame({ ...o, draw(w) {
  const h = o.h || Math.max(230, Math.min(340, w * .5)), all = o.series.flatMap(s => s.p), xs = all.map(p => p[0]), ys = all.map(p => p[1]);
  const y0 = o.y?.[0] ?? Math.min(0, ...ys), y1 = o.y?.[1] ?? Math.max(...ys) * 1.06, x0 = Math.min(...xs), x1 = Math.max(...xs), R = o.endRoom ?? 64, L = 42, T = 16 + (o.marks?.length || 0) * 18, B = 30;
  const X = v => L + (v - x0) / (x1 - x0) * (w - L - R), Y = v => T + (o.flip ? v - y0 : y1 - v) / (y1 - y0) * (h - T - B), ty = o.yt || nice(y0, y1);
  let s = ty.map(v => `<line x1="${L}" x2="${w - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="rgb(var(--tint)/${v === 0 ? .34 : .13})"/><text class="t" x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${num(v)}${o.unit || ''}</text>`).join('');
  s += o.xt.filter((t, i) => w > 480 || o.xt.length < 6 || i % 2 === 0).map(([v, n]) => `<text class="t" x="${X(v)}" y="${h - 6}" text-anchor="middle">${esc(n)}</text>`).join('');
  s += (o.marks || []).map((m, i) => `<line x1="${X(m[0])}" x2="${X(m[0])}" y1="${2 + i * 18}" y2="${h - B}" stroke="${m[2] || 'var(--dim)'}" stroke-dasharray="3 4"/><text x="${X(m[0]) + (m[3] ? -6 : 6)}" y="${12 + i * 18}" ${m[3] ? 'text-anchor="end"' : ''}>${esc(m[1])}</text>`).join('');
  o.series.forEach(q => { let d = '', last = null; q.p.forEach(p => { d += (last !== null && q.gap && p[0] - last > q.gap ? 'M' : d ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); last = p[0]; }); s += `<path d="${d}" fill="none" stroke="${q.c}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>`; if (q.dots !== false) s += q.p.map(p => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4" fill="${q.c}" stroke="var(--sea)" stroke-width="2"/>`).join(''); });
  if (R > 40) { const e = o.series.map(q => ({ q, y: Y(q.p.at(-1)[1]) })).sort((a, b) => a.y - b.y); e.forEach((k, i) => { if (i && k.y - e[i - 1].y < 16) k.y = e[i - 1].y + 16; }); s += e.map(k => `<text class="v" x="${X(k.q.p.at(-1)[0]) + 9}" y="${k.y + 4}">${esc(o.end ? o.end(k.q) : num(k.q.p.at(-1)[1]) + (o.unit || ''))}</text>`).join(''); }
  s += '<line class="x" y1="' + T + '" y2="' + (h - B) + '" stroke="var(--ink)" stroke-opacity=".5" visibility="hidden"/>';
  return { h, svg: s, after(svg) { const cur = svg.querySelector('.x'), xv = [...new Set(xs)].sort((a, b) => a - b); hover(svg, px => { if (px < 0) { cur.setAttribute('visibility', 'hidden'); return; } const v = xv.reduce((a, b) => Math.abs(X(b) - px) < Math.abs(X(a) - px) ? b : a); cur.setAttribute('x1', X(v)); cur.setAttribute('x2', X(v)); cur.setAttribute('visibility', 'visible'); return `<b>${esc(o.xf ? o.xf(v) : v)}</b><br>` + o.series.map(q => { const p = q.p.find(p => p[0] === v); return p && `${esc(q.n)}: ${esc(o.yf ? o.yf(p[1]) : num(p[1]) + (o.unit || ''))}`; }).filter(Boolean).join('<br>'); }); } };
} });

// bars: rows [[name, value, colour, label]], horizontal, with the name above the bar when there is little room
C.bars = o => C.frame({ ...o, draw(w) {
  const lo = Math.min(0, ...o.rows.map(r => r[1])), hi = Math.max(0, ...o.rows.map(r => r[1])), side = w > 560 && !o.stack, L = side ? (o.nameW || 210) : 0, R = o.valW || 74, LL = lo < 0 ? 52 : 0, step = side ? 32 : 46, h = o.rows.length * step + 4;
  const X = v => L + LL + (v - lo) / (hi - lo) * (w - L - R - LL);
  return { h, svg: o.rows.map((r, i) => { const y = i * step + (side ? 7 : 22), a = Math.min(X(0), X(r[1])), b = Math.max(X(0), X(r[1])), bw = Math.max(1.5, b - a), c = r[2] || 'var(--rest)', k = Math.min(4, bw), neg = r[1] < 0;
    const d = neg ? `M${b} ${y}H${a + k}q${-k} 0 ${-k} ${k}v${16 - 2 * k}q0 ${k} ${k} ${k}H${b}z` : `M${a} ${y}H${a + bw - k}q${k} 0 ${k} ${k}v${16 - 2 * k}q0 ${k} ${-k} ${k}H${a}z`;
    return `<text class="b" x="0" y="${side ? y + 13 : y - 7}">${esc(r[0])}</text><path d="${d}" style="fill:${c}"/><text class="v" x="${neg ? a - 7 : b + 8}" y="${y + 13}" text-anchor="${neg ? 'end' : 'start'}">${esc(r[3] ?? num(r[1]) + (o.unit || ''))}</text>`; }).join('') + `<line x1="${X(0)}" x2="${X(0)}" y1="0" y2="${h}" stroke="rgb(var(--tint)/.34)"/>` };
} });

// pairs: rows [[name, from, to]] as two dots joined by a line
C.pairs = o => C.frame({ ...o, draw(w) {
  const v = o.rows.flatMap(r => [r[1], r[2]]), lo = o.lo ?? Math.min(...v), hi = Math.max(...v), side = w > 600, L = side ? (o.nameW || 250) : 0, step = side ? 31 : 48, T = 24, h = T + o.rows.length * step, X = x => L + 10 + (x - lo) / (hi - lo) * (w - L - 22);
  const tk = nice(lo, hi, w < 420 ? 3 : 4);
  return { h, svg: tk.map(t => `<line x1="${X(t)}" x2="${X(t)}" y1="${T - 6}" y2="${h}" stroke="rgb(var(--tint)/.12)"/><text class="t" x="${X(t)}" y="11" text-anchor="${t === tk.at(-1) && X(t) > w - 40 ? 'end' : t === tk[0] && !side ? 'start' : 'middle'}">${esc(o.f(t))}</text>`).join('') + o.rows.map((r, i) => { const y = T + i * step + (side ? 13 : 34), same = r[1] === r[2]; return `<text class="b" x="0" y="${side ? y + 5 : y - 14}">${esc(r[0])}</text>${same ? '' : `<line x1="${X(r[1])}" x2="${X(r[2])}" y1="${y}" y2="${y}" stroke="${r[2] > r[1] ? 'var(--mine)' : 'var(--rest)'}" stroke-width="2.5"/>`}<circle cx="${X(r[1])}" cy="${y}" r="5" fill="var(--sea)" stroke="var(--soft)" stroke-width="2"/><circle cx="${X(r[2])}" cy="${y}" r="6" style="fill:${r[2] > r[1] ? 'var(--mine)' : r[2] < r[1] ? 'var(--rest)' : 'var(--soft)'}"/>`; }).join(''),
    after(svg) { hover(svg, (px, py) => { const r = o.rows[Math.floor((py - T) / step)]; return px > 0 && r && `<b>${esc(r[0])}</b><br>${esc(o.f(r[1]))} to ${esc(o.f(r[2]))}`; }); } };
} });

// scatter: pts [{x, y, r, n, hot}], line [slope, intercept]
C.scatter = o => C.frame({ ...o, draw(w) {
  const h = Math.max(290, Math.min(430, w * .62)), L = 44, R = 14, T = 14, B = 44, xs = o.pts.map(p => p.x), ys = o.pts.map(p => p.y), x1 = Math.max(...xs) * 1.05, pad = (Math.max(...ys) - Math.min(...ys)) * .08, y0 = Math.min(...ys, 0) - pad, y1 = Math.max(...ys, 0) + pad;
  const X = v => L + v / x1 * (w - L - R), Y = v => T + (y1 - v) / (y1 - y0) * (h - T - B);
  let s = nice(y0, y1).map(v => `<line x1="${L}" x2="${w - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="rgb(var(--tint)/${v === 0 ? .4 : .12})"/><text class="t" x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${v > 0 ? '+' : ''}${num(v)}</text>`).join('') + nice(0, x1).map(v => `<text class="t" x="${X(v)}" y="${h - 24}" text-anchor="middle">${num(v)}%</text>`).join('') + `<text x="${(L + w - R) / 2}" y="${h - 4}" text-anchor="middle">${esc(o.xn)}</text>`;
  s += o.pts.map(p => `<circle cx="${X(p.x)}" cy="${Y(p.y)}" r="${p.r}" style="fill:${p.hot ? 'var(--mine)' : 'var(--rest)'}" fill-opacity=".85" stroke="var(--sea)" stroke-width="1.5"/>`).join('');
  if (o.name) s += o.pts.filter(o.name).map(p => { const end = X(p.x) > w - 130; return `<text x="${X(p.x) + (end ? -p.r - 5 : p.r + 5)}" y="${Y(p.y) + 4}" text-anchor="${end ? 'end' : 'start'}">${esc(p.n)}</text>`; }).join('');
  return { h, svg: s, after(svg) { hover(svg, (px, py) => { let best, d = 30; o.pts.forEach(p => { const k = Math.hypot(X(p.x) - px, Y(p.y) - py); if (k < d) { d = k; best = p; } }); return best && best.tip; }); } };
} });

// est: rows [{n, b, se, c}] a dot with the range the data allow
C.est = o => C.frame({ ...o, draw(w) {
  const side = w > 560, L = side ? (o.nameW || 210) : 0, step = side ? 36 : 52, T = 22, h = T + o.rows.length * step, a = o.range || [-.6, .6], X = v => L + 12 + (Math.max(a[0], Math.min(a[1], v)) - a[0]) / (a[1] - a[0]) * (w - L - 24);
  return { h, svg: nice(a[0], a[1], 4).map(t => `<line x1="${X(t)}" x2="${X(t)}" y1="${T - 6}" y2="${h}" stroke="rgb(var(--tint)/${Math.abs(t) < 1e-9 ? .5 : .12})"/><text class="t" x="${X(t)}" y="11" text-anchor="middle">${t > 0 ? '+' : ''}${num(t)}</text>`).join('') + o.rows.map((r, i) => { const y = T + i * step + (side ? 16 : 36); return `<text class="b" x="0" y="${side ? y + 5 : y - 13}">${esc(r.n)}</text><line x1="${X(r.b - 1.96 * r.se)}" x2="${X(r.b + 1.96 * r.se)}" y1="${y}" y2="${y}" style="stroke:${r.c}" stroke-width="2.5" stroke-linecap="round"/><circle cx="${X(r.b)}" cy="${y}" r="6" style="fill:${r.c}" stroke="var(--sea)" stroke-width="2"/>`; }).join(''),
    after(svg) { hover(svg, (px, py) => { const r = o.rows[Math.floor((py - T) / step)]; return px > 0 && r && `<b>${esc(r.n)}</b><br>${K.signed(r.b)}, and the data allow anything from ${K.signed(r.b - 1.96 * r.se)} to ${K.signed(r.b + 1.96 * r.se)}`; }); } };
} });
}
