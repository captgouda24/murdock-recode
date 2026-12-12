"""Combine HathiTrust and Internet Archive matches into the best available text per reference and per society.

A candidate is "good" if its title score is at least 90, its author score at least 80 (books and
other non-articles) and its year is within 2 years of the reference. Journal articles are skipped
until journal volumes are matched (see journal_abbrev.csv).

Status per reference, best first:
  open           full text openly downloadable: HathiTrust full view (pd, pdus, cc-*), or an
                 Internet Archive item outside the lending collections and outside the Digital
                 Library of India
  open_dli       openly downloadable only from Digital Library of India uploads (in.ernet.dli.*),
                 whose copyright status is unreliable; counted as open only if published <= 1930
  restricted     scanned, but in copyright or lending-only (HathiTrust ic/und, IA controlled lending)
  not_found      no good match
  article_pending  journal article, to be matched to a journal volume
  unpublished    no year; mostly field notes and correspondence

Outputs: data/sources/source_availability.csv and data/sources/society_availability.csv
"""
import collections, csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = ROOT / "data" / "sources"
LEND = {"inlibrary", "printdisabled", "lendinglibrary", "internetarchivebooks"}
OPEN_RIGHTS = {"pd", "pdus", "cc-zero", "cc-by-4.0", "cc-by-3.0", "cc-by-nc-nd-4.0", "cc-by-nc-4.0", "cc-by-nc-sa-4.0"}


def good(r):
    try:
        return (float(r["title_score"] or 0) >= 90 and float(r["author_score"] or 0) >= 80
                and r["year_diff"] != "" and int(r["year_diff"]) <= 2)
    except ValueError:
        return False


coll = {}
for line in open(S / "raw" / "ia_responses.jsonl", encoding="utf-8"):
    for d in json.loads(line)["docs"]:
        c = d.get("collection", [])
        coll[d["identifier"]] = set(c if isinstance(c, list) else [c])

rank = {"open": 0, "open_dli": 1, "restricted": 2}
best = {}


def offer(key, status, where, ident, title, rights):
    if key not in best or rank[status] < rank[best[key][0]]:
        best[key] = (status, where, ident, title, rights)


for r in csv.DictReader(open(S / "matches_hathi.csv", encoding="utf-8")):
    if r["entry_type"] == "article" or r["rank"] == "0" or not good(r):
        continue
    st = "open" if r["access"] == "allow" and r["rights"] in OPEN_RIGHTS else "restricted"
    offer(r["key"], st, "hathitrust", r["htid"], r["ht_title"], r["rights"])

for r in csv.DictReader(open(S / "matches_ia.csv", encoding="utf-8")):
    if r["entry_type"] == "article" or r["rank"] == "0" or not good(r):
        continue
    ident = r["ia_identifier"]
    if coll.get(ident, set()) & LEND:
        st = "restricted"
    elif ident.startswith("in.ernet.dli"):
        st = "open_dli"
    else:
        st = "open"
    offer(r["key"], st, "internetarchive", ident, r["ia_title"], "lending" if st == "restricted" else "")

src = list(csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8")))
status = {}
with open(S / "source_availability.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["key", "entry_type", "year", "copyright_class", "status", "usable", "where", "identifier", "matched_title", "rights", "n_societies", "n_datapoints"])
    for s in src:
        k = s["key"]
        if s["entry_type"] == "article":
            st, b = "article_pending", None
        elif k in best:
            st, b = best[k][0], best[k]
        elif s["copyright_class"] == "unknown":
            st, b = "unpublished", None
        else:
            st, b = "not_found", None
        usable = st == "open" or (st == "open_dli" and s["copyright_class"] == "pd_us")
        status[k] = (st, usable)
        w.writerow([k, s["entry_type"], s["year"], s["copyright_class"], st, int(usable)] + (list(b[1:]) if b else ["", "", "", ""]) + [s["n_societies"], s["n_datapoints"]])

per = collections.defaultdict(lambda: collections.Counter())
meta = {}
for r in csv.DictReader(open(S / "ea_society_sources.csv", encoding="utf-8")):
    st, usable = status[r["key"]]
    n = int(r["n_datapoints"])
    c = per[r["soc_id"]]
    c["refs"] += 1; c["pts"] += n
    c["usable_refs"] += usable; c["usable_pts"] += n * usable
    c["article_refs"] += st == "article_pending"
    meta[r["soc_id"]] = (r["society"], r["region"], r["main_focal_year"], r["hraf_id"])
with open(S / "society_availability.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["soc_id", "society", "region", "main_focal_year", "hraf_id", "n_refs", "n_usable_refs", "n_article_refs", "share_datapoints_usable"])
    for sid, c in sorted(per.items()):
        w.writerow([sid, *meta[sid], c["refs"], c["usable_refs"], c["article_refs"], round(c["usable_pts"] / c["pts"], 3) if c["pts"] else 0])

print("references by status:", collections.Counter(v[0] for v in status.values()))
print("usable references:", sum(v[1] for v in status.values()))
socs = list(csv.DictReader(open(S / "society_availability.csv", encoding="utf-8")))
sh = [float(r["share_datapoints_usable"]) for r in socs]
print("societies:", len(socs), "| any usable source:", sum(1 for r in socs if int(r["n_usable_refs"]) > 0),
      "| >=50% of datapoints from usable sources:", sum(x >= .5 for x in sh), "| 100%:", sum(x == 1 for x in sh))
