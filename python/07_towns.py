"""Towns for the map: share of each town's workers in mining, farming, or electricity, gas, water and waste, 2001 to 2016,
from the small-area census files in eechidna. Every small area is given to the 2006 town whose nearest dot it is on."""
import warnings; warnings.filterwarnings('ignore')
import sys, numpy as np, pandas as pd, rdata
from scipy.spatial import cKDTree
D = sys.argv[1] + '/data-raw/census-imputation-using-sa1/data/'; ks = {}
b = pd.read_csv('cd2006_dots.csv'); b['town'] = b.town.where(b.town != 'nan'); k = np.cos(np.radians(27)); tree = cKDTree(b[['lon', 'lat']] * [k, 1])
for y in (2001, 2006, 2011, 2016):
    o = rdata.read_rda(f'{D}centroids_sa1_{y}.rda')[f'centroids_sa1_{y}']; c = o['data'].reset_index(drop=True); xy = np.asarray(o['centroids'].coords)
    key = [x for x in c.columns if 'CD_CODE' in x or '7DIG' in x.upper() or 'SA1_7' in x or 'CD_' in x][:1]
    a = rdata.read_rda(f'{D}abs{y}_cd.rda')[f'abs{y}_cd']; f = lambda s: s.astype(str).str.replace(r'\.0$', '', regex=True)
    if not key: print(y, list(c.columns)); key = [c.columns[0]]
    m = pd.DataFrame(dict(id=f(c[key[0]]), lon=xy[:, 0], lat=xy[:, 1])).merge(a.assign(id=f(a.CD))[['id', 'Population', 'Extractive', 'LFParticipation']], on='id'); m = m[m.Population > 0].dropna()
    d, i = tree.query(m[['lon', 'lat']] * [k, 1]); m['town'] = b.town.values[i]; m['state'] = b.state.values[i]; m = m[(d < .03) & m.town.notna()]
    m['wk'] = m.Population * m.LFParticipation; m['ex'] = m.wk * m.Extractive; g = m.groupby(['town', 'state']).agg(pop=('Population', 'sum'), wk=('wk', 'sum'), ex=('ex', 'sum')); g['share'] = g.ex / g.wk; ks[y] = g; print(y, len(m), key)
z = pd.concat({y: g[['pop', 'share']] for y, g in ks.items()}, axis=1); z.columns = [f'{b}{a}' for a, b in z.columns]
xy = b.dropna(subset=['town']).assign(x=lambda t: t.lon * t.Population, y=lambda t: t.lat * t.Population).groupby(['town', 'state'])[['x', 'y', 'Population']].sum(); z['lon'] = xy.x / xy.Population; z['lat'] = xy.y / xy.Population
z = z.reset_index(); z = z[(z.pop2006 > 700)]; z.round(3).to_csv('towns.csv', index=False)
t = z[z[['share2001', 'share2006', 'share2011', 'share2016']].max(axis=1) >= 20]; print(len(z), len(t)); print(t.sort_values('share2011', ascending=False).head(45).round(1).to_string())
