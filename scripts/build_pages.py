"""Turn held scans into page-numbered text for the coding pass.
For each society whose cited sources are all held, fetch _djvu.xml and _page_numbers.json of the chosen IA items and write
<out>/<key>__<identifier>.txt with a marker line per scan leaf:  @@ leaf=57 page=41 how=ia|head|none
page = printed page number: how=ia from IA's page map, how=head inferred from running heads (local modal offset), else none.
Also writes data/processed/coding_texts.csv (one row per text) and uploads texts to HF texts/pages/ in the source's tier.
Usage: build_pages.py OUTDIR [--upload]"""
import csv, collections, json, pathlib, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
ROOT = pathlib.Path(__file__).resolve().parents[1]
R = lambda f: list(csv.DictReader(open(ROOT / f, encoding='utf-8')))
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)

def get(url):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'murdock-recode research'}), timeout=300).read()
        except Exception as e:
            err = e
            if getattr(e, 'code', 0) in (401, 403, 404): break
            time.sleep(3 * 2 ** i)
    raise RuntimeError(f'{url}: {err}')

def leaves(xml):
    """Yield text per OBJECT (one per leaf), keeping line and paragraph breaks."""
    for _, el in ET.iterparse(xml, events=('end',)):
        if el.tag == 'OBJECT':
            paras = []
            for p in el.iter('PARAGRAPH'):
                paras.append('\n'.join(' '.join((w.text or '') for w in l.iter('WORD')) for l in p.iter('LINE')))
            yield '\n\n'.join(paras); el.clear()

def number(texts, ia):
    """Printed page per leaf. ia: {leafNum: page string}; OBJECT index i is leafNum i+1 (checked in pilot v0)."""
    n = len(texts); out = [('', 'none')] * n; cand = []
    for i, t in enumerate(texts):
        ls = [l for l in t.split('\n') if l.strip()]
        nums = {int(m) for l in ls[:2] + ls[-2:] for m in re.findall(r'(?<!\d)\d{1,3}(?!\d)', l)}
        cand.append({i - x for x in nums if x})
    for i in range(n):
        c = collections.Counter(o for j in range(max(0, i - 12), min(n, i + 13)) for o in cand[j])
        if c:
            o, k = c.most_common(1)[0]
            if k >= 5 and i - o > 0: out[i] = (str(i - o), 'head')
        if ia.get(i + 1): out[i] = (ia[i + 1], 'ia')
    return out

refs = collections.defaultdict(set)
for r in R('data/dplace/ea/data.csv'): refs[r['Soc_ID']] |= {k for k in r['Source'].split(';') if k}
names = {r['ID']: r['Name'] for r in R('data/dplace/ea/societies.csv')}
moved = {r['identifier'] for r in R('data/sources/hf_moves.csv')}
res = {(r['key'], r['held_identifier']): r for r in R('data/sources/held_items_resolution.csv')}
items = collections.defaultdict(dict)
for r in R('data/sources/held_items_check.csv'):
    x = res.get((r['key'], r['identifier'])); tier = 'private' if r['identifier'] in moved else r['tier']
    use = [r['identifier']] if r['verdict'] == 'ok' else []
    if x and x['use_identifiers'].strip():
        if x['resolution'] in ('complete_with', 'partial_fix'): use = [r['identifier']]
        use += [u for u in re.split(r'[;\s]+', x['use_identifiers']) if u]
    for u in use: items[r['key']][u] = 'private' if u in moved else tier
for r in R('data/sources/fetch_oa_log.csv'):  # open-access copies that are archive.org items
    if r['status'] == 'uploaded' and r['verdict'] == 'ok' and 'archive.org/details/' in r['url']:
        items[r['key']][r['url'].rsplit('/', 1)[1]] = r['tier']
full = [s for s, v in refs.items() if v and all(items.get(k) for k in v)]
rows, seen = [], {}
for s in sorted(full):
    for k in sorted(refs[s]):
        for ident, tier in items[k].items():
            f = OUT / f'{k}__{ident}.txt'
            if (k, ident) not in seen:
                try:
                    if not f.exists():
                        meta = json.loads(get(f'https://archive.org/metadata/{ident}'))
                        fs = [x['name'] for x in meta['files']]
                        u = lambda n: f'https://archive.org/download/{ident}/' + urllib.parse.quote(n)
                        xn = [x for x in fs if x.endswith('_djvu.xml')]; pn = [x for x in fs if x.endswith('_page_numbers.json')]
                        tmp = OUT / 'tmp.xml'; tmp.write_bytes(get(u(xn[0])))
                        T = list(leaves(tmp)); tmp.unlink()
                        ia = {}
                        if pn:
                            for p in json.loads(get(u(pn[0]))).get('pages', []): ia[p['leafNum']] = p.get('pageNumber') or ''
                        P = number(T, ia)
                        f.write_text('\n'.join(f'@@ leaf={i+1} page={p or "?"} how={h}\n{t}' for i, (t, (p, h)) in enumerate(zip(T, P))), encoding='utf-8')
                        time.sleep(1)
                    h = collections.Counter(re.findall(r'^@@ .* how=(\w+)$', f.read_text(encoding='utf-8'), re.M))
                    seen[(k, ident)] = dict(status='ok', leaves=sum(h.values()), page_ia=h['ia'], page_head=h['head'], page_none=h['none'], kb=f.stat().st_size // 1024)
                except Exception as e:
                    seen[(k, ident)] = dict(status=f'failed: {str(e)[:120]}', leaves=0, page_ia=0, page_head=0, page_none=0, kb=0)
            rows.append(dict(soc_id=s, society=names[s], key=k, identifier=ident, tier=tier, **seen[(k, ident)]))
            print(rows[-1], flush=True)
with open(ROOT / 'data/processed/coding_texts.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
if '--upload' in sys.argv:
    from huggingface_hub import HfApi, CommitOperationAdd
    for t, repo in (('public', 'captgouda24/murdock-recode'), ('private', 'captgouda24/murdock-recode-private')):
        ops = {f"texts/pages/{r['key']}__{r['identifier']}.txt" for r in rows if r['tier'] == t and r['status'] == 'ok'}
        HfApi().create_commit(repo, repo_type='dataset', commit_message='Page-numbered texts for coding pass v1',
            operations=[CommitOperationAdd(p, str(OUT / p.split('/')[-1])) for p in sorted(ops)])
        print('uploaded', t, len(ops))
