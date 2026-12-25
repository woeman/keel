"""Write the numbers the page shows. Nothing on the page is typed by hand: it all comes from here."""
import importlib, json, sys, numpy as np, pandas as pd, base64, warnings; warnings.filterwarnings('ignore')
import rdata, shapely
from shapely import Polygon, union_all
m = importlib.import_module('04_did'); did, build = m.did, m.build; Y = m.Y; OUT = sys.argv[2] + '/'
g = build(); R = g[g.reg > .5].copy(); P = R[R.sex == 'P']; yrs = [2006, 2011, 2016, 2021]
def title(s): return ' + '.join(w.title().replace("'C", "'C") for w in s.split(' + ')).replace("O'connor", "O'Connor").replace('Mcmillan', 'McMillan').replace('Mcewen', 'McEwen').replace('Mcpherson','McPherson')
ab = {'New South Wales': 'NSW', 'Victoria': 'Vic', 'Queensland': 'Qld', 'South Australia': 'SA', 'Western Australia': 'WA', 'Tasmania': 'Tas', 'Northern Territory': 'NT'}
pl = []
for u, d in P.groupby('unit'):
    d = d.set_index('year'); s = {k: R[(R.unit == u) & (R.sex == k)].set_index('year') for k in 'MF'}; yo = d.age_15_19 + d.age_20_24
    pl.append(dict(n=title(u), s=ab[d.state.iloc[0]], x=round(d.lon[2006], 2), y=round(d.lat[2006], 2), m=[round(d.mshare[t], 2) for t in yrs], y12=[round(d.Y12_20_24[t], 1) for t in yrs], y12m=[round(s['M'].Y12_20_24[t], 1) for t in yrs], y12f=[round(s['F'].Y12_20_24[t], 1) for t in yrs],
      st=[round(d.STUDY[t], 2) for t in yrs], ft=[int(round((d.uni_ft_15_24 + d.tafe_ft_15_24)[t])) for t in yrs], yo=[int(round(yo[t])) for t in yrs], w=[int(round(d.pop_20_24[t])) for t in yrs]))
pl.sort(key=lambda p: -p['m'][0])
def est(d, o, wt='pop_20_24', **k): b, se = did(d, o, wt, **k); return [[round(float(i), 3), round(float(s), 3)] for i, s in zip(b, se)]
res = {o + s: est(R[R.sex == s], o) for o in ('Y12_20_24', 'STUDY', 'MINEYOUNG') for s in 'PMF'}
P = P.copy(); b = P[P.year == 2006].set_index('unit'); P['FIXED'] = 100 * (P.uni_ft_15_24 + P.tafe_ft_15_24) / P.unit.map(b.age_15_19 + b.age_20_24); P['w06'] = P.unit.map(b.pop_20_24); res['FIXED'] = est(P, 'FIXED', 'w06'); res['LOGPOP'] = est(P, 'LOGPOP')
# the mistake kept as a lesson: from 2011 the schooling table's 15-19 column leaves out people still at school
P['BROKEN'] = 100 * (P.uni_ft_15_24 + P.tafe_ft_15_24) / (P.pop_15_19 + P.pop_20_24); res['BROKEN'] = est(P, 'BROKEN')
z = lambda y, c: int(round(P[(P.unit == 'HUNTER') & (P.year == y)][c].iloc[0])); lesson = dict(wrong=[z(y, 'pop_15_19') + z(y, 'pop_20_24') for y in (2006, 2011)], right=[z(y, 'age_15_19') + z(y, 'age_20_24') for y in (2006, 2011)])
pt = m.permute(P, 'STUDY'); py = m.permute(P, 'Y12_20_24'); res['shuffle'] = dict(study=round(float(pt[0]), 3), y12=round(float(py[0]), 3))
P['one'] = 1.0; ck = [['Main result', P, 'pop_20_24']] + [['Every place counts the same', P, 'one']] + [['Without ' + title(u), P[P.unit != u], 'pop_20_24'] for u in P[P.year == 2006].sort_values('mine06', ascending=False).unit[:6]]
g2 = build(merge=False); ck.append(["Kalgoorlie and O'Connor kept apart", g2[(g2.reg > .5) & (g2.sex == 'P')], 'pop_20_24'])
checks = [dict(n=n, y=est(d, 'Y12_20_24', w)[0], s=est(d, 'STUDY', w)[0]) for n, d, w in ck]
P['yr'] = P.year.astype(str); checks.append(dict(n='States not compared like with like', y=est(P, 'Y12_20_24', fe='yr')[0], s=est(P, 'STUDY', fe='yr')[0]))
P['grp'] = P.mine06 >= 5; a = P.groupby(['grp', 'year']).apply(lambda x: pd.Series(dict(y12=100 * x.y12_20_24.sum() / (x.pop_20_24 - x.ns_20_24).sum(), study=100 * (x.uni_ft_15_24 + x.tafe_ft_15_24).sum() / (x.age_15_19 + x.age_20_24).sum())))
avg = {k: [[round(a.loc[(q, t), k], 1) for t in yrs] for q in (True, False)] for k in ('y12', 'study')}
json.dump(dict(years=yrs, places=pl, res=res, checks=checks, avg=avg, lesson=lesson, before=json.load(open('before.json'))), open(OUT + 'study.json', 'w'), separators=(',', ':'), ensure_ascii=False)
# ---- map: coastline, settlement dots, towns
Rr = sys.argv[1] + '/'; o = rdata.read_rda(f'{Rr}extra-data/sF_07.rda')['sF_07']; ps = []
for p in o.polygons:
    for q in p.Polygons: ps.append(shapely.make_valid(Polygon(np.asarray(q.coords))).buffer(.02))
land = union_all(ps).simplify(.06); rings = [np.round(np.asarray(z.exterior.coords), 2).tolist() for z in sorted(land.geoms, key=lambda z: -z.area) if z.area > .05 and z.centroid.x < 155 and z.centroid.x > 112]
c = pd.read_csv('cd2006_dots.csv'); c['gx'] = (c.lon / .05).round().astype(int); c['gy'] = (c.lat / .05).round().astype(int); h = c.groupby(['gx', 'gy']).agg(lon=('lon', 'mean'), lat=('lat', 'mean'), pop=('Population', 'sum')).reset_index()
dots = [[round(a, 2), round(b, 2), min(9, int(np.log10(max(p, 10)) * 2))] for a, b, p in zip(h.lon, h.lat, h['pop'])]
t = pd.read_csv('towns.csv'); sh = [f'share{y}' for y in (2001, 2006, 2011, 2016)]; t = t[t[sh].notna().all(axis=1) & (t[sh].max(axis=1) >= 12)].sort_values('share2011')
tw = [dict(n=r.town.replace(' (L)', ''), s=ab.get(r.state, r.state), x=round(r.lon, 2), y=round(r.lat, 2), v=[round(r[k], 1) for k in sh], p=[int(r[f'pop{y}']) for y in (2001, 2006, 2011, 2016)]) for _, r in t.iterrows()]
json.dump(dict(rings=rings, dots=dots, towns=tw), open(OUT + 'map.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print(len(pl), len(rings), sum(map(len, rings)), len(dots), len(tw)); print(json.dumps(res)); print(checks[:3], avg)
