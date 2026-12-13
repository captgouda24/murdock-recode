"""Fetch per-page OCR text for IA items that have no _djvu.txt (e.g. Vanderbilt scans with 00000001.txt files).

Concatenates the page files into <identifier>_pages.txt with '=== leaf N ===' markers (N = file number) and uploads
it to texts/ia/<key>/<identifier>/ on the given tier's Hugging Face dataset. Logs to fetch_ia_log.csv with
file '<identifier>_pages.txt' and status 'uploaded_pagetext'.

Usage: python3 scripts/fetch_ia_pagetext.py KEY:IDENTIFIER:TIER [...]
"""
import csv, json, pathlib, re, sys, tempfile, time, urllib.request
from huggingface_hub import HfApi

S = pathlib.Path(__file__).resolve().parent.parent / "data" / "sources"
LOG = S / "fetch_ia_log.csv"
REPOS = {"public": "captgouda24/murdock-recode", "private": "captgouda24/murdock-recode-private"}
UA = {"User-Agent": "murdock-recode research script"}


def get(url, tries=5):
    for t in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception:
            if t == tries - 1:
                raise
            time.sleep(2 * (t + 1))


def main():
    api = HfApi(token="dummy")  # the proxy injects the real credential
    for arg in sys.argv[1:]:
        key, ident, tier = arg.split(":")
        meta = json.loads(get(f"https://archive.org/metadata/{ident}"))
        pages = sorted(f["name"] for f in meta.get("files", []) if re.fullmatch(r"\d+\.txt", f["name"]))
        parts = []
        for p in pages:
            parts.append(f"=== leaf {int(p[:-4])} ===\n" + get(f"https://archive.org/download/{ident}/{p}").decode("utf-8", "replace"))
            time.sleep(0.2)
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / f"{ident}_pages.txt"
            out.write_text("\n".join(parts), encoding="utf-8")
            (pathlib.Path(d) / "metadata.json").write_text(json.dumps(meta.get("metadata", {}), ensure_ascii=False, indent=1))
            for f in (out, pathlib.Path(d) / "metadata.json"):
                api.upload_file(path_or_fileobj=str(f), path_in_repo=f"texts/ia/{key}/{ident}/{f.name}",
                                repo_id=REPOS[tier], repo_type="dataset", commit_message=f"page text: {key}/{ident}")
            size = out.stat().st_size
        with open(LOG, "a", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow([key, ident, tier, f"{ident}_pages.txt", size, "uploaded_pagetext", time.strftime("%FT%T")])
        print(key, ident, tier, len(pages), "pages", size, "bytes", flush=True)


if __name__ == "__main__":
    main()
