"""Download the verified open-access copies in data/sources/matches_open_access.csv (`verified` starts with "yes").

HathiTrust links are never fetched: they are appended to hathi_remaining.csv for download by hand.
Every request (each redirect hop included) is checked against the host's robots.txt; a disallow, bot check or
401/403 is logged as `manual`, not worked around. At least 3 s between requests to one host.
Landing pages are followed only through their own citation_pdf_url tag or a PDF link.

Stages:  python3 scripts/fetch_open_access.py download   -> WORK/<key>/, state in WORK/state.json
         python3 scripts/fetch_open_access.py upload     -> Hugging Face texts/oa/<key>/, fetch_oa_log.csv
Upload takes hand verdicts from data/sources/fetch_oa_review.csv (key, verdict, tier, licence, note); only verdict
ok or partial is uploaded.
Tier: public if reference year <= 1930 or an explicit CC licence / public-domain mark on the copy itself, else private.
"""
import csv, hashlib, html, json, os, pathlib, re, subprocess, sys, time, urllib.robotparser
from urllib.parse import urljoin, urlsplit
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
S = ROOT / "data" / "sources"
WORK = pathlib.Path(os.environ.get("OA_WORK", "/tmp/claude-0/s/153140690881/scratchpad/oa"))
UA = "openaccess-research/1.0"
# A page is fetched only if robots.txt allows every name here: this is run by Claude, so rules naming any Anthropic agent
# bind it, and so do rules that blocked the script's first name. Changing UA must never open a site that refused before.
NAMES = (UA, "open-access-research-fetcher/1.0", "Claude-User", "ClaudeBot", "anthropic-ai")
R = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
last, robots = {}, {}
sess = requests.Session(); sess.headers["User-Agent"] = UA
# direct file addresses for hosts whose landing page needs a fixed pattern
OVERRIDE = json.loads((S / "fetch_oa_urls.json").read_text()) if (S / "fetch_oa_urls.json").exists() else {}


class Manual(Exception):
    pass


def wait(host):
    d = time.time() - last.get(host, 0)
    if d < 3: time.sleep(3 - d)
    last[host] = time.time()


def allowed(url):
    p = urlsplit(url); base = f"{p.scheme}://{p.netloc}"
    if base not in robots:
        rp = urllib.robotparser.RobotFileParser(); wait(p.netloc)
        r = sess.get(base + "/robots.txt", timeout=60)
        if r.status_code in (401, 403): rp.disallow_all = True
        elif r.status_code >= 400 or "<html" in r.text[:500].lower(): rp.allow_all = True
        else: rp.parse(r.text.splitlines())
        robots[base] = rp
    return all(robots[base].can_fetch(n, url) for n in NAMES)


def fetch(url):
    for _ in range(8):
        if "hathitrust.org" in url or "/2027/" in url: raise Manual("HathiTrust: not scripted")
        if not allowed(url): raise Manual(f"robots.txt disallows {url}")
        h = urlsplit(url).netloc; wait(h)
        r = sess.get(url, timeout=300, allow_redirects=False)
        if r.is_redirect: url = urljoin(url, r.headers["location"]); continue
        if r.status_code in (401, 403, 429) or r.headers.get("cf-mitigated"):
            raise Manual(f"{h} refused automated fetch (HTTP {r.status_code})")
        r.raise_for_status()
        return url, r
    raise RuntimeError("too many redirects")


def get_pdf(url):
    trail = []
    for _ in range(3):
        url, r = fetch(url); trail.append(url)
        if r.content[:1024].lstrip().startswith(b"%PDF"): return url, r.content
        t = r.text
        if re.search(r"captcha|are you a robot|just a moment|verify you are human|anubis", t[:20000], re.I) and "citation_title" not in t:
            raise Manual(f"bot check at {url}")
        m = re.search(r'<meta[^>]+citation_pdf_url[^>]+content="([^"]+)"|<meta[^>]+content="([^"]+)"[^>]+citation_pdf_url', t)
        c = [m.group(1) or m.group(2)] if m else []
        c += re.findall(r'href="([^"]+\.pdf[^"]*)"', t) + re.findall(r'href="([^"]*/(?:download|bitstream)[^"]*)"', t)
        d7 = re.search(r"^(https?://[^/]+)/items/([0-9a-f-]{36})", url)
        if d7:  # DSpace 7 pages are scripted; its public API lists the files
            _, j = fetch(f"{d7[1]}/server/api/core/items/{d7[2]}/bundles?embed=bitstreams")
            for b in j.json()["_embedded"]["bundles"]:
                if b["name"] == "ORIGINAL":
                    c += [x["_links"]["content"]["href"] for x in b["_embedded"]["bitstreams"]["_embedded"]["bitstreams"]
                          if x["name"].lower().endswith(".pdf")]
            c = c[::-1]
        c = [x for x in c if "_help" not in x and "/assets/" not in x and "assets/dspace" not in x]
        c = [urljoin(url, html.unescape(x)) for x in c]; c = [x for x in c if x not in trail]
        if not c: raise RuntimeError(f"no PDF link on {url} ({len(t)} chars)")
        url = c[0]
    raise RuntimeError("no PDF after 3 pages: " + trail[-1])


def get_ia(ident, d, k):
    """Same work held openly on archive.org (not lending): PDF, OCR text, page breaks and page numbers."""
    _, r = fetch(f"https://archive.org/metadata/{ident}"); m = r.json()
    col = m["metadata"].get("collection", []); col = [col] if isinstance(col, str) else col
    if {"inlibrary", "printdisabled", "lendinglibrary"} & set(col) or m["metadata"].get("access-restricted-item"):
        raise Manual(f"archive.org {ident} is lending-only")
    names = [f["name"] for f in m["files"] if f.get("private") != "true"]
    got = [n for suf in ("_djvu.txt", "_djvu.xml", "_page_numbers.json") for n in names if n.endswith(suf)]
    pdf = [n for n in names if n.endswith(".pdf") and not n.endswith("_text.pdf")] or [n for n in names if n.endswith(".pdf")]
    d.mkdir(exist_ok=True); b = b""
    for n in pdf[:1] + got:
        _, x = fetch("https://archive.org/download/" + ident + "/" + requests.utils.quote(n))
        (d / (k + ".pdf" if n in pdf[:1] else k + [z for z in ("_djvu.txt", "_djvu.xml", "_page_numbers.json") if n.endswith(z)][0])).write_bytes(x.content)
        if n in pdf[:1]: b = x.content
    if (d / f"{k}_djvu.txt").exists(): (d / f"{k}_djvu.txt").rename(d / f"{k}.txt")
    return f"https://archive.org/details/{ident}", b


def rows():
    src = {r["key"]: r for r in R(S / "ea_sources.csv")}
    for r in R(S / "matches_open_access.csv"):
        if r["verified"].startswith("yes"): yield r, src[r["key"]]


def download():
    WORK.mkdir(parents=True, exist_ok=True); sf = WORK / "state.json"
    st = json.loads(sf.read_text()) if sf.exists() else {}
    for r, s in rows():
        k = r["key"]
        if st.get(k, {}).get("status") in ("downloaded", "hathitrust"): continue
        if len(sys.argv) > 2 and k not in sys.argv[2:]: continue
        d = WORK / k; e = {}
        url = OVERRIDE.get(k, r["url"].split(";")[0])
        try:
            if "/2027/" in url: e = dict(status="hathitrust", url=url)
            else:
                if url.startswith("ia:"): final, b = get_ia(url[3:], d, k)
                else: final, b = get_pdf(url); d.mkdir(exist_ok=True); (d / f"{k}.pdf").write_bytes(b)
                if not (d / f"{k}.txt").exists(): subprocess.run(["pdftotext", "-layout", d / f"{k}.pdf", d / f"{k}.txt"], capture_output=True)
                t = (d / f"{k}.txt").read_text(errors="replace") if (d / f"{k}.txt").exists() else ""
                inf = subprocess.run(["pdfinfo", d / f"{k}.pdf"], capture_output=True, text=True).stdout
                pages = int((re.search(r"Pages:\s+(\d+)", inf) or [0, 1])[1])
                e = dict(status="downloaded", url=final, bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), pages=pages,
                         chars_per_page=round(len(re.sub(r"\s", "", t)) / pages))
        except Manual as x: e = dict(status="manual", url=url, note=str(x)[:200])
        except Exception as x: e = dict(status="failed", url=url, note=f"{type(x).__name__}: {x}"[:250])
        st[k] = e; sf.write_text(json.dumps(st, indent=1)); print(k, e, flush=True)


def upload():
    from huggingface_hub import CommitOperationAdd, HfApi
    api = HfApi(); st = json.loads((WORK / "state.json").read_text()); rev = {r["key"]: r for r in R(S / "fetch_oa_review.csv")}
    repos = {"public": "captgouda24/murdock-recode", "private": "captgouda24/murdock-recode-private"}
    for tier, repo in repos.items():
        ops = [CommitOperationAdd(f"texts/oa/{k}/{f.name}", str(f)) for k, v in rev.items()
               if v["tier"] == tier and v["verdict"] in ("ok", "partial") for f in sorted((WORK / k).iterdir())]
        if ops: api.create_commit(repo, ops, commit_message="Open-access copies of EA sources", repo_type="dataset")
        have = set(api.list_repo_files(repo, repo_type="dataset"))
        assert all(o.path_in_repo in have for o in ops), tier
        for k, v in rev.items():
            if v["tier"] == tier: st[k]["status"] = "uploaded"
        print(tier, len(ops), "files", sum(os.path.getsize(o.path_or_fileobj) for o in ops), "bytes")
    with open(S / "fetch_oa_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow("key url tier licence bytes sha256 status verdict needs_ocr hf_path note".split())
        for r, _ in rows():
            k = r["key"]; e = st[k]; v = rev.get(k, {}); up = e["status"] == "uploaded"
            w.writerow([k, e["url"], v.get("tier", ""), v.get("licence", ""), e.get("bytes", ""), e.get("sha256", ""), e["status"],
                        v.get("verdict", ""), int(e["chars_per_page"] < 50) if up else "",
                        f"{repos[v['tier']]}:texts/oa/{k}/" if up else "", v.get("note") or e.get("note", "")])


if __name__ == "__main__":
    {"download": download, "upload": lambda: upload()}[sys.argv[1]]()
