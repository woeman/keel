import pandas as pd, numpy as np
d = pd.read_csv('census_ced_long.csv', dtype={'code': str}); d['name'] = d.name.str.upper().str.strip()
d['name'] = d.name.replace({'LATROBE': 'LA TROBE'})
w = pd.read_csv('crosswalk.csv'); cd = pd.read_csv('cd2006_dots.csv')
num = [c for c in d.columns if c.split('_')[0] in ('y12', 'ns', 'pop', 'age', 'mine', 'emp', 'uni', 'tafe')]
out = [d[d.year == 2006].rename(columns={'name': 'ced07'})[['ced07', 'year', 'sex'] + num]]
for y in (2011, 2016, 2021):
    a = d[d.year == y]; b = w[w.year == y]
    print(y, 'names in census not in map:', set(a.name) - set(b.src), 'and back:', set(b.src) - set(a.name))
    m = b.merge(a, left_on='src', right_on='name', suffixes=('', '_c'))
    m[num] = m[num].multiply(m.w, axis=0)
    g = m.groupby(['ced07', 'sex'])[num].sum().reset_index(); g['year'] = y; out.append(g)
print('2006 names not in map', set(out[0].ced07) - set(cd.ced07))
p = pd.concat(out, ignore_index=True)
for a in ('15_19', '20_24', '25_34', '35_44', '45_54'): p['Y12_' + a] = 100 * p['y12_' + a] / (p['pop_' + a] - p['ns_' + a])
yp = p.age_15_19 + p.age_20_24
p['UNI'] = 100 * p.uni_ft_15_24 / yp; p['TAFE'] = 100 * p.tafe_ft_15_24 / yp; p['STUDY'] = p.UNI + p.TAFE; p['TAFEPT'] = 100 * p.tafe_pt_15_24 / yp
p['MINEYOUNG'] = 100 * (p.mine_15_19 + p.mine_20_24) / (p.emp_15_19 + p.emp_20_24)
t = p.groupby(['ced07', 'year'])[['mine_all', 'emp_all']].sum(); s = (100 * t.mine_all / t.emp_all).rename('mshare').reset_index(); p = p.merge(s)
base = p[p.year == 2006].groupby('ced07').mshare.first().rename('mine06'); p = p.merge(base, on='ced07')
r = cd.assign(reg=(cd.ra != 'Major Cities of Australia') * cd.Population, sx=cd.lon * cd.Population, sy=cd.lat * cd.Population).groupby('ced07')[['reg', 'Population', 'sx', 'sy']].sum()
p = p.merge(pd.DataFrame(dict(regshare=r.reg / r.Population, lon=r.sx / r.Population, lat=r.sy / r.Population)).reset_index())
p['state'] = p.ced07.map(cd.groupby('ced07').state.agg(lambda x: x.mode()[0]))
p.to_csv('panel.csv', index=False)
q = p[(p.sex == 'M')].pivot(index='ced07', columns='year', values=['Y12_20_24', 'mshare', 'UNI', 'MINEYOUNG']).round(1)
q['m'] = base; print(q.sort_values('m', ascending=False).head(22).drop(columns='m').to_string())
print((p.regshare > .5).sum() / 8)
