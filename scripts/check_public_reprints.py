"""List public-tier held IA items whose scan is a later printing (IA date after 1930, or a 1931-2005 year on the
title pages), and flag new front matter (introduction, foreword, preface, editor) dated after 1930 in the first
~15 pages of OCR. Writes data/sources/public_reprint_review.csv. Reads held_items_check.csv; changes nothing on HF.
"""
import csv, json, pathlib, re, urllib.parse, urllib.request

S = pathlib.Path(__file__).resolve().parent.parent / "data" / "sources"
UA = {"User-Agent": "murdock-recode research script"}
NEW = re.compile(r"(introduct\w*|foreword|preface to the|new preface|edited|editor|with an? (?:new )?(?:introduction|foreword|preface|note)|"
                 r"reprint\w*|first published|new impression|facsimile|copyright|©)", re.I)


def get(url, rng=None):
    req = urllib.request.Request(url, headers=UA)
    if rng:
        req.add_header("Range", f"bytes=0-{rng}")
    return urllib.request.urlopen(req, timeout=60).read()


def main():
    refs = {r["key"]: r for r in csv.DictReader(open(S / "ea_sources.csv", encoding="utf-8"))}
    out = []
    for r in csv.DictReader(open(S / "held_items_check.csv", encoding="utf-8")):
        if r["tier"] != "public" or r["verdict"] == "wrong_work":
            continue
        tp = r["evidence"].split("years on title page")[-1] if "years on title page" in r["evidence"] else ""
        late = sorted({int(y) for y in re.findall(r"\b(193[1-9]|19[4-9]\d|200[0-5])\b", tp)})
        iay = re.findall(r"(1[89]\d\d|20\d\d)", r["ia_date"])
        iay = int(iay[0]) if iay else None
        if not ((iay and iay > 1930) or late):
            continue
        meta = json.loads(get(f"https://archive.org/metadata/{r['identifier']}"))
        md = meta.get("metadata", {})
        txt = [f["name"] for f in meta.get("files", []) if f["name"].endswith("_djvu.txt")]
        head = ""
        if txt:
            head = " ".join(get(f"https://archive.org/download/{r['identifier']}/{urllib.parse.quote(txt[0])}", 45000)
                            .decode("utf-8", "replace").split())
        hits = []
        for m in NEW.finditer(head):
            win = head[max(0, m.start() - 120): m.end() + 160]
            ys = [int(y) for y in re.findall(r"\b(19[3-9]\d|20[0-2]\d)\b", win)]
            ys = [y for y in ys if not re.search(rf"(digitized|archive\.org|internet archive)[^.]{{0,80}}{y}", win, re.I)]
            if ys:
                hits.append(f"{m.group(0)} ~{ys[0]}: …{win}…")
        pub = md.get("publisher") or ""
        out.append({"key": r["key"], "identifier": r["identifier"], "ref_year": refs[r["key"]]["year"],
                    "ia_date": r["ia_date"], "reprint_year": iay if iay and iay > 1930 else (late[0] if late else ""),
                    "publisher": pub if isinstance(pub, str) else "; ".join(pub),
                    "title_page_years_after_1930": " ".join(map(str, late)),
                    "new_matter_auto": "possible" if hits else "none found",
                    "evidence": " | ".join(hits[:3])[:1500]})
        print(r["key"], out[-1]["reprint_year"], out[-1]["new_matter_auto"], flush=True)
    f = S / "public_reprint_review.csv"
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(out[0]) + ["new_matter", "note"])
        w.writeheader()
        for o in out:
            w.writerow(o)
    print(len(out), "rows ->", f)


if __name__ == "__main__":
    main()
