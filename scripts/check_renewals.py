"""Check 1931-1963 EA references against US copyright renewal records (NYPL cce-renewals, 1950-1991).

A US work first published 1931-1963 entered the public domain unless its copyright was renewed in
year 28. Foreign works are different: copyright restored under the URAA (1994) applies even without
renewal, so an unrenewed foreign work is NOT automatically public domain in the US.

Inputs:
  data/sources/ea_sources.csv
  a clone of https://github.com/NYPL/cce-renewals (path given as the first argument)
Output: data/sources/renewals.csv with columns:
  key, year, us_published (yes/no/unknown, from the place of publication or the journal),
  renewed (1 if a renewal matches on author surname and title or journal, else 0),
  renewal_id, renewal_title, renewal_author, renewal_odat, score, pd_status
pd_status: pd_unrenewed_us | renewed | foreign_unrenewed | unknown_place_unrenewed

Usage: python3 scripts/check_renewals.py /path/to/cce-renewals
"""
import collections, csv, glob, pathlib, re, sys, unicodedata
from rapidfuzz import fuzz

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = ROOT / "data" / "sources"
US_PLACES = re.compile(r"\b(new york|n\.? ?y\.?|chicago|boston|philadelphia|washington|berkeley|los angeles|new haven|"
                       r"ann arbor|cambridge,? mass|cambridge ma|princeton|evanston|menasha|seattle|norman|albuquerque|"
                       r"santa fe|salt lake|minneapolis|madison|lincoln|baltimore|ithaca|stanford|urbana|columbus|"
                       r"austin|honolulu|indianapolis|bloomington|pittsburgh|cleveland|detroit|milwaukee|denver|"
                       r"tucson|lawrence|iowa city|st\.? louis|garden city|glencoe|hartford|providence|durham|"
                       r"chapel hill|nashville|new orleans|san francisco|portland|syracuse|rochester|buffalo|"
                       r"hamden|new brunswick|columbia|athens, ga|gainesville|tallahassee|lexington|usa|u\.s\.a)\b", re.I)
US_SERIAL = re.compile(r"(american|smithsonian|bureau of american ethnology|u\.?s\.? national museum|bishop museum|"
                       r"university of california|univ\.? calif|yale|harvard|peabody|columbia univ|field museum|"
                       r"amer\.|southw|anthropological records|viking fund|human relations area files|hraf|"
                       r"bernice p\. bishop|milwaukee|university of (washington|pennsylvania|michigan|chicago|new mexico|oklahoma|utah)|"
                       r"carnegie institution|memoirs of the american|ethnology$|ethnohistory|southwestern journal|"
                       r"journal of american folk|museum of the american indian|indian notes)", re.I)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", re.sub(r"[{}\\]", "", s)).strip()


def surname(author):
    a = (author or "").split(" and ")[0]
    a = a.split(",")[0] if "," in a else (a.split()[-1] if a.split() else "")
    t = norm(a).split()
    return t[-1] if t else ""


def main(cce):
    abbr = {r["abbrev"]: r["full"] for r in csv.DictReader(open(S / "journal_abbrev.csv", encoding="utf-8")) if r["full"]}
    refs = [r for r in csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8")) if r["copyright_class"] == "maybe_pd"]
    by_name = collections.defaultdict(list)
    by_word = collections.defaultdict(list)
    n = 0
    for f in sorted(glob.glob(str(pathlib.Path(cce) / "data" / "*.tsv"))):
        for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"):
            n += 1
            r.setdefault("title", r.get("titl", "")); r.setdefault("author", r.get("auth", ""))
            rec = (r["id"], r["title"] or "", r["author"] or "", r["odat"] or "", r["claimants"] or "")
            for w in set(norm(rec[2] + " " + rec[4]).split()):
                if len(w) > 2:
                    by_name[w].append(rec)
            tw = [w for w in norm(rec[1]).split() if len(w) > 3][:3]
            for w in tw:
                by_word[w].append(rec)
    print(n, "renewal records", flush=True)
    out = []
    for r in refs:
        y = int(r["year"][:4])
        place = r["address"] + " " + r["publisher"]
        if r["entry_type"] == "article":
            j = abbr.get(r["journal"], r["journal"])
            us = "yes" if US_SERIAL.search(j) else "no"
        else:
            us = "yes" if US_PLACES.search(place) else ("unknown" if not place.strip() else "no")
        sn = surname(r["author"] or r["editor"])
        target = norm(r["booktitle"] if r["entry_type"] == "incollection" and r["booktitle"] else r["title"])
        best = (0, None)
        cands = by_name.get(sn, []) if sn else []
        for rec in cands:
            od = rec[3][:4]
            if od.isdigit() and abs(int(od) - y) > 2:
                continue
            s = fuzz.token_set_ratio(target, norm(rec[1]))
            if s > best[0]:
                best = (s, rec)
        renewed = best[0] >= 85
        if renewed:
            st = "renewed"
        elif us == "yes":
            st = "pd_unrenewed_us"
        elif us == "no":
            st = "foreign_unrenewed"
        else:
            st = "unknown_place_unrenewed"
        rec = best[1] or ("", "", "", "", "")
        out.append([r["key"], r["year"], r["entry_type"], us, int(renewed), rec[0], rec[1][:150], rec[2][:60], rec[3],
                    round(best[0]), st])
    with open(S / "renewals.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "year", "entry_type", "us_published", "renewed", "renewal_id", "renewal_title", "renewal_author",
                    "renewal_odat", "score", "pd_status"])
        w.writerows(out)
    print(collections.Counter(o[-1] for o in out))
    print("by type:", collections.Counter((o[2] == "article", o[-1]) for o in out))


if __name__ == "__main__":
    main(sys.argv[1])
