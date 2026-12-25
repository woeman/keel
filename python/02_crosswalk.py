"""Put every census on ONE set of boundaries (the 2007 electorates), weighting by where people lived in 2006.
Each 2006 collection district (about 225 homes) is a dot. Find which electorate the dot sits in under the
2007, 2011, 2016 and 2021 maps, then share counts between maps by population."""
import warnings; warnings.filterwarnings('ignore')
import sys, numpy as np, pandas as pd, rdata, shapely
from shapely import Polygon, union_all, points, STRtree
R = sys.argv[1] + '/'
def polys(y):
    o = rdata.read_rda(f'{R}extra-data/sF_{y}.rda')[f'sF_{y}']
    d = o.data.reset_index(drop=True)
    col = [c for c in d.columns if 'ced' in c.lower() and 'num' not in c.lower()]
    out = []
    for i, p in enumerate(o.polygons):
        parts = [shapely.make_valid(Polygon(np.asarray(q.coords))) for q in p.Polygons if not bool(np.asarray(q.hole).ravel()[0])]
        out.append(union_all(parts))
    return d, col, out
def assign(y, pts):
    d, col, g = polys(y)
    names = d['elect_div'].astype(str).str.upper().str.strip().values
    t = STRtree(g); pi, gi = t.query(pts, predicate='within')
    a = np.full(len(pts), -1); a[pi] = gi
    miss = np.where(a < 0)[0]
    if len(miss): a[miss] = t.nearest(pts[miss])
    return names[a], len(miss)
o = rdata.read_rda(R + 'data-raw/census-imputation-using-sa1/data/centroids_sa1_2006.rda')['centroids_sa1_2006']
c = o['data'].reset_index(drop=True); xy = np.asarray(o['centroids'].coords)
cd = pd.DataFrame(dict(cd=c.CD_CODE_2006.astype(str), lon=xy[:, 0], lat=xy[:, 1], ra=c.RA_NAME_2006.astype(str), town=c.UCL_NAME_2006.astype(str), sla=c.SLA_NAME_2006.astype(str), state=c.STE_NAME_2006.astype(str)))
ab = rdata.read_rda(R + 'data-raw/census-imputation-using-sa1/data/abs2006_cd.rda')['abs2006_cd']
ab = ab.assign(cd=ab.CD.astype(str).str.replace(r'\.0$', '', regex=True))[['cd', 'Population', 'Extractive', 'HighSchool', 'Age15_19', 'Age20_24']]
cd = cd.merge(ab, on='cd'); cd = cd[(cd.Population > 0) & (cd.lon < 155) & (cd.lon > 112) & (cd.lat < -9)]
p = points(cd[['lon', 'lat']].values)
for y in ('07', '11', '16', '21'):
    cd['ced' + y], m = assign(y, p); print(y, 'dots outside every polygon, sent to the nearest:', m, 'electorates', cd['ced' + y].nunique())
cd.to_csv('cd2006_dots.csv', index=False)
w = []
for y in ('11', '16', '21'):
    x = cd.groupby(['ced07', 'ced' + y]).Population.sum().rename('pop').reset_index().rename(columns={'ced' + y: 'src'})
    x['w'] = x['pop'] / x.groupby('src')['pop'].transform('sum'); x['in_k'] = x['pop'] / x.groupby('ced07')['pop'].transform('sum'); x['year'] = 2000 + int(y); w.append(x)
w = pd.concat(w); w.to_csv('crosswalk.csv', index=False)
q = w.assign(f=w.w * w.in_k).groupby(['year', 'ced07']).f.sum().unstack(0); print(q.describe())
r = cd.assign(reg=(cd.ra != 'Major Cities of Australia') * cd.Population).groupby('ced07')[['reg', 'Population']].sum(); print('majority outside major cities:', ((r.reg / r.Population) > .5).sum())
