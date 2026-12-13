"""Download openly available Internet Archive scans of EA sources and file them on Hugging Face.

For every reference with a good IA match (see combine_matches.good) whose item is not in a lending
collection, downloads: OCR text (_djvu.txt), OCR with page breaks (_djvu.xml), page-number map (_page_numbers.json), PDF, and item
metadata. Files go to texts/ia/<ref key>/<identifier>/.

Tier:
  public  -> captgouda24/murdock-recode          reference published <= 1930 (pd_us)
  private -> captgouda24/murdock-recode-private  everything else (copyright not yet cleared)

Batches are uploaded and then deleted locally, to stay within disk. Progress is logged to
data/sources/fetch_ia_log.csv (one row per file), which is also the resume state.

Usage: nice -n 19 python3 scripts/fetch_ia.py [--no-pdf] [--batch 10] [--limit N] [--list CSV]

--list CSV: fetch the items in CSV (columns key, identifier, tier) instead of the matches_ia.csv selection.
Items whose IA metadata puts them in a lending collection are skipped (status skipped_lending).
"""
import argparse, csv, json, os, pathlib, shutil, sys, time, urllib.request
from huggingface_hub import HfApi

ROOT = pathlib.Path(__file__).resolve().parents[1]
LEND = {"inlibrary", "printdisabled", "lendinglibrary", "internetarchivebooks"}


def good(r):
    """Same rule as combine_matches.good."""
    try:
        return (float(r["title_score"] or 0) >= 90 and float(r["author_score"] or 0) >= 80
                and r["year_diff"] != "" and int(r["year_diff"]) <= 2)
    except ValueError:
        return False


S = ROOT / "data" / "sources"
LOG = S / "fetch_ia_log.csv"
WORK = pathlib.Path(os.environ.get("FETCH_WORK", "/tmp/claude-0/s/153140690881/scratchpad/fetch"))
REPOS = {"public": "captgouda24/murdock-recode", "private": "captgouda24/murdock-recode-private"}


def get(url, dest=None, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "murdock-recode research (archive.org bulk text)"})
            with urllib.request.urlopen(req, timeout=300) as r:
                if dest is None:
                    return r.read()
                with open(dest, "wb") as f:
                    shutil.copyfileobj(r, f, 1 << 20)
                return dest
        except Exception as e:
            err = e
            time.sleep(3 * 2 ** i)
    raise RuntimeError(f"{url}: {err}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--batch", type=int, default=10)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--list", help="CSV with key, identifier, tier")
    a = ap.parse_args()

    cls = {r["key"]: r["copyright_class"] for r in csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8"))}
    coll = {}
    for line in open(S / "raw" / "ia_responses.jsonl", encoding="utf-8"):
        for d in json.loads(line)["docs"]:
            c = d.get("collection", [])
            coll[d["identifier"]] = set(c if isinstance(c, list) else [c])
    # one item per reference: the best-ranked good, open candidate
    todo = {}
    for r in csv.DictReader(open(S / "matches_ia.csv", encoding="utf-8")):
        if r["entry_type"] == "article" or r["rank"] == "0" or not good(r) or r["key"] in todo:
            continue
        if coll.get(r["ia_identifier"], set()) & LEND:
            continue
        todo[r["key"]] = r["ia_identifier"]
    tiers = {}
    if a.list:
        todo, tiers = {}, {}
        for r in csv.DictReader(open(a.list, encoding="utf-8")):
            todo[(r["key"], r["identifier"])] = r["identifier"]
            tiers[(r["key"], r["identifier"])] = r["tier"]
    done = set()
    if LOG.exists():
        done = {(r["key"], r["identifier"]) for r in csv.DictReader(open(LOG, encoding="utf-8"))
                if r["status"] in ("uploaded_item", "skipped_lending")}
    if a.list:
        items = [k for k in todo if k not in done][: a.limit]
    else:
        items = [(k, i) for k, i in todo.items() if (k, i) not in done][: a.limit]
    print(f"{len(todo)} refs with open IA items; {len(done)} done; {len(items)} to fetch", flush=True)

    api = HfApi(token="dummy")
    new = not LOG.exists()
    logf = open(LOG, "a", newline="", encoding="utf-8")
    log = csv.writer(logf)
    if new:
        log.writerow(["key", "identifier", "tier", "file", "bytes", "status", "ts"])
    for b0 in range(0, len(items), a.batch):
        batch = items[b0:b0 + a.batch]
        for tier in ("public", "private"):
            shutil.rmtree(WORK / tier, ignore_errors=True)
        staged = []
        for key, ident in batch:
            tier = tiers.get((key, ident)) or ("public" if cls.get(key) == "pd_us" else "private")
            d = WORK / tier / "texts" / "ia" / key / ident
            d.mkdir(parents=True, exist_ok=True)
            try:
                meta = json.loads(get(f"https://archive.org/metadata/{ident}"))
                c = meta.get("metadata", {}).get("collection", [])
                if set(c if isinstance(c, list) else [c]) & LEND:
                    shutil.rmtree(d, ignore_errors=True)
                    log.writerow([key, ident, tier, "", "", "skipped_lending", time.strftime("%FT%T")])
                    continue
                (d / "metadata.json").write_text(json.dumps(meta.get("metadata", {}), ensure_ascii=False, indent=1))
                want = [f for f in meta.get("files", []) if f["name"].endswith(("_djvu.txt", "_djvu.xml", "_page_numbers.json"))
                        or (not a.no_pdf and f.get("format") == "Text PDF")]
                for f in want:
                    get(f"https://archive.org/download/{ident}/{urllib.request.quote(f['name'])}", d / f["name"])
                    log.writerow([key, ident, tier, f["name"], f.get("size", ""), "downloaded", time.strftime("%FT%T")])
                staged.append((key, ident, tier))
            except Exception as e:
                log.writerow([key, ident, tier, "", "", f"error: {e}"[:200], time.strftime("%FT%T")])
            logf.flush()
        for tier in ("public", "private"):
            if (WORK / tier).exists() and any(f.is_file() for f in (WORK / tier).rglob("*")):
                for attempt in range(4):
                    try:
                        api.upload_folder(folder_path=str(WORK / tier), repo_id=REPOS[tier], repo_type="dataset",
                                          commit_message=f"IA texts batch {b0 // a.batch}")
                        break
                    except Exception as e:
                        print("upload retry", e, flush=True)
                        time.sleep(30 * (attempt + 1))
                else:
                    raise SystemExit("upload failed; stopping so nothing is lost")
        for key, ident, tier in staged:
            log.writerow([key, ident, tier, "", "", "uploaded_item", time.strftime("%FT%T")])
        logf.flush()
        for tier in ("public", "private"):
            shutil.rmtree(WORK / tier, ignore_errors=True)
        print(f"batch {b0 // a.batch}: {len(staged)}/{len(batch)} items uploaded", flush=True)


if __name__ == "__main__":
    main()
