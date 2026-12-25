"""Pull the few census columns this study needs out of the ABS community profiles.
Raw files: ABS Census community profiles by Commonwealth Electoral Division (CED), as kept in the
public GitHub repository of the R package eechidna (ropenscilabs/eechidna, data-raw/census/data)."""
import glob, io, re, sys
import pandas as pd, xlrd
RAW = sys.argv[1]          # .../eechidna/data-raw
OUT = sys.argv[2]
C = RAW + '/census/data/'
rows = []
SEX = {'MALES': 'M', 'FEMALES': 'F'}

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return 0.0

def blocks(sheet):
    """yield (sex, label, values) for profile sheets that stack MALES / FEMALES / PERSONS"""
    sex = None
    for r in range(sheet.nrows):
        v = sheet.row_values(r)
        tag = next((str(c).strip() for c in v if str(c).strip() in ('MALES', 'FEMALES', 'PERSONS')), None)
        if tag: sex = SEX.get(tag); continue
        if sex and str(v[0]).strip(): yield sex, str(v[0]).strip(), [num(c) for c in v[1:11]]

AGES = ['15_19', '20_24', '25_34', '35_44', '45_54', '55_64']

# ---- 2006, on the boundaries used at the 2007 election
for f in sorted(glob.glob(C + 'ABS2006/Unzipped/CED2007/*.xls')):
    b = xlrd.open_workbook(f, logfile=io.StringIO())
    head = b.sheet_by_name('B 15').cell_value(1, 0)
    name, code = re.match(r'(.+?)\s*\(CED07\)\s*\(CED07\s*(\d+)\)', head).groups()
    area = float(re.search(r'([\d.]+) sq', head).group(1))
    rec = {s: dict(year=2006, code=code, name=name, area=area, sex=s) for s in 'MF'}
    for s, lab, v in blocks(b.sheet_by_name('B 15')):
        for i, a in enumerate(AGES):
            if lab.startswith('Year 12'): rec[s]['y12_' + a] = v[i]
            if lab.startswith('Highest year of school not'): rec[s]['ns_' + a] = v[i]
            if lab == 'Total': rec[s]['pop_' + a] = v[i]
    # everyone of each age, students included. From 2011 the schooling table leaves out people still at school, so it can't be used for this
    s1 = b.sheet_by_name('B 01a')
    for i in range(s1.nrows):
        for a in AGES[:2]:
            if str(s1.cell_value(i, 0)).strip() == a.replace('_', '-') + ' years':
                for s, x in zip('MF', [c for c in s1.row_values(i)[1:] if c != '']): rec[s]['age_' + a] = num(x)
    for sh in ('B 42a', 'B 42b'):
        for s, lab, v in blocks(b.sheet_by_name(sh)):
            key = 'mine' if lab == 'Mining' else 'emp' if lab == 'Total' else None
            if key:
                for i, a in enumerate(AGES): rec[s][f'{key}_{a}'] = v[i]
                rec[s][key + '_all'] = v[9]
    sh = b.sheet_by_name('B 14'); part = None
    for r in range(sh.nrows):
        lab = str(sh.cell_value(r, 0)).strip(); v = [num(c) for c in sh.row_values(r)[1:3]]
        if lab.startswith('Technical'): inst = 'tafe'
        if lab.startswith('University'): inst = 'uni'
        if lab.startswith('Other type'): inst = None
        if lab.startswith('Full-time'): part = 'ft'
        if lab.startswith('Part-time'): part = 'pt'
        if lab.startswith('Aged 15-24') and inst:
            for s, x in zip('MF', v): rec[s][f'{inst}_{part}_15_24'] = x
    rows += rec.values()

# ---- 2011, 2016, 2021 DataPacks
def pack(year, folder, pre, suf, t):
    g = lambda k: pd.concat([pd.read_csv(p, index_col=0) for p in sorted(glob.glob(f'{C}{folder}/{pre}{k}*{suf}'))], axis=1)
    sch, ind, att, age = g(t[0]), g(t[1]), g(t[2]), g(t[0][0] + '01')
    sch = sch.loc[:, ~sch.columns.duplicated()]; ind = ind.loc[:, ~ind.columns.duplicated()]
    for code in sch.index:
        for s in 'MF':
            r = dict(year=year, code=re.sub(r'\D', '', str(code)), sex=s)
            for a in AGES:
                r['y12_' + a] = sch.at[code, f'{s}_Y12e_{a}']; r['ns_' + a] = sch.at[code, f'{s}_Hghst_yr_schl_ns_{a}']; r['pop_' + a] = sch.at[code, f'{s}_Tot_{a}']
                r['mine_' + a] = ind.at[code, f'{s}_Mining_{a}']; r['emp_' + a] = ind.at[code, f'{s}_Tot_{a}']
            for a in AGES[:2]: r['age_' + a] = age.at[code, f'Age_{a}_yr_{s}']
            r['mine_all'] = ind.at[code, f'{s}_Mining_Tot']; r['emp_all'] = ind.at[code, f'{s}_Tot_Tot']
            U, T = ('Uni_othr_Tert_Inst', 'Tec_Furt_Educ_inst') if year < 2021 else ('Tert_Uni_oth_h_edu', 'Tert_Voc_edu')
            for n, k in (('uni', U), ('tafe', T)):
                for p in ('Ft', 'Pt'): r[f'{n}_{p.lower()}_15_24'] = att.at[code, f'{k}_{p}_15_24_{s}']
            rows.append(r)
pack(2011, '2011_BCP_CED_for_AUST_short-header', '2011Census_', '_AUST_CED_short.csv', ('B16', 'B43', 'B15'))
pack(2016, '2016 Census GCP Commonwealth Electoral Divisions for AUST', '2016Census_', '_AUS_CED.csv', ('G16', 'G51', 'G15'))
pack(2021, '2021 Census GCP Commonwealth Electoral Division for AUS', '2021Census_', '_AUST_CED.csv', ('G16', 'G54', 'G15'))
d = pd.DataFrame(rows)

# names for the later censuses
S = RAW + '/supplement/'
n11 = pd.read_csv(S + 'tidy_CED11.csv', dtype=str)
n16 = pd.read_excel(S + 'tidy_CED16.xlsx', dtype=str); n21 = pd.read_excel(S + 'tidy_CED21.xlsx', dtype=str)
print(n11.head(2), n16.head(2), n21.head(2), sep='\n')
for y, n in ((2011, n11), (2016, n16), (2021, n21)):
    c = [k for k in n.columns if 'ced' in k.lower() or 'code' in k.lower()]; e = ['Electorate']
    m = dict(zip(n[c[0]].str.replace(r'\D', '', regex=True), n[e[0]])); print(y, c, e)
    k = d.year == y; d.loc[k, 'name'] = d.loc[k, 'code'].map(m)
d['state'] = d.code.str[0].map(dict(zip('12345678', ['NSW', 'VIC', 'QLD', 'SA', 'WA', 'TAS', 'NT', 'ACT'])))
pseudo = d.name.fillna('').str.contains('usual|igratory|ffshore|hipping', case=False) | d.name.isna()
print('dropped, not real places:', sorted(d[pseudo].name.fillna('').unique())[:9])
d = d[d.state.notna() & ~pseudo & (d.pop_20_24 > 200)]
d.to_csv(OUT, index=False)
print(d.groupby(['year', 'sex']).agg(n=('code', 'nunique'), y12=('y12_20_24', 'sum'), ns=('ns_20_24', 'sum'), pop=('pop_20_24', 'sum'), mine=('mine_all', 'sum'), emp=('emp_all', 'sum'), uni=('uni_ft_15_24', 'sum')))
print(d.isna().sum()[lambda x: x > 0]); print(d[d.name.isna()].groupby(['year', 'code']).pop_20_24.sum())
