"""Match EA source references against the HathiTrust full catalog file (hathifiles).

Streams hathi_full_YYYYMMDD.txt.gz once. Each reference has a target title: the book title, the
booktitle for an incollection, or the journal name, after journal abbreviations are expanded
(data/sources/journal_abbrev.csv, if present). A catalog row is scored only if it shares at least
two distinctive title words with the target, or all of them when the target has fewer than two.
Keeps the best 10 candidates per reference.

Download the catalog file (1.2 GB, public) from
https://www.hathitrust.org/files/hathifiles/hathi_full_20261201.txt.gz
(SHA-256 0a5f60e9a9d332cb90c7ecb985be467adc8b381592a03a49a41a05826bb756f8).

Usage: nice -n 19 python3 scripts/match_hathi.py /path/to/hathi_full_20261201.txt.gz
Output: data/sources/matches_hathi.csv
"""
import collections, csv, gzip, heapq, pathlib, re, sys, unicodedata
from rapidfuzz import fuzz

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "sources" / "ea_sources.csv"
ABBR = ROOT / "data" / "sources" / "journal_abbrev.csv"
OUT = ROOT / "data" / "sources" / "matches_hathi.csv"
COLS = ["htid", "access", "rights", "ht_bib_key", "description", "source", "source_bib_num", "oclc_num", "isbn", "issn",
        "lccn", "title", "imprint", "rights_reason_code", "rights_timestamp", "us_gov_doc_flag", "rights_date_used",
        "pub_place", "lang", "bib_fmt", "collection_code", "content_provider_code", "responsible_entity_code",
        "digitization_agent_code", "access_profile_code", "author"]
STOP = set("the a an of and in on to for with from by at des der die das und le la les du de et en im zur zum den dem el los las y "
           "journal journ society soc bulletin bull review revue proceedings proc annual report reports publications publ "
           "papers studies vol volume series new".split())


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", re.sub(r"[{}\\]", "", s)).strip()


def sig(s):
    return [w for w in norm(s).split() if w not in STOP and len(w) > 2 and not w.isdigit()]


def surname(author):
    a = (author or "").split(" and ")[0]
    a = a.split(",")[0] if "," in a else (a.split()[-1] if a.split() else "")
    t = norm(a).split()
    return t[-1] if t else ""


def main(path):
    abbr = {}
    if ABBR.exists():
        abbr = {r["abbrev"]: r["full"] for r in csv.DictReader(open(ABBR, encoding="utf-8")) if r["full"]}
    refs = list(csv.DictReader(open(SRC, encoding="utf-8")))
    targets = {}
    for r in refs:
        if r["entry_type"] == "article":
            t = abbr.get(r["journal"], r["journal"])
        elif r["entry_type"] == "incollection" and r["booktitle"]:
            t = r["booktitle"]
        else:
            t = r["title"]
        w = list(dict.fromkeys(sig(t)))[:8]
        if w:
            targets[r["key"]] = (r, t, norm(t), w, surname(r["author"] or r["editor"]))
    index = collections.defaultdict(set)
    for k, (_, _, _, w, _) in targets.items():
        for x in w:
            index[x].add(k)
    best = collections.defaultdict(list)
    n = 0
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            n += 1
            if n % 2_000_000 == 0:
                print(n, "rows", flush=True)
            row = line.rstrip("\n").split("\t")
            if len(row) < 26:
                continue
            title = row[11]
            tw = set(sig(title))
            hits = collections.Counter(k for x in tw for k in index.get(x, ()))
            for k, c in hits.items():
                r, t, tn, w, sn = targets[k]
                if c < min(2, len(w)):
                    continue
                ts = fuzz.token_set_ratio(tn, norm(title.split(" / ")[0]))
                if ts < 70:
                    continue
                au = fuzz.partial_ratio(sn, norm(row[25])) if sn and r["entry_type"] != "article" else 0
                yr = re.findall(r"\b1[5-9]\d\d\b|\b20[0-2]\d\b", row[4] + " " + row[16] + " " + row[12])
                y = int(r["year"][:4]) if r["year"][:4].isdigit() else None
                yd = min((abs(int(v) - y) for v in yr), default=None) if y else None
                s = ts + au / 2 - (min(yd, 10) * 2 if yd is not None else 10)
                item = (s, n, [k, row[0], row[1], row[2], row[13], row[15], title[:200], row[4], row[12][:100],
                               row[16], row[18], row[25][:80], round(ts), round(au), yd if yd is not None else ""])
                h = best[k]
                if len(h) < 10:
                    heapq.heappush(h, item)
                elif s > h[0][0]:
                    heapq.heapreplace(h, item)
    print(n, "rows total", flush=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "entry_type", "copyright_class", "rank", "htid", "access", "rights", "rights_reason", "us_gov_doc",
                    "ht_title", "description", "imprint", "rights_date_used", "lang", "ht_author", "title_score",
                    "author_score", "year_diff", "score"])
        for r in refs:
            items = sorted(best.get(r["key"], []), reverse=True)
            if not items:
                w.writerow([r["key"], r["entry_type"], r["copyright_class"], 0] + [""] * 15)
            for i, (s, _, it) in enumerate(items, 1):
                w.writerow([it[0], r["entry_type"], r["copyright_class"], i] + it[1:] + [round(s, 1)])
    print("wrote", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
