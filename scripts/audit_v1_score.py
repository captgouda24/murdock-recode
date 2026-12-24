"""Join the blind audit rulings to the key. Usage: audit_v1_score.py AUDIT_OUT_DIR -> data/coding/v1/audit/rulings.csv + summary"""
import collections, csv, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; A = ROOT / 'data/coding/v1/audit'; C = collections.Counter
S = {f"{r['soc_id']}-{r['variable']}": r for r in csv.DictReader(open(ROOT / 'data/coding/v1/scores.csv', encoding='utf-8'))}
nm = {r['ID']: r['Name'] for r in csv.DictReader(open(ROOT / 'data/dplace/ea/codes.csv', encoding='utf-8'))}
sn = {r['ID']: r['Name'] for r in csv.DictReader(open(ROOT / 'data/dplace/ea/societies.csv', encoding='utf-8'))}
R = {}
for f in pathlib.Path(sys.argv[1]).glob('*.jsonl'):
    for l in open(f, encoding='utf-8'):
        if l.strip(): x = json.loads(l); R[x['id']] = x
rows = []
for k in csv.DictReader(open(A / 'key.csv')):
    x = R.get(k['id'])
    if not x: print('no ruling', k['id']); continue
    w = x['ruling'] if x['ruling'] in ('either', 'neither') else 'ea' if x['ruling'] == k['ea_is'] else 'alt'
    third = x.get('third_code') or ''
    s = S[k['id']]
    rows.append(dict(id=k['id'], society=sn[s['soc_id']], variable=s['variable'], kind=k['kind'], ea=k['ea'], ea_name=nm.get(k['ea'], ''),
        alt=k['alt'], alt_name=nm.get(k['alt'], k['alt']), winner=w, strength=x['strength'], cause=x['cause'], third_code=third, third_name=nm.get(third, ''),
        note=x['note'], quotes=json.dumps(x['quotes'], ensure_ascii=False), ea_comment=s['ea_comment']))
with open(A / 'rulings.csv', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
for kd in ('disagree', 'unsupported', 'unsupported_share', 'control', 'control_random_foil'):
    s = [r for r in rows if r['kind'] == kd]; print(kd, len(s), sorted(C((r['winner'], r['strength']) for r in s).items()))
d = [r for r in rows if r['kind'] == 'disagree']
print('causes when alt wins', C((r['strength'], r['cause']) for r in d if r['winner'] == 'alt'))
print('by variable (disagreements): alt clear/alt lean/either/neither/ea')
for v in sorted({r['variable'] for r in d}):
    s = [r for r in d if r['variable'] == v]; c = C((r['winner'], r['strength']) if r['winner'] == 'alt' else r['winner'] for r in s)
    print(' ', v, len(s), c[('alt', 'clear')], c[('alt', 'leaning')], c['either'], c['neither'], c['ea'])
