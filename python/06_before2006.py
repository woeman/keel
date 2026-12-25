"""Were mining places already drifting before 2006? The 2001 profiles have no age split for study, so use all full-time
TAFE and university students per 100 people aged 15-24, and Year 12 among everyone 15+, measured the same way in 2001 and 2006."""
import importlib, io, glob, re, sys, warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np, xlrd, rdata, shapely
from shapely import points
R0 = sys.argv[1] + '/'; C = R0 + 'data-raw/census/data/'; m = importlib.import_module('04_did'); num = lambda x: float(x) if isinstance(x, (int, float)) else 0.0
def grab(f, y):
    b = xlrd.open_workbook(f, logfile=io.StringIO()); r = {}
    if y == 2001:
        s = b.sheet_by_name('B 11'); inst = None; r['code'] = re.search(r'CED (\d+)', str(s.cell_value(1, 0))); r['ft'] = 0
        if not r['code']: return None
        r['code'] = r['code'].group(1)
        for i in range(s.nrows):
            l = str(s.cell_value(i, 0)).strip(); inst = 1 if l.startswith(('Technical', 'University')) else 0 if l.startswith('Other:') else inst
            if inst and l.startswith('Full-time'): r['ft'] += num(s.cell_value(i, 3))
        s = b.sheet_by_name('B 12')
        for i in range(s.nrows):
            l = str(s.cell_value(i, 0)).strip()
            for k, t in (('y12', 'Year 12'), ('ns', 'Not stated'), ('all', 'Total')):
                if l.startswith(t): r[k] = num(s.cell_value(i, 3))
        s = b.sheet_by_name('B 25')
        s = b.sheet_by_name('B 03'); r['y'] = sum(num(s.cell_value(i, c + 3)) for i in range(s.nrows) for c in range(0, s.ncols - 3, 1) if re.fullmatch(r'(15-19|20-24)( years)?\s*', str(s.cell_value(i, c)).strip()))
    else:
        s = b.sheet_by_name('B 14'); r['name'] = re.match(r'(.+?)\s*\(CED07', str(s.cell_value(1, 0))).group(1).upper().replace('LATROBE', 'LA TROBE'); r['ft'] = 0; inst = ft = 0
        for i in range(s.nrows):
            l = str(s.cell_value(i, 0)).strip(); inst = 1 if l.startswith(('Technical', 'University')) else 0 if l.startswith('Other type') else inst; ft = 1 if l.startswith('Full-time') else 0 if l.startswith(('Part-time', 'Full/Part')) else ft
            if inst and ft and l.startswith('Aged'): r['ft'] += num(s.cell_value(i, 3))
        s = b.sheet_by_name('B 15'); per = 0
        for i in range(s.nrows):
            v = s.row_values(i); per = 1 if 'PERSONS' in [str(c).strip() for c in v] else per
            if per:
                for k, t in (('y12', 'Year 12'), ('ns', 'Highest year of school not'), ('all', 'Total')):
                    if str(v[0]).strip().startswith(t): r[k] = num(v[10]); r.update(y=num(v[1]) + num(v[2])) if k == 'all' else None
    return r
a = pd.DataFrame([x for f in sorted(glob.glob(C + 'ABS2001/Unzipped/*.xls')) if (x := grab(f, 2001))]); b = pd.DataFrame([grab(f, 2006) for f in sorted(glob.glob(C + 'ABS2006/Unzipped/CED2007/*.xls'))])
n = pd.read_csv(R0 + 'data-raw/supplement/CED_Definitions/CED2001.csv', dtype=str, encoding='latin-1'); a['name'] = a.code.map(dict(zip(n.CED, n.Electorate.str.upper().str.strip()))); a['name'] = a.name.str.replace('Õ', "'"); a = a.dropna(subset=['name'])
sys.argv = ['x', sys.argv[1]]; src = open('02_crosswalk.py').read().split("o = rdata.read_rda(R + 'data-raw")[0]; exec(src)
cd = pd.read_csv('cd2006_dots.csv'); cd['s'], miss = assign('01', points(cd[['lon', 'lat']].values)); print('sent to nearest', miss, 'names unmatched', set(cd.s) - set(a.name), set(a.name) - set(cd.s))
x = cd.groupby(['ced07', 's']).Population.sum().reset_index(); x['w'] = x.Population / x.groupby('s').Population.transform('sum'); x = x.merge(a, left_on='s', right_on='name'); K = ['ft', 'y12', 'ns', 'all', 'y']; x[K] = x[K].multiply(x.w, axis=0)
p = pd.concat([x.groupby('ced07')[K].sum().reset_index().assign(year=2001), b.rename(columns={'name': 'ced07'})[['ced07'] + K].assign(year=2006)])
p['unit'] = p.ced07.replace({'KALGOORLIE': "KALGOORLIE + O'CONNOR", "O'CONNOR": "KALGOORLIE + O'CONNOR"}); p = p.groupby(['unit', 'year'])[K].sum().reset_index()
print(p.groupby('year')[K].sum())
g = m.build(); z = g[(g.year == 2006) & (g.sex == 'P')].set_index('unit'); p = p[p.unit.isin(z.index[z.reg > .5])]; p['mine06'] = p.unit.map(z.mine06); p['state'] = p.unit.map(z.state); p['sy'] = p.state + p.year.astype(str); p['wt'] = p.unit.map(z.pop_20_24)
p['STUDYALL'] = 100 * p.ft / p.y; p['Y12ALL'] = 100 * p.y12 / (p['all'] - p.ns)
for o in ('STUDYALL', 'Y12ALL'): bb, se = m.did(p, o, 'wt', years=(2006,)); print(o, '2001 to 2006, per point of mining: %+.3f (%.3f)' % (bb[0], se[0]))
import json; json.dump({o: [round(float(v), 3) for v in np.ravel(m.did(p, o, 'wt', years=(2006,)))] for o in ('STUDYALL', 'Y12ALL')}, open('before.json', 'w'))
