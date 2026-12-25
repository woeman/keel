"""Difference-in-differences with a dose. How much did the outcome change, after 2006, for each extra
percentage point of local workers who were in mining in 2006? Compared inside the same state and census year."""
import pandas as pd, numpy as np, json
Y = (2011, 2016, 2021)
def build(sample=None, merge=True):
    p = pd.read_csv('panel.csv')
    num = [c for c in p.columns if c.split('_')[0] in ('y12', 'ns', 'pop', 'age', 'mine', 'emp', 'uni', 'tafe')]
    # Kalgoorlie was split up in 2008, so it and its neighbour O'Connor are treated as one place throughout
    p['unit'] = p.ced07.replace({'KALGOORLIE': "KALGOORLIE + O'CONNOR", "O'CONNOR": "KALGOORLIE + O'CONNOR"}) if merge else p.ced07
    p['regpop'] = p.regshare * p.pop_20_24; p['lonw'] = p.lon * p.pop_20_24; p['latw'] = p.lat * p.pop_20_24
    g = p.groupby(['unit', 'state', 'year', 'sex'])[num + ['regpop', 'lonw', 'latw']].sum().reset_index()
    b = g.groupby(['unit', 'state', 'year'])[num + ['regpop', 'lonw', 'latw']].sum().reset_index(); b['sex'] = 'P'; g = pd.concat([g, b], ignore_index=True)
    yp = g.age_15_19 + g.age_20_24
    for a in ('15_19', '20_24', '25_34', '35_44', '45_54'): g['Y12_' + a] = 100 * g['y12_' + a] / (g['pop_' + a] - g['ns_' + a])
    g['UNI'] = 100 * g.uni_ft_15_24 / yp; g['TAFE'] = 100 * g.tafe_ft_15_24 / yp; g['STUDY'] = g.UNI + g.TAFE; g['LOGPOP'] = 100 * np.log(g.age_20_24)
    g['MINEYOUNG'] = 100 * (g.mine_15_19 + g.mine_20_24) / (g.emp_15_19 + g.emp_20_24)
    t = g[g.sex == 'P'].assign(mshare=lambda x: 100 * x.mine_all / x.emp_all, reg=lambda x: x.regpop / x.pop_20_24, lon=lambda x: x.lonw / x.pop_20_24, lat=lambda x: x.latw / x.pop_20_24)
    g = g.merge(t[['unit', 'year', 'mshare']]); z = t[t.year == 2006].set_index('unit')
    g['mine06'] = g.unit.map(z.mshare); g['reg'] = g.unit.map(z.reg); g['lon'] = g.unit.map(z.lon); g['lat'] = g.unit.map(z.lat)
    g['sy'] = g.state + g.year.astype(str)
    return g
def dummies(k): i = pd.factorize(k)[0]; return np.eye(i.max() + 1)[i]
def did(df, out, wt='pop_20_24', fe='sy', years=Y, dose='mine06'):
    df = df.sort_values(['unit', 'year']); w = np.sqrt(df[wt].values)
    X = np.column_stack([df[dose] * (df.year == y) for y in years]).astype(float); F = np.column_stack([dummies(df.unit), dummies(df[fe])])
    A = F * w[:, None]; Q = np.column_stack([X, df[out].values]) * w[:, None]; Q = Q - A @ np.linalg.lstsq(A, Q, rcond=None)[0]
    x, y = Q[:, :-1], Q[:, -1]; XX = np.linalg.pinv(x.T @ x); b = XX @ x.T @ y; e = y - x @ b
    u = df.unit.to_numpy(object); S = np.zeros((len(b),) * 2); G = np.unique(u)
    for k in G: s = x[u == k].T @ e[u == k]; S += np.outer(s, s)
    S *= len(G) / (len(G) - 1); se = np.sqrt(np.diag(XX @ S @ XX)); return b, se
def permute(df, out, wt='pop_20_24', n=2000, seed=1):
    """Shuffle the mining shares among places in the same state and see how often chance does as well."""
    b0, _ = did(df, out, wt); r = np.random.default_rng(seed); df = df.sort_values(['unit', 'year']); w = np.sqrt(df[wt].values)
    A = np.column_stack([dummies(df.unit), dummies(df.sy)]) * w[:, None]; Up = np.linalg.pinv(A); y = df[out].values * w; y = y - A @ (Up @ y)
    pl = df.drop_duplicates('unit')[['unit', 'state', 'mine06']]; ix = {k: i for i, k in enumerate(pl.unit)}; ui = df.unit.map(ix).values; yr = np.column_stack([df.year == k for k in Y]); B = []
    for _ in range(n):
        m = pl.mine06.values.copy()
        for s in pl.state.unique(): i = np.where(pl.state == s)[0]; m[i] = m[r.permutation(i)]
        X = (m[ui][:, None] * yr) * w[:, None]; X = X - A @ (Up @ X); B.append(np.linalg.lstsq(X, y, rcond=None)[0])
    B = np.array(B); return (np.abs(B) >= np.abs(b0)).mean(0)
fmt = lambda b, se: '  '.join(f'{y}: {i:+.2f} ({s:.2f})' for y, i, s in zip(Y, b, se))
if __name__ == '__main__':
    g = build(); R = g[g.reg > .5]
    print('places', R.unit.nunique(), 'with 5%+ in mining in 2006:', (R.drop_duplicates('unit').mine06 >= 5).sum())
    for out in ('Y12_20_24', 'STUDY', 'UNI', 'TAFE', 'MINEYOUNG', 'Y12_25_34', 'LOGPOP'):
        for s in 'PMF': d = R[R.sex == s]; print(f'{out:10s} {s}', fmt(*did(d, out)), '| shuffle p', permute(d, out).round(3))
    P = R.pivot(index=['unit', 'state', 'year', 'sy', 'mine06'], columns='sex', values=['Y12_20_24', 'STUDY', 'pop_20_24']); P.columns = [a + b for a, b in P.columns]; P = P.reset_index()
    P['gapY'] = P.Y12_20_24M - P.Y12_20_24F; P['gapS'] = P.STUDYM - P.STUDYF
    for o in ('gapY', 'gapS'): print('men minus women', o, fmt(*did(P, o, 'pop_20_24P')), '| shuffle p', permute(P, o, 'pop_20_24P').round(3))
