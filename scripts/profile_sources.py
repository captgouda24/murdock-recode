"""Profile the sources behind the Ethnographic Atlas, from metadata only.

Inputs : data/dplace/ea/{data,societies}.csv, data/sources/ea_sources.csv
Outputs: data/processed/society_source_profile.csv
         data/processed/source_types.csv        (one row per reference: inferred author type)
         data/processed/author_concentration.csv
         data/processed/contested_works.csv
         prints the summary numbers used in docs/source_validity_profile.md

Author type is guessed from title, author, journal, publisher, series and place with regular
expressions. It is a rough first pass (see confidence column), not a finding.
"""
import csv, re, statistics, collections, os

D = 'data/dplace/ea/'
OUT = 'data/processed/'
os.makedirs(OUT, exist_ok=True)

src = {r['key']: r for r in csv.DictReader(open('data/sources/ea_sources.csv'))}
socs = {r['ID']: r for r in csv.DictReader(open(D + 'societies.csv'))}
data = list(csv.DictReader(open(D + 'data.csv')))


def year(s):
    m = re.search(r'(1[5-9]\d\d|20[0-2]\d)', s or '')
    return int(m.group(1)) if m else None


# ---------- author type ----------
RULES = [  # (type, confidence, field-regex) in order of precedence
    ('missionary', 'high', r'\bRev\.|\bReverend\b|\bPère\b|\bPere\b|\bS\.\s?J\.|\bO\.\s?F\.\s?M\.|\bMgr\b|(?<!P\. )\bBishop\b(?!\s+Mus)|\bFather\b|\bPater\b|\bSoeur\b|\bSister\b'),
    ('missionary', 'high', r'Mission|Missionar|Missiones|Evangel|Church Missionary|Bible Society|Methodist|Wesleyan|Presbyterian|Baptist|Moravian|Jesuit|Capuchin|Franciscan|Oblat|Pères Blancs|White Fathers|Herrnhut|Basler|Gospel'),
    ('missionary', 'medium', r'\bAnthropos\b|Steyler|St\.? Gabriel|Posieux|Mödling|Missionsdruckerei'),
    ('colonial', 'high', r'District Commissioner|Native Affairs|Colonial Office|Colonial Reports?|Government Print|Govt\.? Print|Government Press|Gazetteer|Census of|Native Administration|Administrative Survey|Administration indigCommission|Résident|Gouvernement|Indian Affairs|Native Administration|Survey of India|Blue Book|Command Paper|Ministère des Colonies|Kolonial|Schutzgebiet|Colonial Survey|H\.?M\.? Stationery|Stationery Office|Annual Report on'),
    ('colonial', 'medium', r'Sudan Notes|Nigeria Magazine|Nigerian Field|Tanganyika Notes|Uganda Journal|Nyasaland Journal|Bulletin du Comité d.[ée]tudes|Bulletin de l.IFAN|Bulletin de l.Institut Fran[cç]ais|Gold Coast|Journal of the Polynesian Society|Afr\\. Occ\\. Fran|Afrique Occidentale Fran|Colon\\. Belge|Colonial Belge|Jurisd\\. Indig|Juridictions Indig|^Congo$|Soci[ée]t[ée] des Recherches Congolaises|Journ\\. Afr\\. Soc|Journal of the African Society'),
    ('traveller', 'medium', r'\bTravels?\b|\bReise|\bVoyages?\b|\bJourney|\bNarrative\b|\bExpedition|\bWanderings?\b|\bDurch\b|\bExploration|\bVoyage\b|\bSojourn|\bAdventures?\b|\bTrek\b|\bIn the Heart of\b'),
    ('compilation', 'high', r'Ethnographic Survey of Africa|Handbook of|Human Relations Area Files|\bHRAF\b|Ethnographic Bibliography|Outline of|Encyclop'),
    ('professional', 'high', r'Bureau of American Ethnology|Smithsonian|American Museum of Natural History|Field Museum|Peabody Museum|University of California Publications|Anthropological Papers|Anthropological Records|Yale University Publications in Anthropology|Memoirs of the American Anthropological|Columbia University Contributions|Viking Fund|Rhodes-Livingstone|International African Institute|Musée de l.Homme|Bernice P\. Bishop|Bishop Mus|Bur\. Amer\. Ethn|Amer\. Anth|Anth\. Rec|Roy\. Anth|Southw\. Journ|Royal Anthropological|Institut d.Ethnologie|Travaux et Mémoires'),
    ('professional', 'medium', r'American Anthropologist|Journal of the Royal Anthropological|\bAfrica\b|\bOceania\b|\bEthnology\b|Southwestern Journal of Anthropology|Zeitschrift f[üu]r Ethnologie|Baessler|Man\b|L.Homme|Journal de la Soci[ée]t[ée] des (Africanistes|Am[ée]ricanistes|Oc[ée]anistes)|American Ethnologist|Ethnos|Folk|Sociologus|Anthropologica|University Press|Universit|Anthropolog|Ethnolog|Ethnograph|Völkerkunde|Volkenkunde|Kinship|Social Organization|Social Structure'),
]
RX = [(t, c, re.compile(p, re.I)) for t, c, p in RULES]


ABBR = {}
if os.path.exists('data/sources/journal_abbrev.csv'):
    ABBR = {r['abbrev']: r['full'] for r in csv.DictReader(open('data/sources/journal_abbrev.csv')) if r['full']}


def author_type(r):
    if r.get('entry_type') == 'phdthesis':
        return 'professional', 'high', 'phdthesis'
    blob = ' | '.join(r.get(k, '') for k in ('author', 'title', 'journal', 'booktitle', 'publisher', 'address', 'school'))
    blob += ' | ' + ABBR.get(r.get('journal', ''), '') + ' | ' + ABBR.get(r.get('booktitle', ''), '')
    for t, c, rx in RX:
        m = rx.search(blob)
        if m:
            if t == 'colonial' and 'Government Print' in m.group(0) and 'Washington' in blob:
                return 'professional', 'medium', 'US GPO (Smithsonian/BAE)'
            y = year(r.get('year'))
            if t == 'professional' and c == 'medium' and y and y < 1890:
                c = 'low'  # anthropology barely existed as a profession; likely a traveller, officer or missionary
            return t, c, m.group(0)
    return 'unknown', '', ''


types = {}
with open(OUT + 'source_types.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['key', 'year', 'author', 'title', 'type', 'confidence', 'cue'])
    for k, r in src.items():
        t, c, cue = author_type(r)
        types[k] = t
        w.writerow([k, r['year'], r['author'], r['title'][:150], t, c, cue])


def surname(a):
    a = (a or '').strip()
    if not a:
        return ''
    first = re.split(r'\s+and\s+|;', a)[0]
    return first.split(',')[0].strip().lower()


# coding publication year for each data point
def coded_year(s):
    if not s:
        return None
    if s.startswith('EthnographicAtlas_1967'):
        return 1967
    return year(s)


# ---------- per data point ----------
per_soc = collections.defaultdict(lambda: {'n': 0, 'n0': 0, 'n1': 0, 'keys': set(), 'anach': 0, 'coded_known': 0})
sole_author_dp = collections.Counter()
sole_author_soc = collections.defaultdict(set)
author_socs = collections.defaultdict(set)
anach_total = coded_total = 0
for x in data:
    keys = [k for k in (x['Source'] or '').split(';') if k]
    p = per_soc[x['Soc_ID']]
    p['n'] += 1
    p['keys'].update(keys)
    if not keys:
        p['n0'] += 1
    authors = {surname(src[k]['author']) for k in keys if k in src}
    for a in authors:
        if a:
            author_socs[a].add(x['Soc_ID'])
    if len(keys) == 1:
        p['n1'] += 1
    if len(authors) == 1 and keys:
        a = next(iter(authors))
        sole_author_dp[a] += 1
    cy = coded_year(x['source_coded_data'])
    if cy and keys:
        coded_total += 1
        p['coded_known'] += 1
        ys = [year(src[k]['year']) for k in keys if k in src]
        ys = [y for y in ys if y]
        if any(y > cy + 1 for y in ys):  # cites a source published after this value was coded
            p['anach'] += 1
            anach_total += 1

# societies resting on one author
soc_author = {}
for sid, p in per_soc.items():
    au = {surname(src[k]['author']) for k in p['keys'] if k in src} - {''}
    soc_author[sid] = au
    if len(au) == 1:
        sole_author_soc[next(iter(au))].add(sid)

# ---------- per society profile ----------
rows = []
for sid, s in socs.items():
    p = per_soc.get(sid, {'n': 0, 'n0': 0, 'n1': 0, 'keys': set(), 'anach': 0, 'coded_known': 0})
    ks = sorted(p['keys'])
    ys = sorted(y for y in (year(src[k]['year']) for k in ks if k in src) if y)
    fy = year(s['main_focal_year'])
    tc = collections.Counter(types.get(k, 'unknown') for k in ks)
    med = statistics.median(ys) if ys else None
    rows.append({
        'soc_id': sid, 'society': s['Name'], 'region': s['region'], 'focal_year': fy or '',
        'n_datapoints': p['n'], 'n_sources': len(ks), 'n_authors': len(soc_author.get(sid, ())),
        'share_dp_no_source': round(p['n0'] / p['n'], 3) if p['n'] else '',
        'share_dp_one_source': round(p['n1'] / p['n'], 3) if p['n'] else '',
        'first_source_year': ys[0] if ys else '', 'median_source_year': med if med is not None else '',
        'last_source_year': ys[-1] if ys else '',
        'gap_median_minus_focal': round(med - fy) if (med is not None and fy) else '',
        'share_dp_sources_postdate_coding': round(p['anach'] / p['coded_known'], 3) if p['coded_known'] else '',
        'n_missionary': tc['missionary'], 'n_colonial': tc['colonial'], 'n_traveller': tc['traveller'],
        'n_professional': tc['professional'], 'n_compilation': tc['compilation'], 'n_unknown_type': tc['unknown'],
        'sole_author': next(iter(soc_author[sid])) if len(soc_author.get(sid, ())) == 1 else '',
        'hraf_id': s['HRAF_ID'],
    })
with open(OUT + 'society_source_profile.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# ---------- author concentration ----------
with open(OUT + 'author_concentration.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['author_surname', 'n_societies_cited', 'n_societies_sole_author', 'n_datapoints_sole_author', 'sole_societies'])
    for a, n in sorted(sole_author_dp.items(), key=lambda kv: -kv[1]):
        w.writerow([a, len(author_socs[a]), len(sole_author_soc[a]), n,
                    ';'.join(socs[s]['Name'] for s in sorted(sole_author_soc[a]))[:300]])

# ---------- contested works ----------
CONTESTED = {
    'mead1928': 'Mead, Coming of Age in Samoa (Freeman 1983 controversy)',
    'mead1935': 'Mead, Sex and Temperament (Arapesh; disputed by Fortune and later fieldworkers)',
    'mead194049': 'Mead, The Mountain Arapesh', 'mead1950a': 'Mead, Arapesh',
    'chagnon1967': 'Chagnon, Yanomamo (Tierney 2000 / AAA inquiry; violence debate)',
    'chagnon1968a': 'Chagnon, Yanomamo', 'chagnon1968b': 'Chagnon, Yanomamo: The Fierce People',
    'turnbull1961': 'Turnbull, The Forest People (romanticised account; critiques)',
    'turnbull1965b': 'Turnbull, Mbuti', 'turnbull1965c': 'Turnbull, Mbuti', 'turnbull1983': 'Turnbull, Mbuti',
    'fortune1932b': 'Fortune, Sorcerers of Dobu (Benedict\'s "paranoid" Dobu; reanalyses)',
    'malinowski1921': 'Malinowski, Trobriand economics (Weiner\'s restudy: women\'s wealth omitted)',
    'thomas1959': 'E. M. Thomas, The Harmless People (!Kung; "harmless" image disputed by homicide data)',
}
with open(OUT + 'contested_works.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['key', 'note', 'soc_id', 'society', 'n_datapoints_citing', 'n_datapoints_sole_source_author'])
    for k, note in CONTESTED.items():
        cite = collections.Counter(); sole = collections.Counter()
        for x in data:
            keys = [y for y in (x['Source'] or '').split(';') if y]
            if k in keys:
                cite[x['Soc_ID']] += 1
                if len({surname(src[y]['author']) for y in keys if y in src}) == 1:
                    sole[x['Soc_ID']] += 1
        for sid, n in cite.items():
            w.writerow([k, note, sid, socs[sid]['Name'], n, sole[sid]])

# ---------- summary ----------
tot = len(data)
print('societies whose data points all cite one identical list',
      sum(1 for sid in per_soc if len({x['Source'] for x in data if x['Soc_ID'] == sid and x['Source']}) <= 1))
print('societies citing post-coding sources', sum(1 for p in per_soc.values() if p['anach']))
print('data points', tot, 'societies', len(socs), 'references', len(src))
print('dp with 0 sources', sum(p['n0'] for p in per_soc.values()), 'with 1', sum(p['n1'] for p in per_soc.values()))
print('type counts (refs)', collections.Counter(types.values()).most_common())
print('societies with a single author', sum(1 for a in soc_author.values() if len(a) == 1),
      'with zero', sum(1 for a in soc_author.values() if len(a) == 0))
print('dp with a coding date and sources', coded_total, 'cite a source published after coding', anach_total)
gaps = [r['gap_median_minus_focal'] for r in rows if r['gap_median_minus_focal'] != '']
print('gap median', statistics.median(gaps), 'share >=30y', round(sum(g >= 30 for g in gaps) / len(gaps), 3),
      'share <=-30y', round(sum(g <= -30 for g in gaps) / len(gaps), 3))
