"""Series for the question charts. League positions come from raw results (engsoccerdata); the rest are published figures listed in library.json."""
import json, re, sys, pandas as pd
S = sys.argv[1] + '/'; L = json.load(open(S + 'library.json')); F = {}
n = lambda s: float(re.sub(r'[^\d.]', '', s))
F['jrg'] = [[f['c'].split(': ')[1], *[n(x) for x in re.findall(r'\$[\d,]+', f['v'])[:2]]] for f in L['jrg']['f'] if f['c'].startswith('Annual student')]
F['hgs'] = [[f['c'].split(': ')[1], *[n(x) / 1000 for x in re.findall(r'A\$[\d,]+', f['v'])[:2]]] for f in L['hgs']['f'] if f['c'].startswith('Price cap')]
q = lambda t: int(t[3:]) + (int(t[1]) - 1) / 4; sg = lambda v: int(re.search(r'[+-]?\d+', v)[0])
for k, w in (('us', 'United States'), ('gl', 'global')): F.setdefault('cyber', {})[k] = [[q(f['t']), sg(f['v'])] for f in L['cyberminsky']['f'] if f['c'] == 'Marsh cyber insurance rate change, ' + w]
F['debt'] = [[1988.5, 63.2], [1996.9, 89.2], [2006.9, 163.7], [2018.5, 186.1], [2020.9, 178.4], [2025.9, 176.3], [2026.7, 178.0]]
F['seriea'] = [['2004–07', 500], ['2007–10', 643], ['2010–12', 860], ['2012–15', 829], ['2015–18', 943], ['2018–21', 973], ['2021–24', 927], ['2024–29', 900]]
F['como'] = [['Television', 41.2], ['Commercial', 11.7], ['Stadium', 10.9], ['Everything else', round(86.3 - 41.2 - 11.7 - 10.9, 1)], ['Loss for the year', 174]]
F['pwc'] = [['KPMG', 151.0, 191.0], ['Deloitte', 221.8, 151.6], ['EY', 157.6, 72.0], ['PwC', .03, .05]]
t = pd.read_csv('pl_tables.csv'); print(t.columns.tolist()); y, c, p = t.columns[0], t.columns[1], t.columns[-1]
print(t.head(3)); 
if 'pos' not in t: t['pos'] = t.groupby(y).cumcount() + 1
F['lbo'] = {k: [[int(a), int(b)] for a, b in zip(d[y], d.pos)] for k, d in t[t[c].isin(['Manchester United', 'Liverpool'])].groupby(c)}
json.dump(F, open(S + 'figures.json', 'w'), separators=(',', ':'), ensure_ascii=False); print(F['lbo'], F['cyber']['us'], F['jrg'][:2], F['hgs'][:2])
files = {}
for f in '01_extract 02_crosswalk 03_panel 04_did 05_checks 06_before2006 07_towns 08_export 09_figures'.split(): files[f + '.py'] = open(f + '.py').read()
json.dump(files, open(S + 'code.json', 'w'), ensure_ascii=False); print({k: len(v) for k, v in files.items()})
