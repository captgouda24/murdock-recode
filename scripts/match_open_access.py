"""Look for open copies of EA sources that are still not_found or restricted.

Services (all queried politely: one request at a time, ~1 s apart, generic User-Agent):
  openalex  - api.openalex.org works search; open_access / best_oa_location (covers Crossref DOIs and Persee's 10.3406 DOIs)
  europeana - api.europeana.eu search (public demo key), TEXT items with an open rights statement
  delpher   - jsru.kb.nl SRU, Dutch books collection (DTS_document), for sources that look Dutch

Raw responses are cached in data/sources/raw/oa_<service>.jsonl (one line per query; re-runs reuse the cache).
Output: data/sources/matches_open_access.csv (best candidate per reference and service, with scores and an
`open` flag) and a summary printed to stdout. Match rule as before: title >= 90, author >= 80, year within 2.
"""
import csv, json, re, sys, time, unicodedata, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from rapidfuzz import fuzz

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "data/sources"
UA = "murdock-recode-source-matcher/0.1 (research; python-urllib)"
EUROPEANA_KEY = "api2demo"  # Europeana's documented public demo key
OPEN_RIGHTS = re.compile(r"publicdomain|/mark/|zero|creativecommons\.org/licenses/by(-sa)?/|InC-EDU|NoC-", re.I)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


def surname(a):
    a = (a or "").split(" and ")[0]
    return norm(a.split(",")[0] if "," in a else a.split()[-1] if a.split() else "")


class Cache:
    def __init__(self, name):
        self.path = S / "raw" / f"oa_{name}.jsonl"
        self.d = {}
        if self.path.exists():
            for l in open(self.path, encoding="utf-8"):
                r = json.loads(l); self.d[r["q"]] = r["resp"]
        self.f = open(self.path, "a", encoding="utf-8")

    def get(self, url, parse):
        if url in self.d:
            return self.d[url]
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=40) as r:
                    body = r.read().decode("utf-8", "replace")
                resp = parse(body)
                break
            except Exception as e:
                if getattr(e, "code", None) in (400, 404):
                    resp = {"error": str(e)}; break
                time.sleep(5 * (attempt + 1)); resp = {"error": str(e)}
        time.sleep(1.0)
        self.d[url] = resp
        self.f.write(json.dumps({"q": url, "resp": resp}, ensure_ascii=False) + "\n"); self.f.flush()
        return resp


def score(ref, title, authors, year):
    t = max(fuzz.token_set_ratio(norm(ref["title"]), norm(title)), fuzz.ratio(norm(ref["title"]), norm(title)))
    sn = surname(ref["author"] or ref["editor"])
    a = max([fuzz.partial_ratio(sn, norm(x)) for x in authors] or [0]) if sn else 0
    try:
        yd = abs(int(ref["year"][:4]) - int(str(year)[:4]))
    except Exception:
        yd = 99
    return t, a, yd


def good(t, a, yd):
    return t >= 90 and a >= 80 and yd <= 2


def q_openalex(c, ref):
    title = re.sub(r"[,:|!]", " ", ref["title"])[:200]
    try:
        y = int(ref["year"][:4]); yf = f",publication_year:{y-2}-{y+2}"
    except Exception:
        yf = ""
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"filter": f"title.search:{title}{yf}", "per-page": "5",
         "select": "id,doi,display_name,publication_year,authorships,open_access,best_oa_location,primary_location"})
    r = c.get(url, lambda b: json.loads(b).get("results", []))
    out = []
    for w in (r if isinstance(r, list) else []):
        au = [x.get("author", {}).get("display_name", "") for x in w.get("authorships", [])]
        oa = w.get("open_access") or {}
        loc = w.get("best_oa_location") or {}
        prim = w.get("primary_location") or {}
        src = ((loc or prim).get("source") or {}).get("display_name", "")
        out.append(dict(title=w.get("display_name") or "", authors=au, year=w.get("publication_year"),
                        url=loc.get("pdf_url") or loc.get("landing_page_url") or oa.get("oa_url") or w.get("doi") or w["id"],
                        rights=(loc.get("license") or "") + (f" oa_status={oa.get('oa_status')}" if oa else ""),
                        open=bool(oa.get("is_oa")), ident=w.get("doi") or w["id"], host=src))
    return out


def q_europeana(c, ref):
    q = " ".join(norm(ref["title"]).split()[:10])  # fielded title:/who: queries return nothing on this API
    url = "https://api.europeana.eu/record/v2/search.json?" + urllib.parse.urlencode(
        {"wskey": EUROPEANA_KEY, "query": q, "qf": "TYPE:TEXT", "rows": "5", "profile": "standard"})
    r = c.get(url, lambda b: json.loads(b).get("items", []))
    out = []
    for it in (r if isinstance(r, list) else []):
        rights = " ".join(it.get("rights", []))
        yr = (it.get("year") or [""])[0]
        out.append(dict(title=(it.get("title") or [""])[0], authors=it.get("dcCreator", []), year=yr,
                        url=(it.get("edmIsShownAt") or it.get("guid") and [it["guid"]] or [""])[0],
                        rights=rights, open=bool(OPEN_RIGHTS.search(rights)), ident=it.get("id", ""),
                        host=(it.get("dataProvider") or [""])[0]))
    return out


DC = "{http://purl.org/dc/elements/1.1/}"


def parse_sru(body):
    root = ET.fromstring(body)
    recs = []
    for rec in root.iter("{http://www.loc.gov/zing/srw/}recordData"):
        g = lambda tag: [e.text or "" for e in rec.iter(DC + tag)]
        recs.append({"title": g("title"), "creator": g("creator"), "date": g("date"), "identifier": g("identifier"),
                     "rights": g("rights")})
    return recs


def q_delpher(c, ref):
    words = " ".join(norm(ref["title"]).split()[:8])
    url = "https://jsru.kb.nl/sru/sru?" + urllib.parse.urlencode(
        {"version": "1.2", "operation": "searchRetrieve", "x-collection": "DTS_document",
         "query": f'dc.title all "{words}"', "maximumRecords": "5"})
    r = c.get(url, parse_sru)
    out = []
    for x in (r if isinstance(r, list) else []):
        ids = [i for i in x["identifier"] if i.startswith("http")]
        out.append(dict(title=(x["title"] or [""])[0], authors=x["creator"], year=(x["date"] or [""])[0][:4],
                        url=ids[0] if ids else "", rights=" ".join(x["rights"]) or "Delpher (KB) open book collection",
                        open=True, ident=(x["identifier"] or [""])[0], host="Delpher / KB"))
    return out


DUTCH = re.compile(r"\b(de|het|een|van|der|en|op|in|bij|over|naar)\b.*\b(de|het|van|der|en)\b|nederland|indie|suriname|"
                   r"curacao|batavia|leiden|amsterdam|'s-gravenhage|den haag|utrecht|groningen|haarlem|bijdragen|tijdschrift|"
                   r"verhandelingen|mededeelingen|mededelingen", re.I)


REVIEW_HOSTS = re.compile(r"cas-sca\.journals|dukeupress\.edu/hahr|journals\.sta\.uwi|pngagriculture|persee\.fr/doc/(pop|reco|ephe|homme|rfsoc|ahess|tiers|outre|caf)_", re.I)


def classify(r, ref):
    """Rule-based check of a good, open match; '' for rows that are not good+open.
    yes = an open copy of the work itself; review = the hit is a review of the work; not_open = the link needs a
    subscription (eHRAF) or is a JSTOR DOI whose open status OpenAlex can't vouch for; check = look by hand."""
    if r["good"] != "1" or r["open"] != "1":
        return ""
    u, t = r["url"], r["matched_title"]
    if "ehraf" in u:
        return "not_open"
    if re.search(r"book review", t, re.I) or re.search(r"\s[—-]\s", t[:60]) and ref.get("entry_type") != "article":
        return "review"
    if ref.get("entry_type") in ("book", "misc", "phdthesis") and (REVIEW_HOSTS.search(u) or "10.2307" in u):
        return "review"
    if "10.2307" in u or "jstor" in u:
        return "not_open"
    if re.search(r"hdl\.handle\.net/2027/|biodiversitylibrary|persee\.fr|repository\.si\.edu|10\.4095/|escholarship|"
                 r"10\.7302/|10\.6082/|ecommons|openresearch-repository|oapen|zenodo|digitalcommons|scholarworks|"
                 r"evols|hdl\.handle\.net/10524|revistas\.icanh|brill\.com/downloadpdf|eprints\.ucm|dipot|"
                 r"museu-goeldi|paradisec|10\.4225/|muse\.jhu\.edu/pub/.*/oa_|journalhosting\.ucalgary|"
                 r"onlinelibrary\.wiley\.com/doi/pdfdirect|ir\.library\.oregonstate|gallica|onb\.ac\.at|brema|rcin", u, re.I):
        return "yes"
    return "check"


def main():
    src = {r["key"]: r for r in csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8"))}
    av = {r["key"]: r for r in csv.DictReader(open(S / "source_availability.csv", encoding="utf-8"))}
    targets = [src[k] for k, a in av.items() if a["status"] in ("not_found", "restricted") and k in src and src[k]["title"]]
    targets.sort(key=lambda r: -int(r["n_datapoints"] or 0))
    only = sys.argv[1:] or ["openalex", "europeana", "delpher"]
    rows = []
    for svc, fn in (("openalex", q_openalex), ("europeana", q_europeana), ("delpher", q_delpher)):
        if svc not in only:
            continue
        c = Cache(svc)
        for n, ref in enumerate(targets):
            if svc == "europeana" and ref["entry_type"] == "article":
                continue  # Europeana holds books and manuscripts, rarely single articles
            if svc == "delpher" and not (DUTCH.search(ref["title"] + " " + ref["address"] + " " + ref["journal"])
                                         or DUTCH.search(ref["booktitle"])):
                continue
            if svc == "delpher" and ref["entry_type"] == "article":
                continue
            best = None
            for cand in fn(c, ref):
                t, a, yd = score(ref, cand["title"], cand["authors"], cand["year"])
                key = (good(t, a, yd), cand["open"], t + a - 5 * yd)
                if best is None or key > best[0]:
                    best = (key, cand, t, a, yd)
            if best:
                _, cand, t, a, yd = best
                rows.append(dict(key=ref["key"], service=svc, url=cand["url"], rights=cand["rights"], open=int(cand["open"]),
                                 good=int(good(t, a, yd)), title_score=round(t), author_score=round(a), year_diff=yd,
                                 matched_title=cand["title"][:200], host=cand["host"], identifier=cand["ident"],
                                 status_before=av[ref["key"]]["status"], n_datapoints=ref["n_datapoints"], verified=""))
            if n % 100 == 0:
                print(svc, n, len(targets), flush=True)
    old = {}
    out = S / "matches_open_access.csv"
    if out.exists():  # keep hand-verification flags and rows from services not re-run
        for r in csv.DictReader(open(out, encoding="utf-8")):
            old[(r["key"], r["service"])] = r
    for r in rows:
        o = old.pop((r["key"], r["service"]), None)
        if o and o.get("url") == r["url"]:
            r["verified"] = o.get("verified", "")
    rows += [r for (k, s), r in old.items() if s not in only]
    for r in rows:
        if not r.get("verified"):
            r["verified"] = classify(r, src.get(r["key"], {}))
    rows.sort(key=lambda r: (r["service"], -int(r["n_datapoints"] or 0)))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows))


if __name__ == "__main__":
    main()
