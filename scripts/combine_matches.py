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
import collections, csv, json, pathlib, re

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

# Verified container/reprint candidates (data/sources/candidates_verified.csv)
VER = S / "candidates_verified.csv"
how = {}
if VER.exists():
    for r in csv.DictReader(open(VER, encoding="utf-8")):
        if r["verdict"] not in ("contains", "same_work", "same_work_other_edition") or r["confidence"] not in ("high", "medium"):
            continue
        if r["cand_source"] == "hathitrust":
            st = "open" if r["cand_rights"] in OPEN_RIGHTS else "restricted"
        else:
            ident = r["cand_id"]
            st = "restricted" if coll.get(ident, set()) & LEND else ("open_dli" if ident.startswith("in.ernet.dli") else "open")
        before = best.get(r["key"])
        offer(r["key"], st, r["cand_source"], r["cand_id"], r["cand_title"], r["cand_rights"])
        if best.get(r["key"]) is not before:
            how[r["key"]] = r["verdict"]

# Journal articles: the HathiTrust journal volume for the article's year, preferring a volume-number hit
srcmeta = {r["key"]: r for r in csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8"))}
art = {}
for r in csv.DictReader(open(S / "matches_hathi.csv", encoding="utf-8")):
    if r["entry_type"] != "article" or r["rank"] == "0":
        continue
    try:
        ok = float(r["title_score"] or 0) >= 90 and r["year_diff"] != "" and int(r["year_diff"]) <= 1
    except ValueError:
        ok = False
    if not ok:
        continue
    vol = srcmeta[r["key"]]["volume"].split("-")[0].strip()
    volhit = bool(vol) and bool(re.search(r"\b(v|vol|t|bd|jahrg|no)\.?\s*0*" + re.escape(vol) + r"\b", r["description"], re.I))
    st = "open" if r["access"] == "allow" and r["rights"] in OPEN_RIGHTS else "restricted"
    cand = (volhit, st == "open")
    if r["key"] not in art or cand > art[r["key"]][0]:
        art[r["key"]] = (cand, (st, "hathitrust", r["htid"], r["ht_title"] + " " + r["description"], r["rights"]))
for k, (cand, b) in art.items():
    best[k] = b
    how[k] = "journal_volume" + ("" if cand[0] else "_year_only")

# Copyright: renewals (data/sources/renewals.csv) and US government works
ren = {}
if (S / "renewals.csv").exists():
    ren = {r["key"]: r["pd_status"] for r in csv.DictReader(open(S / "renewals.csv", encoding="utf-8"))}
USGOV = re.compile(r"bureau of american ethnology|bur\.? amer\.? ethn|smithsonian|u\.? ?s\.? national museum|"
                   r"united states (department|government|national)|government printing office|washington: gpo", re.I)


def public_ok(s):
    if s["copyright_class"] == "pd_us":
        return True
    blob = " ".join(s[c] for c in ("journal", "publisher", "booktitle", "address"))
    if s["copyright_class"] in ("maybe_pd", "in_copyright") and USGOV.search(blob):
        return True
    return ren.get(s["key"]) == "pd_unrenewed_us"


src = list(csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8")))
status = {}
with open(S / "source_availability.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["key", "entry_type", "year", "copyright_class", "status", "usable", "public_domain_us", "scanned_but_marked_restricted_though_pd", "how", "where", "identifier", "matched_title", "rights", "n_societies", "n_datapoints"])
    for s in src:
        k = s["key"]
        if k in best:
            st, b = best[k][0], best[k]
        elif s["entry_type"] == "article":
            st, b = "not_found", None
        elif s["copyright_class"] == "unknown":
            st, b = "unpublished", None
        else:
            st, b = "not_found", None
        pdok = public_ok(s)
        usable = st == "open" or (st == "open_dli" and pdok)
        legal_pd_scan = st == "restricted" and pdok
        status[k] = (st, usable)
        w.writerow([k, s["entry_type"], s["year"], s["copyright_class"], st, int(usable), int(pdok), int(legal_pd_scan), how.get(k, "")] + (list(b[1:]) if b else ["", "", "", ""]) + [s["n_societies"], s["n_datapoints"]])

per = collections.defaultdict(lambda: collections.Counter())
meta = {}
for r in csv.DictReader(open(S / "ea_society_sources.csv", encoding="utf-8")):
    st, usable = status[r["key"]]
    n = int(r["n_datapoints"])
    c = per[r["soc_id"]]
    c["refs"] += 1; c["pts"] += n
    c["usable_refs"] += usable; c["usable_pts"] += n * usable
    c["article_refs"] += r["key"] in art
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
