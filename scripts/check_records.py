"""Check coding records: valid codes, all variables present, every quote found on its cited leaf.
Usage: check_records.py CODEBOOK PAGESDIR records/*.jsonl   Exit 1 if any problem."""
import collections, json, pathlib, re, sys
from rapidfuzz import fuzz
book, pages = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'), pathlib.Path(sys.argv[2])
CODES = collections.defaultdict(set)
for v, n in re.findall(r'^- `(EA\d+)-(\S+?)`', book, re.M): CODES[v].add(f'{v}-{n}')
TAGS = set('observed count informant hearsay reconstruction norm estimate author_generalisation'.split())
norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'[-\u00ad\u00ac]\s+', '', s)).strip().lower()
cache = {}
def text(f):
    if f not in cache:
        t = (pages / f).read_text(encoding='utf-8'); L = {}
        for m in re.finditer(r'^@@ leaf=(\d+) page=(\S+) how=\w+\n(.*?)(?=^@@ leaf=|\Z)', t, re.M | re.S): L[int(m[1])] = (m[2], m[3])
        cache[f] = L
    return cache[f]
bad = nq = nr = 0
def err(*a):
    global bad; bad += 1; print('PROBLEM', *a)
for fn in sys.argv[3:]:
    seen = collections.Counter()
    for i, line in enumerate(open(fn, encoding='utf-8'), 1):
        if not line.strip(): continue
        try: r = json.loads(line)
        except Exception as e: err(fn, i, 'bad JSON', e); continue
        if r.get('record') == 'context': continue
        nr += 1; v = r.get('variable', ''); at = f'{pathlib.Path(fn).name}:{v}'; seen[v] += 1
        if r.get('code') not in CODES[v] | {'not_stated', 'ambiguous'}: err(at, 'invalid code', r.get('code'))
        if r.get('code') in ('not_stated', 'ambiguous') and r.get('best_guess') not in CODES[v] | {None}: err(at, 'invalid best_guess', r.get('best_guess'))
        if r.get('code') not in ('not_stated', 'ambiguous') and not r.get('evidence'): err(at, 'code without evidence')
        for q in r.get('evidence', []) + r.get('contrary', []):
            nq += 1
            if q.get('tag') not in TAGS: err(at, 'invalid tag', q.get('tag'))
            try: L = text(q['text']); lf = int(q['leaf'])
            except Exception as e: err(at, 'cannot open', q.get('text'), q.get('leaf'), e); continue
            hay = norm(L.get(lf, ('', ''))[1] + ' ' + L.get(lf + 1, ('', ''))[1])
            for part in re.split(r'\s*(?:\.\.\.|…|\[\.\.\.\])\s*', q['quote']):
                p = norm(part)
                if len(p) < 12: 
                    if p and p not in hay: err(at, 'fragment not on leaf', lf, part)
                elif len(hay) < len(p) or fuzz.partial_ratio(p, hay) < 92: err(at, f'quote not on leaf {lf}:', part[:90])
    for v in CODES:
        if seen[v] != 1: err(pathlib.Path(fn).name, v, 'records:', seen[v])
print(f'{nr} records, {nq} quotes, {bad} problems'); sys.exit(bool(bad))
