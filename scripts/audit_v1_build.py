"""Build the blind A/B audit of coding pass v1.
Items: every disagreement (EA vs ours); every non-share 'unsupported' record (EA code vs "cannot be determined"); 25 unsupported
shares; 100 agreements as controls (the agreed code vs a foil: the other coder's code, else the memory-only code, else a random one).
Order of A and B is random (seed 1224). Reviewers see no provenance. Key: data/coding/v1/audit/key.csv. Sheets: OUTDIR/<soc>.json
Usage: audit_v1_build.py OUTDIR"""
import collections, csv, json, pathlib, random, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; V = ROOT / 'data/coding/v1'; O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True)
random.seed(1224); R = list(csv.DictReader(open(V / 'scores.csv', encoding='utf-8')))
codes = collections.defaultdict(list)
for c in csv.DictReader(open(ROOT / 'data/dplace/ea/codes.csv', encoding='utf-8')):
    if not c['ID'].endswith('-NA'): codes[c['Var_ID']].append(c['ID'])
SH = {f'EA00{i}' for i in range(1, 6)}; UND = 'cannot_be_determined'; soft = ('ambiguous', 'not_stated')
items = [(r, 'disagree', r['ea'], r['final']) for r in R if r['verdict'] == 'disagree']
U = [r for r in R if r['verdict'] == 'unsupported']
items += [(r, 'unsupported', r['ea'], UND) for r in U if r['variable'] not in SH]
items += [(r, 'unsupported_share', r['ea'], UND) for r in random.sample([r for r in U if r['variable'] in SH], 25)]
for r in random.sample([r for r in R if r['verdict'] == 'agree'], 100):
    foil = next((x for x in (r['r1'], r['r2'], r['memory']) if x and x != r['ea'] and x not in soft), None)
    kind = 'control' if foil else 'control_random_foil'
    items.append((r, kind, r['ea'], foil or random.choice([c for c in codes[r['variable']] if c != r['ea']])))
rec = {}
for f in (V / 'final').glob('*.jsonl'):
    for l in open(f, encoding='utf-8'):
        x = json.loads(l)
        if 'variable' in x: rec[(f.stem, x['variable'])] = x
key, sheets = [], collections.defaultdict(list)
for r, kind, ea, alt in items:
    ab = [ea, alt]; random.shuffle(ab); i = f"{r['soc_id']}-{r['variable']}"; x = rec[(r['soc_id'], r['variable'])]
    leaves = sorted({(q['text'], int(q['leaf'])) for w in ('evidence', 'contrary') for q in x.get(w, [])})
    sheets[r['soc_id']].append(dict(id=i, variable=r['variable'], A=ab[0], B=ab[1], starting_leaves=[f'{t} leaf {l}' for t, l in leaves]))
    key.append(dict(id=i, kind=kind, ea=ea, alt=alt, ea_is='A' if ab[0] == ea else 'B'))
for s, x in sheets.items(): random.shuffle(x); (O / f'{s}.json').write_text(json.dumps(x, indent=1), encoding='utf-8')
(V / 'audit').mkdir(exist_ok=True)
with open(V / 'audit/key.csv', 'w', newline='') as f: w = csv.DictWriter(f, list(key[0])); w.writeheader(); w.writerows(key)
# batches of about equal size
b = [[] for _ in range(20)]; n = [0] * 20
for s in sorted(sheets, key=lambda s: -len(sheets[s])): j = n.index(min(n)); b[j].append(s); n[j] += len(sheets[s])
print(len(key), collections.Counter(k['kind'] for k in key), n); print(json.dumps(b))
