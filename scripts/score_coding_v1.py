"""Score coding pass v1 against the Atlas. Rules fixed before any result was seen (2026-12-24).
Murdock comparison, per society x variable:
  agree / disagree     the texts support a code and the EA has one
  unsupported          EA has a code; texts are ambiguous or silent although every cited source was read
                       (guess_match says whether the best guess equals the EA code)
  ea_missing           EA has no code (the pass may still supply one)
Ordinal variables also get within-one-category agreement. Also: r1 vs r2 (coder reliability) and memory vs EA (contamination).
Usage: score_coding_v1.py CODINGDIR   writes data/coding/v1/scores.csv and prints summaries"""
import collections, csv, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; D = pathlib.Path(sys.argv[1])
R = lambda p: list(csv.DictReader(open(p, encoding='utf-8')))
ORD = {'EA001', 'EA002', 'EA003', 'EA004', 'EA005', 'EA031', 'EA033'}
ea = {}; comment = {}
for r in R(ROOT / 'data/dplace/ea/data.csv'):
    k = (r['Soc_ID'], r['Var_ID'])
    ea[k] = '' if (not r['Code_ID'] or r['Code_ID'].endswith('-NA')) else r['Code_ID']; comment[k] = r['Comment']
order = {r['ID']: i for i, r in enumerate(R(ROOT / 'data/dplace/ea/codes.csv'))}
def load(run):
    out = {}
    for f in sorted((D / run).glob('*.jsonl')):
        for l in open(f, encoding='utf-8'):
            if l.strip():
                r = json.loads(l)
                if r.get('record') != 'context': out[(f.stem, r['variable'])] = r
    return out
r1, r2, fin = load('r1'), load('r2'), load('final')
mp = D / 'memory/recall.csv'; mem = {(r['soc_id'], r['variable']): r for r in R(mp)} if mp.exists() else {}
soft = ('not_stated', 'ambiguous'); rows = []
for k, f in sorted(fin.items()):
    e, c, g = ea.get(k, ''), f['code'], f.get('best_guess')
    v = 'ea_missing' if not e else 'unsupported' if c in soft else 'agree' if c == e else 'disagree'
    near = int(k[1] in ORD and bool(e) and c not in soft and abs(order[c] - order[e]) <= 1)
    m = mem.get(k, {})
    rows.append(dict(soc_id=k[0], variable=k[1], ea=e, final=c, best_guess=g or '', verdict=v, within_one=near,
        guess_match=int(bool(e) and g == e), confidence=f.get('confidence'), validity=f.get('validity'),
        r1=r1[k]['code'], r2=r2[k]['code'], coders_agree=int(r1[k]['code'] == r2[k]['code']), adjudication=f.get('adjudication', ''),
        memory=m.get('code', ''), memory_basis=m.get('basis', ''), tags=';'.join(sorted({q['tag'] for q in f.get('evidence', [])})),
        n_contrary=len(f.get('contrary', [])), flags=';'.join(sorted({x for q in f.get('evidence', []) for x in q.get('flags', [])})),
        ea_comment=comment.get(k, ''), reason=f.get('reason', '')))
with open(ROOT / 'data/coding/v1/scores.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
C = collections.Counter
def pct(a, b): return f'{a}/{b} ({a/b:.0%})' if b else '0/0'
v = C(r['verdict'] for r in rows); s = v['agree'] + v['disagree']
print('records', len(rows), dict(v)); print('agree where text supports a code', pct(v['agree'], s))
print('unsupported, best guess matches EA', pct(sum(r['guess_match'] for r in rows if r['verdict'] == 'unsupported'), v['unsupported']))
print('coder r1=r2', pct(sum(r['coders_agree'] for r in rows), len(rows)))
hard = [r for r in rows if r['r1'] not in soft and r['r2'] not in soft]
print('  both gave a code: same', pct(sum(r['coders_agree'] for r in hard), len(hard)))
print('adjudication', dict(C(r['adjudication'] for r in rows)))
for b in ('recall', 'guess'):
    m = [(k, x) for k, x in mem.items() if x['basis'] == b and ea.get(k)]
    print('memory', b, 'matches EA', pct(sum(x['code'] == ea[k] for k, x in m), len(m)))
for lab, key in (('variable', 'variable'), ('society', 'soc_id')):
    print('by', lab)
    for g in sorted({r[key] for r in rows}):
        c = C(r['verdict'] for r in rows if r[key] == g); n = c['agree'] + c['disagree']
        print(f'  {g}  agree {pct(c["agree"], n):14s} unsupported {c["unsupported"]:3d}  ea_missing {c["ea_missing"]}')
print('evidence tags', dict(C(t for r in rows for t in r['tags'].split(';') if t)))
