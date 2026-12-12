"""Build Murdock's source list from the D-PLACE EA CLDF data.

Outputs:
  data/sources/ea_sources.csv          one row per cited reference (bib fields, year, copyright class, # societies, # datapoints)
  data/sources/ea_society_sources.csv  one row per (society, reference), with the society's focal year and name

Copyright class (US, as of 2026): published <= 1930 -> 'pd_us' (public domain in the US);
1931-1963 -> 'maybe_pd' (public domain only if the copyright was not renewed; HathiTrust's rights
review decides); >= 1964 -> 'in_copyright'; no year -> 'unknown'.
"""
import csv, collections, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
EA = ROOT / "data" / "dplace" / "ea"
OUT = ROOT / "data" / "sources"
OUT.mkdir(parents=True, exist_ok=True)


def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\{([^,\s]+),(.*?)\n\}", text, re.S):
        typ, key, body = m.groups()
        fields = {k.lower(): v.strip() for k, v in re.findall(r"(\w+)\s*=\s*\{(.*?)\},?\s*$", body, re.M)}
        fields["entry_type"] = typ.lower()
        entries[key] = fields
    return entries


def copyright_class(year):
    if not year or not year[:4].isdigit():
        return "unknown"
    y = int(year[:4])
    return "pd_us" if y <= 1930 else "maybe_pd" if y <= 1963 else "in_copyright"


bib = parse_bib((EA / "sources.bib").read_text(encoding="utf-8"))
soc = {r["ID"]: r for r in csv.DictReader(open(EA / "societies.csv", encoding="utf-8"))}

pairs = collections.Counter()
for r in csv.DictReader(open(EA / "data.csv", encoding="utf-8")):
    for key in filter(None, (k.strip() for k in r["Source"].split(";"))):
        pairs[(r["Soc_ID"], key)] += 1

n_soc = collections.Counter(k for (_, k) in pairs)
n_pts = collections.Counter()
for (_, k), n in pairs.items():
    n_pts[k] += n

cols = ["key", "entry_type", "author", "editor", "year", "title", "booktitle", "journal", "volume", "number",
        "pages", "publisher", "address", "school", "copyright_class", "n_societies", "n_datapoints", "in_bib"]
with open(OUT / "ea_sources.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for key in sorted(n_soc):
        e = bib.get(key, {})
        row = {c: e.get(c, "") for c in cols}
        row.update(key=key, copyright_class=copyright_class(e.get("year", "")),
                   n_societies=n_soc[key], n_datapoints=n_pts[key], in_bib=int(key in bib))
        w.writerow(row)

with open(OUT / "ea_society_sources.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["soc_id", "society", "main_focal_year", "region", "hraf_id", "key", "year", "copyright_class", "n_datapoints"])
    for (s, k), n in sorted(pairs.items()):
        e = bib.get(k, {})
        S = soc.get(s, {})
        w.writerow([s, S.get("Name", ""), S.get("main_focal_year", ""), S.get("region", ""), S.get("HRAF_ID", ""),
                    k, e.get("year", ""), copyright_class(e.get("year", "")), n])

print(len(n_soc), "references;", len(pairs), "society-reference pairs")
print(collections.Counter(copyright_class(bib.get(k, {}).get("year", "")) for k in n_soc))
