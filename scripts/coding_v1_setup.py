"""Write the frozen, blind coding package for pass v1: codebook.md and societies.csv (no EA codes, no EA comments).
Usage: coding_v1_setup.py WORKDIR   (also copies protocol, checker and codebook there)"""
import csv, collections, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; V1 = ROOT / 'data/coding/v1'
R = lambda f: list(csv.DictReader(open(ROOT / f, encoding='utf-8')))
VARS = ('EA001 EA002 EA003 EA004 EA005 EA006 EA008 EA012 EA027 EA030 EA031 EA033 EA034 EA039 EA043 '
        'EA050 EA051 EA052 EA053 EA054 EA066 EA070 EA072 EA078').split()
var = {r['ID']: r for r in R('data/dplace/ea/variables.csv')}; codes = collections.defaultdict(list)
for c in R('data/dplace/ea/codes.csv'):
    if not c['ID'].endswith('-NA'): codes[c['Var_ID']].append(c)
with open(V1 / 'codebook.md', 'w', encoding='utf-8') as f:
    f.write("# Codebook, pass v1\nMurdock's definitions and categories, word for word from D-PLACE (EA v3.3).\n")
    for v in VARS:
        f.write(f"\n## {v} {var[v]['Name']}\n{var[v]['Description'].strip()}\n")
        for c in codes[v]: f.write(f"- `{c['ID']}` **{c['Name']}**: {c['Description'].strip()}\n")
cover = R('data/processed/coding_texts.csv'); by = collections.defaultdict(list)
for r in cover: by[r['soc_id']].append(r)
S = {r['ID']: r for r in R('data/dplace/ea/societies.csv')}; sub = collections.defaultdict(collections.Counter)
for r in R('data/dplace/ea/data.csv'): sub[r['Soc_ID']][r['sub_case']] += 1
with open(V1 / 'societies.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow('soc_id society region alt_names focal_year focal_group texts'.split())
    for s, rs in sorted(by.items()):
        if any(r['status'] != 'ok' for r in rs): print('skipped, text missing:', s, S[s]['Name']); continue
        w.writerow([s, S[s]['Name'], S[s]['region'], S[s]['alt_names_by_society'], S[s]['main_focal_year'],
                    sub[s].most_common(1)[0][0], ';'.join(f"{r['key']}__{r['identifier']}.txt" for r in rs)])
W = pathlib.Path(sys.argv[1]); (W / 'records').mkdir(parents=True, exist_ok=True)
for n in ('codebook.md', 'societies.csv', 'protocol.md'): shutil.copy(V1 / n, W / n)
shutil.copy(ROOT / 'scripts/check_records.py', W / 'check_records.py')
