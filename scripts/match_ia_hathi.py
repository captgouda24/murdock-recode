"""Find Internet Archive copies of the open HathiTrust volumes we can't fetch from HathiTrust.

HathiTrust's Acceptable Use Policy bans scripted downloads, so for each open HathiTrust volume
(data/sources/hathi_open_volumes.csv) not already covered by our IA downloads (fetch_ia_log.csv), search
archive.org using HathiTrust's own catalogue record (title, volume description, author, date) as the target.

- IA-digitized HathiTrust volumes (ark:/13960) are mapped directly (data/sources/hathi_ark_ia_map.csv).
- Books: query title words + author surname; good = title >= 90, author >= 80, year within 2, and for
  multi-volume works the same volume (or part) as HathiTrust's.
- Journal volumes: query journal title words + year +-1, then (if still unmatched) title words + volume number,
  since IA often dates a whole series by its first year; good = word overlap >= 80 both ways, not a single-article
  item, and the volume number matches
  (IA volume field, "v. N" in the IA title, or the number in the IA item name), or overlap >= 95 and exact
  year when neither side gives a volume.
- Items in IA lending collections are flagged and never counted as good.
- IA items already held (any key in fetch_ia_log.csv) are flagged held; refs already held are skipped.

Raw responses: data/sources/raw/ia_hathi_responses.jsonl (also the resume cache). One request at a time.
Outputs: data/sources/matches_ia_hathi.csv (top 5 per volume), data/sources/hathi_remaining.csv
(volumes with no good IA copy, best first by EA datapoints, with their HathiTrust reader link).

Usage: python scripts/match_ia_hathi.py [--limit N] [--pause 2]
"""
import argparse, csv, json, pathlib, re, time, unicodedata, urllib.parse, urllib.request
from rapidfuzz import fuzz

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = ROOT / "data" / "sources"
RAW = S / "raw" / "ia_hathi_responses.jsonl"
API = "https://archive.org/advancedsearch.php"
UA = "murdock-recode research (archive.org search for HathiTrust public-domain volumes)"
FIELDS = ["identifier", "title", "creator", "date", "year", "volume", "language", "collection"]
ARTICLE_ID = re.compile(r"^(jstor-|sim_|crossref-|\d{4}v\d+i\d+p)")  # single-article items, not volumes
LEND = {"inlibrary", "printdisabled", "lendinglibrary", "internetarchivebooks"}
STOP = set("the a an of and in on to for with from by at des der die das und le la les du de et en im zur zum den dem "
           "el los las y or".split())


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


def clean_title(t):
    """HathiTrust titles carry subtitles and statements of responsibility; keep the main title."""
    t = re.split(r" / |;|:|\. By |, by ", t or "")[0]
    return t.strip(" .")


def words(s, n=6):
    return [w for w in norm(s).split() if w not in STOP and len(w) > 2 and not w.isdigit()][:n]


def surname(a):
    a = (a or "").split(";")[0]
    a = a.split(",")[0] if "," in a else (a.split()[-1] if a.split() else "")
    t = norm(a).split()
    return t[-1] if t else ""


def volnum(s):
    s = (s or "").lower()
    m = re.search(r"\b(?:v|vol|t|tome|bd|band|jahrg|jg|no|n|anno|ano|deel|aarg|pt|part)\.?\s*(\d+)", s) \
        or re.search(r"\b(\d+)(?:st|nd|rd|th)\b", s)  # "16th (1894-1895)"
    return int(m.group(1)) if m else None


def ia_vol(d, title):
    """Volume of an IA item: its volume field, "v. N" in its title, or the number in its item name."""
    iv = volnum("v " + flat(d.get("volume"))) if flat(d.get("volume")).strip() else volnum(title)
    if iv is None:  # sudannotesrecord01philuoft = v.1
        m = re.search(r"[a-z](\d{2,4})[a-z]{0,8}$", d["identifier"])
        iv = int(m.group(1)) if m and 0 < int(m.group(1)) < 300 else None
    return iv


def years(s):
    return [int(y) for y in re.findall(r"\b(1[5-9]\d\d|20[0-2]\d)\b", s or "")]


def flat(v):
    return "; ".join(map(str, v)) if isinstance(v, list) else str(v or "")


def fetch(q, rows=50):
    params = [("q", q), ("rows", rows), ("output", "json")] + [("fl[]", f) for f in FIELDS]
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)["response"]["docs"]
        except urllib.error.HTTPError as e:
            err = e
            time.sleep(30 * (attempt + 1) if e.code in (429, 503) else 2 ** attempt)
        except Exception as e:
            err = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"IA query failed: {err}")


def target(v, h):
    """One target per HathiTrust volume, from HathiTrust's catalogue row."""
    journal = "article" in v["entry_types"].split(";")
    ys = years(h["description"]) or years(h["rights_date_used"])
    title = clean_title(h["ht_title"])
    if len(words(title)) <= 2 and " / " in h["ht_title"]:  # "Bulletin / Smithsonian Institution, Bureau of ..."
        title = re.split(r";|\. By |, by ", h["ht_title"].replace(" / ", " "))[0].strip(" .")
    return {"journal": journal, "title": title, "author": h["ht_author"],
            "vol": volnum(h["description"]), "year": ys[-1] if ys else None, "desc": h["description"]}


def query(t, pas=1):
    w = words(t["title"])
    if not w:
        return None
    q = f'mediatype:texts AND title:({" AND ".join(w)})'
    if pas == 2:  # IA often dates every volume of a series by its first year, so search by volume instead
        return q + f' AND volume:({t["vol"]})'
    if t["journal"]:
        return q + (f' AND year:[{t["year"] - 1} TO {t["year"] + 1}]' if t["year"] else "")
    sn = surname(t["author"])
    return q + (f" AND creator:({sn})" if sn else "")


def score(t, d):
    title = flat(d.get("title"))
    ts = fuzz.token_set_ratio(norm(t["title"]), norm(title))
    dy = years(flat(d.get("year")) or flat(d.get("date")))
    yd = min(abs(t["year"] - y) for y in dy) if t["year"] and dy else None
    lending = bool(set(flat(d.get("collection")).split("; ")) & LEND)
    if t["journal"]:
        iv = ia_vol(d, title)
        if t["vol"] is not None and iv is not None:
            vm = "yes" if iv == t["vol"] else "no"
        else:
            vm = "unknown"
        # word overlap both ways, so "Man" doesn't match "Kingdom of Man"
        tw, iw = set(words(t["title"], 12)), set(words(title, 12))
        ts = round(100 * min(len(tw & iw) / len(tw), len(tw & iw) / len(iw) / 0.75), 1) if tw and iw else 0
        article_item = bool(ARTICLE_ID.match(d["identifier"]))
        # "n.s., v. 2" must not match the old series' v. 2, so new-series volumes need the year too
        series = bool(re.search(r"n\.\s?s\.|ser\.|new series|neue folge|n\.f\.|nouv", t["desc"].lower()))
        vol_ok = vm == "yes" and (not series or (yd is not None and yd <= 2))
        # IA may date a volume by its series' first year, but never later, and v. N can't be decades after v. 1
        if vm == "yes" and (yd is None or yd > 2):
            vol_ok = vol_ok and yd is not None and min(dy) < t["year"] and yd <= 3 * t["vol"] + 3
        if len(tw) <= 2 and not iw <= tw:  # generic short titles ("Natural history") must match exactly
            ts = min(ts, 79)
        good = ts >= 80 and not lending and not article_item and (vol_ok or (vm == "unknown" and yd == 0 and ts >= 95))
        return dict(title_score=ts, author_score="", year_diff=yd, vol_match=vm, lending=lending, good=good)
    sn = surname(t["author"])
    au = fuzz.partial_ratio(sn, norm(flat(d.get("creator")))) if sn else 0
    # multi-volume works: HathiTrust gives a volume, so the IA item must show the same one
    vm = "" if t["vol"] is None else ("yes" if ia_vol(d, title) == t["vol"] else "no/unknown")
    good = ts >= 90 and au >= 80 and yd is not None and yd <= 2 and not lending and vm in ("", "yes")
    return dict(title_score=ts, author_score=au, year_diff=yd, vol_match=vm, lending=lending, good=good)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--pause", type=float, default=2.0)
    a = ap.parse_args()

    vols = list(csv.DictReader(open(S / "hathi_open_volumes.csv", encoding="utf-8")))
    hrow = {}
    for r in csv.DictReader(open(S / "matches_hathi.csv", encoding="utf-8")):
        hrow.setdefault(r["htid"], r)
    log = [r for r in csv.DictReader(open(S / "fetch_ia_log.csv", encoding="utf-8")) if r["status"] == "uploaded_item"]
    held_keys, held_ids = {r["key"] for r in log}, {r["identifier"] for r in log}
    ark = {r["htid"]: r["ia_identifier"] for r in csv.DictReader(open(S / "hathi_ark_ia_map.csv", encoding="utf-8"))}

    todo = [v for v in vols if not all(k in held_keys for k in v["keys"].split(";"))]
    print(f"{len(vols)} open volumes; {len(todo)} not yet covered by IA downloads", flush=True)

    cache = {}  # (htid, pass) -> response record
    if RAW.exists():
        for line in open(RAW, encoding="utf-8"):
            j = json.loads(line)
            cache[(j["htid"], j.get("pass", 1))] = j
    n = 0

    def run(v, pas):
        nonlocal n
        if (v["htid"], pas) in cache or (a.limit is not None and n >= a.limit):
            return
        q = query(target(v, hrow[v["htid"]]), pas)
        docs = fetch(q, rows=100 if pas == 2 else 50) if q else []
        rec = {"htid": v["htid"], "pass": pas, "query": q, "docs": docs, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
        with open(RAW, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        cache[(v["htid"], pas)] = rec
        n += 1
        if n % 25 == 0:
            print(n, "queried", flush=True)
        time.sleep(a.pause)

    def docs_for(htid):
        return [d for p in (1, 2) for d in cache.get((htid, p), {}).get("docs", [])]

    for v in todo:
        if v["htid"] not in ark:
            run(v, 1)
    # pass 2: journal volumes with a volume number and no good match yet
    for v in todo:
        t = target(v, hrow[v["htid"]])
        if v["htid"] not in ark and t["journal"] and t["vol"] is not None \
                and not any(score(t, d)["good"] for d in docs_for(v["htid"])):
            run(v, 2)

    cols = ["htid", "keys", "entry_types", "n_datapoints", "ht_title", "ht_desc", "rank", "ia_identifier", "ia_title",
            "ia_volume", "ia_year", "title_score", "author_score", "year_diff", "vol_match", "lending", "held", "good"]
    remaining = []
    with open(S / "matches_ia_hathi.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        for v in todo:
            h = hrow[v["htid"]]
            base = dict(htid=v["htid"], keys=v["keys"], entry_types=v["entry_types"], n_datapoints=v["n_datapoints"],
                        ht_title=h["ht_title"][:150], ht_desc=h["description"])
            if v["htid"] in ark:
                ids = [i for i in ark[v["htid"]].split(";") if i]
                held = bool(set(ids) & held_ids)
                for i in ids[:1]:
                    w.writerow(dict(base, rank=1, ia_identifier=i, ia_title="(same scan: IA-digitized HathiTrust volume)",
                                    vol_match="same scan", lending=False, held=held, good=True))
                if not ids:
                    remaining.append(v)
                continue
            if (v["htid"], 1) not in cache:
                continue
            t = target(v, h)
            docs = list({d["identifier"]: d for d in docs_for(v["htid"])}.values())
            sc = [(score(t, d), d) for d in docs]
            sc.sort(key=lambda x: (not x[0]["good"], -x[0]["title_score"], x[0]["year_diff"] if x[0]["year_diff"] is not None else 99))
            for i, (s, d) in enumerate(sc[:5], 1):
                w.writerow(dict(base, rank=i, ia_identifier=d["identifier"], ia_title=flat(d.get("title"))[:150],
                                ia_volume=flat(d.get("volume")), ia_year=flat(d.get("year")) or flat(d.get("date"))[:10],
                                held=d["identifier"] in held_ids, **s))
            if not any(s["good"] for s, _ in sc):
                remaining.append(v)
    remaining.sort(key=lambda v: -int(v["n_datapoints"] or 0))
    with open(S / "hathi_remaining.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["htid", "keys", "entry_types", "n_datapoints", "ht_title", "ht_desc", "url"])
        for v in remaining:
            h = hrow[v["htid"]]
            w.writerow([v["htid"], v["keys"], v["entry_types"], v["n_datapoints"], h["ht_title"][:150], h["description"],
                        f"https://babel.hathitrust.org/cgi/pt?id={v['htid']}"])
    print(f"queried {n} this run; {len(remaining)} volumes still without a good IA copy", flush=True)


if __name__ == "__main__":
    main()
