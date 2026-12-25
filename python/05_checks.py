"""Checks that try to break the main result."""
import importlib, io, glob, re, sys, warnings; warnings.filterwarnings('ignore')
import pandas as pd, numpy as np, xlrd
m = importlib.import_module('04_did'); did, build, permute, fmt = m.did, m.build, m.permute, m.fmt
g = build(); R = g[(g.reg > .5) & (g.sex == 'P')].copy(); O = ('Y12_20_24', 'STUDY')
def show(lab, d, wt='pop_20_24', fe='sy', **k): print(f'{lab:46s}', ' || '.join(f'{o}: ' + fmt(*did(d, o, wt, fe, **k)) for o in O), 'n', d.unit.nunique())
show('main', R)
show('no state-by-year comparison', R, fe='year')
show('every place counts the same', R.assign(one=1.0), 'one')
for u in R.drop_duplicates('unit').sort_values('mine06', ascending=False).unit[:7]: show('without ' + u, R[R.unit != u])
h = build(merge=False); show('Kalgoorlie and O\'Connor kept apart', h[(h.reg > .5) & (h.sex == 'P')])
w = pd.read_csv('crosswalk.csv'); f = w.assign(f=w.w * w.in_k).groupby(['ced07', 'year']).f.sum().unstack()[2011]
bad = set(f[f < .7].index) - {'KALGOORLIE', "O'CONNOR"}; show('only places whose borders barely moved by 2011', R[~R.unit.isin(bad)])
show('all of Australia', g[g.sex == 'P'])
# hold the number of young people at its 2006 level, so newcomers cannot push the share down by themselves
R['n'] = R.uni_ft_15_24 + R.tafe_ft_15_24; b = R[R.year == 2006].set_index('unit'); R['base'] = R.unit.map(b.age_15_19 + b.age_20_24); R['FIXED'] = 100 * R.n / R.base; R['w06'] = R.unit.map(b.pop_20_24)
print('students per 100 young people counted in 2006  ', fmt(*did(R, 'FIXED', 'w06')), permute(R, 'FIXED', 'w06', 1000)); 
b_, se = did(R, 'STUDY'); print('95%% range, STUDY 2011: %.2f to %.2f' % (b_[0] - 2.02 * se[0], b_[0] + 2.02 * se[0])); b_, se = did(g[(g.reg > .5) & (g.sex == 'M')], 'Y12_20_24'); print('95%% range, men Year 12 2011: %.2f to %.2f' % (b_[0] - 2.02 * se[0], b_[0] + 2.02 * se[0]))
# plain averages
R['grp'] = np.where(R.mine06 >= 5, 'mining 5%+', 'other')
a = R.groupby(['grp', 'year']).apply(lambda x: pd.Series(dict(places=x.unit.nunique(), y12=100 * x.y12_20_24.sum() / (x.pop_20_24 - x.ns_20_24).sum(), study=100 * x.n.sum() / (x.age_15_19 + x.age_20_24).sum(), young=100 * (x.mine_15_19 + x.mine_20_24).sum() / (x.emp_15_19 + x.emp_20_24).sum()))); print(a.round(2))
