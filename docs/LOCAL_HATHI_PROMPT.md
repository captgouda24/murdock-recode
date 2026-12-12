# Prompt for a Claude Code session on the owner's laptop: HathiTrust download

Paste everything below the line into a new Claude Code session, started in an empty folder with plenty of free
disk space (e.g. `C:\Users\<you>\murdock-sources`).

---

I'm Nicholas Decker. I'm recoding Murdock's Ethnographic Atlas with LLMs, grounded in Murdock's own sources. A
cloud session has already matched his 3,477 references to scans, but HathiTrust blocks cloud machines, so this
session, running on my own laptop and internet connection, downloads the HathiTrust volumes that anyone may read.

**Setup**
1. Clone the private repo `captgouda24/murdock-recode` here (use `gh repo clone` or git with my GitHub login; if
   neither is signed in, stop and tell me what to run). Work on branch `main`. Read `CLAUDE.md`,
   `DATA_STORAGE.md` and `data/MANIFEST.md` first and follow them.
2. Check that Python 3 is installed and `pip install huggingface_hub requests`. Check `hf auth whoami` (or
   `huggingface-cli whoami`) shows `captgouda24`; if not, ask me to run `hf auth login` with a write token. Never
   ask me to paste a token into the chat.

**What to download**
- Input: `data/sources/source_availability.csv`. Take rows with `where == hathitrust` and `status == open`
  (about 1,030 volumes: ~430 books, ~590 journal volumes). `identifier` is the HathiTrust volume id (htid);
  `key` is our reference key.
- Never download rows whose `rights` is `ic`, `icus` or `und`, or whose status is `restricted`. Don't try to get
  round any login, lending or access control.
- For each volume, get per-page OCR plain text (with page sequence numbers) and the catalogue metadata. Get the
  page images or PDF too only if HathiTrust's rules allow it at reasonable cost; the text is the priority.

**Rules of the road (check before writing the downloader)**
- Read HathiTrust's current terms and guidance on automated or bulk access (hathitrust.org: access/use policies,
  and whatever they say about data APIs, datasets, robots.txt and rate limits). Follow them. If they say bulk
  downloading of public-domain volumes must go through a dataset request rather than scripted page fetches,
  stop and tell me, and draft that request instead, including the volume list.
- Otherwise: one request at a time, at a polite pace (start with at least 2–3 seconds between requests, slower if
  their rules say so), an honest User-Agent naming the project with no personal details, back off on 429 or 5xx,
  and stop if you get CAPTCHAs or blocks. Don't use proxies or anything else that hides who is downloading.
- Run it in the background and keep working on other steps; resumable (a log CSV records each file and status,
  and the script skips what's done). Test on 5 volumes first and show me the results before the full run.

**Where it goes (storage rules)**
- Upload in batches of ~10 volumes to Hugging Face, then delete the local copies:
  - `copyright_class == pd_us`, or `rights` in `pd`, `pdus`, `cc-zero` or another cc-*: the PUBLIC dataset
    `captgouda24/murdock-recode`, path `texts/hathi/<key>/<htid with : and / replaced by _>/`. Note any cc
    licence in that folder.
  - Anything else: the PRIVATE dataset `captgouda24/murdock-recode-private`, same path pattern.
- Put the downloader in `scripts/fetch_hathi.py`, modelled on `scripts/fetch_ia.py` (same log format and
  batching). Log to `data/sources/fetch_hathi_log.csv`. Commit and push the script and log to `main` after the
  test and at least every hour during the run. Add rows to `data/MANIFEST.md` (source, date, size, location,
  copyright) at the end.
- Commit messages end with a `Co-Authored-By: Claude` line, as the repo's existing commits do.

**When finished**, tell me: how many volumes and GB went to each dataset, any failures and why, and the commit
on `main` that holds the log. If HathiTrust's rules stopped you, tell me what they require instead.

Other sites that block cloud machines (Gallica, the Biodiversity Heritage Library, Google Books) may come later;
don't start on them in this session.
