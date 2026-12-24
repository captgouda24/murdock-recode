"""How many of each EA society's cited sources we can read.
Every data point of a society cites the same source list, so coverage is measured by share of a society's sources.
held  = item checked ok (held_items_check) or bad item with a replacement (held_items_resolution),
        or an open-access copy filed under texts/oa/ (fetch_oa_log, verdict ok; 5 of them still need OCR)
oa    = verified open copies not yet downloaded (matches_open_access verified starts with yes)
reach = held + oa + everything marked usable (mostly HathiTrust volumes that must be downloaded by hand)
Writes data/processed/coverage_now_societies.csv."""
import csv, collections
R = lambda f: list(csv.DictReader(open(f, encoding='utf-8')))
held = {r['key'] for r in R('data/sources/held_items_check.csv') if r['verdict'] == 'ok'}
held |= {r['key'] for r in R('data/sources/held_items_resolution.csv') if r['use_identifiers'].strip()}
held |= {r['key'] for r in R('data/sources/fetch_oa_log.csv') if r['status'] == 'uploaded' and r['verdict'] == 'ok'}
oa = {r['key'] for r in R('data/sources/matches_open_access.csv') if r['verified'].startswith('yes')}
reach = held | oa | {r['key'] for r in R('data/sources/source_availability.csv') if r['usable'] == '1'}
socs = {r['ID']: r for r in R('data/dplace/ea/societies.csv')}
sx = {r['xd_id'] for r in R('data/dplace/sccs/societies.csv')}
refs = collections.defaultdict(set); ndp = collections.Counter(); nosrc = 0
for r in R('data/dplace/ea/data.csv'):
    ks = [k for k in r['Source'].split(';') if k]
    nosrc += not ks
    if ks: refs[r['Soc_ID']].update(ks); ndp[r['Soc_ID']] += 1
rows = []
for s, v in refs.items():
    rows.append(dict(soc_id=s, society=socs[s]['Name'], region=socs[s]['region'], in_sccs=int(socs[s]['xd_id'] in sx),
        n_sources=len(v), n_sourced_datapoints=ndp[s], share_held=round(len(v & held)/len(v), 3),
        share_held_plus_oa=round(len(v & (held | oa))/len(v), 3), share_reachable=round(len(v & reach)/len(v), 3)))
with open('data/processed/coverage_now_societies.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('refs held', len(held), '| oa not held', len(oa - held), '| reachable not held', len(reach - held))
print('datapoints with no source', nosrc)
for c in ('share_held', 'share_held_plus_oa', 'share_reachable'):
    for lab, sel in (('EA', rows), ('SCCS', [r for r in rows if r['in_sccs']])):
        print(f'{c:20s}{lab:5s} all {sum(r[c]==1 for r in sel):4d}  >=half {sum(r[c]>=.5 for r in sel):4d}  any {sum(r[c]>0 for r in sel):4d}  of {len(sel)}')
