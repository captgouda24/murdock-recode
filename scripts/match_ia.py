"""Search the Internet Archive for each EA source reference.

Books, theses, incollections and inbooks: search by title words and author surname, then score
candidates with fuzzy title, author and year matching. Articles: search for the journal volume
(journal name and year) that contains the article.

Raw API responses are appended to data/sources/raw/ia_responses.jsonl, which also serves as the
resume cache. Scored candidates go to data/sources/matches_ia.csv (the top 5 per reference).

Usage: nice -n 19 python3 scripts/match_ia.py [--workers 4] [--limit N]
"""
import argparse, csv, json, pathlib, re, threading, time, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from rapidfuzz import fuzz

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "sources" / "ea_sources.csv"
RAW = ROOT / "data" / "sources" / "raw" / "ia_responses.jsonl"
OUT = ROOT / "data" / "sources" / "matches_ia.csv"
API = "https://archive.org/advancedsearch.php"
FIELDS = ["identifier", "title", "creator", "date", "year", "volume", "language", "collection", "publisher"]
STOP = set("the a an of and in on to for with from by at des der die das und le la les du de et en im zur zum den dem el los las y".split())
lock = threading.Lock()


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[{}\\]", "", s)
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


def words(s, n=7):
    return [w for w in norm(s).split() if w not in STOP and len(w) > 2][:n]


def surname(author):
    a = (author or "").split(" and ")[0]
    a = a.split(",")[0] if "," in a else (a.split()[-1] if a.split() else "")
    return norm(a).split()[-1] if norm(a).split() else ""


def query_for(r):
    if r["entry_type"] == "article":
        j = words(r["journal"], 6)
        if not j or not r["year"][:4].isdigit():
            return None
        y = int(r["year"][:4])
        return f'mediatype:texts AND title:({" AND ".join(j)}) AND year:[{y-1} TO {y+1}]'
    title = r["booktitle"] if r["entry_type"] == "incollection" and r["booktitle"] else r["title"]
    t = words(title, 6)
    if not t:
        return None
    q = f'mediatype:texts AND title:({" AND ".join(t)})'
    sn = surname(r["author"] or r["editor"])
    return q + (f" AND creator:({sn})" if sn and r["entry_type"] != "incollection" else "")


def fetch(q, rows=25):
    params = [("q", q), ("rows", rows), ("output", "json")] + [("fl[]", f) for f in FIELDS]
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                return json.load(resp)["response"]["docs"]
        except Exception as e:
            err = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"IA query failed: {err}")


def flat(v):
    return "; ".join(v) if isinstance(v, list) else str(v or "")


def score(r, d):
    y = r["year"][:4]
    dy = flat(d.get("year")) or flat(d.get("date"))[:4]
    ydiff = abs(int(y) - int(dy[:4])) if y.isdigit() and dy[:4].isdigit() else None
    if r["entry_type"] == "article":
        ts = fuzz.token_set_ratio(norm(r["journal"]), norm(flat(d.get("title"))))
        return ts, None, ydiff
    title = r["booktitle"] if r["entry_type"] == "incollection" and r["booktitle"] else r["title"]
    ts = fuzz.token_set_ratio(norm(title), norm(flat(d.get("title"))))
    sn = surname(r["author"] or r["editor"])
    au = fuzz.partial_ratio(sn, norm(flat(d.get("creator")))) if sn else None
    return ts, au, ydiff


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    refs = list(csv.DictReader(open(SRC, encoding="utf-8")))[: a.limit]
    RAW.parent.mkdir(parents=True, exist_ok=True)
    done = {}
    if RAW.exists():
        for line in open(RAW, encoding="utf-8"):
            j = json.loads(line)
            done[j["key"]] = j
    todo = [r for r in refs if r["key"] not in done]
    print(f"{len(refs)} refs, {len(done)} cached, {len(todo)} to query", flush=True)

    def work(r):
        q = query_for(r)
        docs = fetch(q) if q else []
        rec = {"key": r["key"], "query": q, "docs": docs, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
        with lock:
            with open(RAW, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            done[r["key"]] = rec
            if len(done) % 100 == 0:
                print(len(done), "done", flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(work, todo))

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "entry_type", "copyright_class", "rank", "ia_identifier", "ia_title", "ia_creator", "ia_year",
                    "ia_volume", "title_score", "author_score", "year_diff", "n_hits"])
        for r in refs:
            docs = done.get(r["key"], {}).get("docs", [])
            sc = sorted(((score(r, d), d) for d in docs), key=lambda x: (-(x[0][0] + (x[0][1] or 0) / 2), x[0][2] if x[0][2] is not None else 99))
            if not sc:
                w.writerow([r["key"], r["entry_type"], r["copyright_class"], 0] + [""] * 8 + [0])
            for i, ((ts, au, yd), d) in enumerate(sc[:5], 1):
                w.writerow([r["key"], r["entry_type"], r["copyright_class"], i, d.get("identifier"), flat(d.get("title"))[:200],
                            flat(d.get("creator"))[:120], flat(d.get("year")) or flat(d.get("date"))[:4], flat(d.get("volume")),
                            ts, au if au is not None else "", yd if yd is not None else "", len(docs)])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
