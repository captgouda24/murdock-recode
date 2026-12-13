"""Check that each Internet Archive item we hold is the work (and volume) its EA reference names.

For every item in data/sources/fetch_ia_log.csv with status uploaded_item (up to a cutoff timestamp), reads
from archive.org: the item metadata, the first ~15 KB of the OCR text (title-page region), and a 5 KB sample
from the middle of the text. For articles and chapters it reads the whole OCR text and looks for the
article title and author. Compares these with the reference in data/sources/ea_sources.csv.

Verdicts:
  ok            title page / metadata match the reference
  wrong_work    neither the metadata nor the title page matches the reference
  wrong_volume  right journal or series, but the article is not in this volume
  partial       one volume of a multi-volume work, an abridgement, a selection, or a very short text
  poor_ocr      text too garbled to use
  unsure        weak or conflicting evidence; check by eye

Nothing is changed on Hugging Face. Raw responses are cached under the scratch dir (texts of
possibly in-copyright works are not written to the repo).

Usage: nice -n 19 python3 scripts/verify_held_items.py [--cutoff ISO_TS] [--limit N] [--only KEY,...]
Output: data/sources/held_items_check.csv (verdict = hand-checked verdict from
data/sources/held_items_overrides.csv where there is one, else auto_verdict)
"""
import argparse, csv, json, os, pathlib, re, sys, time, unicodedata, urllib.parse, urllib.request
from rapidfuzz import fuzz

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = ROOT / "data" / "sources"
CACHE = pathlib.Path(os.environ.get("VERIFY_CACHE", "/tmp/claude-0/s/153140690881/scratchpad/verify_cache"))
UA = "murdock-recode research (archive.org metadata check)"
OUT = S / "held_items_check.csv"
FIELDS = ["key", "identifier", "tier", "entry_type", "verdict", "auto_verdict", "reviewed", "title_score", "author_found", "ia_title",
          "ia_creator", "ia_date", "ia_volume", "ia_language", "text_kb", "wordlike_share", "evidence",
          "suggested_fix"]

_last = [0.0]


def fetch(url, rng=None, tries=4):
    for i in range(tries):
        wait = 1.0 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            h = {"User-Agent": UA}
            if rng:
                h["Range"] = "bytes=%d-%d" % rng
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 403, 416):
                return b""
            err = e
        except Exception as e:
            err = e
        time.sleep(3 * 2 ** i)
    print("FAILED", url, err, file=sys.stderr)
    return None


def cached(name, fn):
    p = CACHE / name
    if p.exists():
        return p.read_bytes()
    b = fn()
    if b is not None:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
    return b


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9Ѐ-ӿ]+", " ", s).strip()


GOOGLE_END = re.compile(r"books\s*\.\s*google\s*\.\s*com\s*/?", re.I)
HEADVOL = re.compile(r"\bin\s+(two|three|four|five|six|seven|eight|nine|ten|\d{1,2})\s+vol|\bvol(?:ume)?\s*\.?\s*(?:[ivx]{1,4}|\d{1,2})\b|\btome\s+(?:[ivx]{1,4}|\d{1,2}|premier|second)\b|\b(?:erster|zweiter|dritter)\s+band\b|\bband\s+(?:[ivx]{1,4}|\d{1,2})\b", re.I)
PARTICLES = {"van", "von", "de", "la", "le", "du", "der", "den", "di", "da", "del", "ten", "ter", "st", "mrs", "mr", "sir"}
VOLRX = re.compile(r"\b(vol(?:ume)?|tome|band|bd|teil|part|pt|livre|book|v)\b\.?\s*([0-9]{1,2}|[ivx]{1,5})\b", re.I)
TRAILVOL = re.compile(r"\b\d\s*v(ols?)?\.?\s*$", re.I)
STOP = set("the a an of and in on to de la le les des du et en der die das und von zu im the among with by for".split())


def wordlike_share(txt):
    toks = re.findall(r"\S+", txt)
    toks = [t.strip(".,;:!?()[]'\"-") for t in toks]
    toks = [t for t in toks if t]
    if len(toks) < 50:
        return None
    good = sum(1 for t in toks if re.fullmatch(r"[^\W\d_]{2,}", t) and
               (re.search(r"[aeiouyàâäéèêëîïôöùûüáíóúñ]", t.lower()) or re.search(r"[Ѐ-ӿ]", t)))
    return good / len(toks)


def surname(author):
    a = (author or "").split(" and ")[0]
    a = a.split(",")[0].strip()
    return norm(a).split()[-1] if norm(a) else ""


def surname_tokens(author):
    a = (author or "").split(" and ")[0].split(",")[0]
    return [t for t in norm(a).split() if len(t) >= 3 and t not in PARTICLES]


def name_in(tokens, text):
    """Every surname token appears in text (exactly, or fuzzily for tokens of 5+ letters, to allow OCR noise)."""
    if not tokens or not text:
        return False
    for t in tokens:
        if re.search(r"\b%s\b" % re.escape(t), text):
            continue
        if len(t) >= 5 and fuzz.partial_ratio(t, text) >= 90:
            continue
        return False
    return True


def has_google(txt):
    return re.search(r"google", txt[:600], re.I) is not None and GOOGLE_END.search(txt[:20000]) is not None


def strip_google(txt):
    """Drop Google Books' usage notice (English, German, French, ... and Cyrillic-OCR'd variants)."""
    if re.search(r"google|соо§1е", txt[:600], re.I):
        # the notice runs ~5-8 KB in its various languages and its closing URL is often garbled
        ends = [m.end() for m in GOOGLE_END.finditer(txt[:12000]) if m.end() > 4000]
        return txt[ends[-1] if ends else min(len(txt), 8000):]
    return txt


def multi_volume(meta_title, meta_vol, ref):
    """Return (is_multi, label)."""
    if meta_vol:
        return True, "volume=" + str(meta_vol)
    m = VOLRX.search(meta_title or "")
    if m:
        return True, m.group(0)
    return False, ""


def siblings(ident, meta):
    """Other IA items with the same title and creator (other volumes), not in lending collections."""
    t = re.sub(VOLRX, " ", meta.get("title") or "")
    t = re.sub(r"[^\w\s]", " ", t)
    words = [w for w in t.split() if len(w) > 3 and w.lower() not in STOP][:5]
    if not words:
        return []
    q = "title:(%s)" % " AND ".join(words)
    cr = meta.get("creator")
    if isinstance(cr, list):
        cr = cr[0]
    if cr:
        sn = re.split(r"[,\s]", cr.strip())[0]
        if len(sn) > 2:
            q += " AND creator:(%s)" % sn
    q += " AND mediatype:texts"
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": q, "fl[]": ["identifier", "title", "volume", "date", "collection"], "rows": 25, "output": "json"}, doseq=True)
    b = cached("sib_" + ident + ".json", lambda: fetch(url))
    try:
        docs = json.loads(b)["response"]["docs"]
    except Exception:
        return []
    lend = {"inlibrary", "printdisabled", "lendinglibrary", "internetarchivebooks"}
    out = []
    for d in docs:
        if d["identifier"] == ident:
            continue
        col = d.get("collection") or []
        col = col if isinstance(col, list) else [col]
        if lend & set(col):
            continue
        out.append("%s [%s%s]" % (d["identifier"], (d.get("title") or "")[:50], (" vol " + str(d["volume"])) if d.get("volume") else ""))
    return out[:6]


def alternatives(ref, exclude):
    """Open (non-lending) IA items whose title and creator fit the reference: candidates to replace a bad item."""
    t = TRAILVOL.sub("", ref["title"] or ref["booktitle"] or "")
    words = [w for w in re.sub(r"[^\w\s]", " ", t).split() if len(w) > 3 and w.lower() not in STOP][:5]
    sn = (surname_tokens(ref["author"] or ref["editor"]) or [""])[-1]
    if not words:
        return []
    q = "title:(%s) AND mediatype:texts" % " AND ".join(words)
    if sn:
        q += " AND (creator:(%s) OR description:(%s))" % (sn, sn)
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": q, "fl[]": ["identifier", "title", "volume", "date", "collection"], "rows": 30, "output": "json"}, doseq=True)
    b = cached("alt_" + ref["key"] + ".json", lambda: fetch(url))
    try:
        docs = json.loads(b)["response"]["docs"]
    except Exception:
        return []
    lend = {"inlibrary", "printdisabled", "lendinglibrary", "internetarchivebooks"}
    out = []
    for d in docs:
        col = d.get("collection") or []
        col = col if isinstance(col, list) else [col]
        if d["identifier"] in exclude or lend & set(col):
            continue
        out.append("%s [%s%s, %s]" % (d["identifier"], (d.get("title") or "")[:45],
                                       (" vol " + str(d["volume"])) if d.get("volume") else "", str(d.get("date") or "")[:4]))
    return out[:8]


def check(row, ref, held_ids):
    ident = row["identifier"]
    mb = cached("meta_" + ident + ".json", lambda: fetch("https://archive.org/metadata/" + ident))
    try:
        md = json.loads(mb or b"{}")
    except Exception:
        md = {}
    meta = md.get("metadata") or {}
    files = md.get("files") or []
    djvu = [f for f in files if f["name"].endswith("_djvu.txt")]
    first = lambda v: (v[0] if isinstance(v, list) and v else v) or ""
    mt, mc, mdate = first(meta.get("title")), first(meta.get("creator")), first(meta.get("date"))
    mvol, mlang = first(meta.get("volume")), first(meta.get("language"))
    res = dict(key=row["key"], identifier=ident, tier=row["tier"], entry_type=ref["entry_type"],
               ia_title=mt[:150], ia_creator=mc[:80], ia_date=mdate, ia_volume=mvol, ia_language=mlang)
    if not meta:
        res.update(verdict="unsure", evidence="no IA metadata (item gone or dark?)")
        return res
    if not djvu:
        res.update(verdict="unsure", evidence="no _djvu.txt on IA")
        return res
    dname, size = djvu[0]["name"], int(djvu[0].get("size") or 0)
    base = "https://archive.org/download/%s/%s" % (ident, urllib.parse.quote(dname))
    res["text_kb"] = round(size / 1024)
    is_part = ref["entry_type"] in ("article", "incollection", "inbook")
    if is_part:
        full = cached("full_" + ident + ".txt", lambda: fetch(base) if size < 40e6 else b"")
        txt = (full or b"").decode("utf-8", "replace")
        head = txt[:15000]
        samples = [txt[int(len(txt) * f):int(len(txt) * f) + 5000] for f in (.2, .35, .5, .65, .8)]
    else:
        head = (cached("head_" + ident + ".txt", lambda: fetch(base, (0, 15000))) or b"").decode("utf-8", "replace")
        if re.search(r"google|соо§1е", head[:600], re.I) and size > 15000:  # notice can fill the first 15 KB
            head += (cached("head2_" + ident + ".txt", lambda: fetch(base, (15001, 45000))) or b"").decode("utf-8", "replace")
        samples = [(cached("mid%d_" % int(f * 100) + ident + ".txt", lambda f=f: fetch(base, (int(size * f), int(size * f) + 5000)) if size > 40000 else b"") or b"").decode("utf-8", "replace")
                   for f in (.4, .65)]
        txt = None
    head = strip_google(head)
    nhead = norm(head)[:20000]
    ntp = norm(head[:6000])  # title-page region
    stoks = surname_tokens(ref["author"] or ref["editor"])
    rtitle = TRAILVOL.sub("", ref["title"] or "").strip()
    nrt = norm(rtitle)[:70]
    sn = surname(ref["author"] or ref["editor"])
    shares = sorted(x for x in (wordlike_share(m) for m in samples if len(m) > 1000) if x is not None)
    if not shares:
        ws = wordlike_share(head)
    elif is_part:
        ws = shares[len(shares) // 2]  # median of five
    else:
        ws = shares[-1]  # best of two: one table or index page shouldn't condemn a book
    res["wordlike_share"] = "" if ws is None else round(ws, 2)
    ev, fix = [], ""

    meta_ts = max(fuzz.token_set_ratio(nrt, norm(mt)), fuzz.partial_ratio(nrt, norm(mt))) if mt else 0
    if is_part:
        ntxt = norm(txt)
        body_ts = fuzz.partial_ratio(nrt[:60], ntxt) if ntxt and nrt else 0
        n_sn = len(re.findall(r"\b%s\b" % re.escape(sn), ntxt)) if sn else 0
        afound = n_sn > 0
        cont = norm(ref["journal"] or ref["booktitle"])
        cont_ts = max(fuzz.token_set_ratio(cont, norm(mt)), fuzz.partial_ratio(cont[:60], nhead)) if cont else 0
        res["title_score"] = round(body_ts)
        ev.append("article title in text %d; author '%s' x%d; container~meta/head %d" % (body_ts, sn, n_sn, cont_ts))
        if body_ts >= 88 and afound:
            verdict = "ok"
        elif body_ts >= 80 and afound:
            verdict = "unsure"
            ev.append("weak title hit")
        elif cont_ts >= 75:
            verdict = "wrong_volume"
            ev.append("container matches but article not found in this volume")
        else:
            verdict = "wrong_work" if body_ts < 60 and not afound else "unsure"
    else:
        head_ts = fuzz.partial_ratio(nrt, nhead) if nrt and nhead else 0
        ts = max(meta_ts, head_ts)
        res["title_score"] = round(ts)
        a_head = name_in(stoks, nhead)
        a_meta = name_in(stoks, norm(mc))
        afound = a_head
        yrs = sorted(set(int(y) for y in re.findall(r"\b(1[5-9]\d\d|20[0-2]\d)\b", ntp)))
        try:
            ry = int(ref["year"][:4])
        except ValueError:
            ry = None
        y_ok = ry is None or not yrs or any(abs(y - ry) <= 3 for y in yrs)
        ev.append("title~meta %d, title~titlepage %d, author %s on title pages%s; years on title page %s" % (
            meta_ts, head_ts, "/".join(stoks) or "?", "" if a_head else " NOT", yrs[:6] or "none"))
        if ts >= 75 and a_head:
            verdict = "ok"
        elif ts >= 85 and not a_head and y_ok and a_meta and "dli" not in ident:
            verdict = "ok"
            ev.append("author only in IA metadata")
        elif not a_head and not y_ok:
            verdict = "wrong_work"
            ev.append("author not on title pages and no year near %s" % ry)
        elif ts < 60 and not a_head:
            verdict = "wrong_work"
        else:
            verdict = "unsure"
        # catalogue says one thing, title page another (DLI's mislabelling)
        if mt and nhead:
            mh = fuzz.partial_ratio(norm(mt)[:60], nhead)
            if mh < 55 and head_ts < 60:
                ev.append("IA title not on title page (%d)" % mh)
                if verdict == "ok" and head_ts < 60:
                    verdict = "unsure"
                if not afound and head_ts < 60:
                    verdict = "wrong_work"
        multi, label = multi_volume(mt, mvol, ref)
        if not multi:
            hv = HEADVOL.search(ntp.replace(" i ", " i ") if ntp else "") or HEADVOL.search(head[:6000])
            if hv:
                multi, label = True, "title page: " + hv.group(0)
        if verdict == "ok" and multi:
            others = [i for i in held_ids.get(row["key"], []) if i != ident]
            ev.append("one volume of a multi-volume work (%s); other items held for this ref: %s" % (label, ", ".join(others) or "none"))
            if not others:
                verdict = "partial"
                sib = siblings(ident, meta)
                fix = ("other volumes on IA: " + "; ".join(sib)) if sib else "look for the other volumes"
        if verdict == "ok" and size and size < 30000:
            verdict = "partial"
            ev.append("very short text (%d KB)" % (size // 1024))
        if verdict == "ok" and re.search(r"\b(abridged|selections?|extracts?|abrege|auszug)\b", norm(mt)):
            verdict = "partial"
            ev.append("title suggests abridgement/selection")
    if "dli" in ident:
        ev.append("Digital Library of India item")
    if ws is not None and ws < 0.55 and verdict in ("ok", "partial", "unsure", "wrong_volume"):
        ev.append("wordlike share %.2f" % ws)
        verdict = "poor_ocr"
    res.update(verdict=verdict, author_found=int(bool(afound)), evidence="; ".join(ev), suggested_fix=fix)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cutoff", default="9999")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--only")
    a = ap.parse_args()
    refs = {r["key"]: r for r in csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8"))}
    rows = [r for r in csv.DictReader(open(S / "fetch_ia_log.csv", encoding="utf-8"))
            if r["status"] == "uploaded_item" and r["ts"] <= a.cutoff]
    seen, items = set(), []
    for r in rows:
        if (r["key"], r["identifier"]) not in seen:
            seen.add((r["key"], r["identifier"]))
            items.append(r)
    held = {}
    for r in items:
        held.setdefault(r["key"], []).append(r["identifier"])
    if a.only:
        items = [r for r in items if r["key"] in a.only.split(",")]
    if a.limit:
        items = items[:a.limit]
    done = {}
    if OUT.exists() and not a.only:
        done = {(r["key"], r["identifier"]): r for r in csv.DictReader(open(OUT, encoding="utf-8"))}
    out = []
    for n, r in enumerate(items):
        k = (r["key"], r["identifier"])
        res = done.get(k) or check(r, refs[r["key"]], held)
        out.append(res)
        if n % 20 == 0:
            print(n, len(items), res["key"], res["verdict"], flush=True)
    # hand-checked verdicts (title pages read by eye, plus knowledge of the work) override the automatic ones
    ov = {(r["key"], r["identifier"]): r for r in csv.DictReader(open(S / "held_items_overrides.csv", encoding="utf-8"))}
    for r in out:
        r["auto_verdict"] = r.get("auto_verdict") or r["verdict"]
        o = ov.get((r["key"], r["identifier"]))
        if o:
            r["verdict"], r["reviewed"] = o["verdict"], "by eye: " + o["reason"]
        else:
            r["verdict"], r["reviewed"] = r["auto_verdict"], r.get("reviewed", "")
    for r in out:
        if r["verdict"] in ("wrong_work", "wrong_volume", "partial", "poor_ocr") and not r.get("suggested_fix"):
            alts = alternatives(refs[r["key"]], set(held.get(r["key"], [])))
            r["suggested_fix"] = ("open IA candidates (check volume): " + "; ".join(alts)) if alts else "no open IA copy found by title+author search"
    if a.only:
        for r in out:
            print(json.dumps(r, ensure_ascii=False))
        return
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        for r in out:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    from collections import Counter
    print(Counter(r["verdict"] for r in out))


if __name__ == "__main__":
    main()
