# HathiTrust: why there is no scripted downloader, and the dataset request instead

Checked 2026-12-12 from the owner's laptop (all pages fetched directly from hathitrust.org).

## What HathiTrust's rules say

- **Acceptable Use Policy** (version June 24, 2021,
  https://www.hathitrust.org/the-collection/terms-conditions/acceptable-use-policy/): users may not
  "attempt by any means to automate download of material from HathiTrust or otherwise attempt to obtain
  material from HathiTrust in bulk (including but not limited to page images, page text, or metadata), other
  than specific products intended for this purpose such as the Hathifiles and Datasets." This covers
  public-domain volumes too.
- **Data API retired** 17 July 2024 (https://www.hathitrust.org/press-post/retirement-data-api/); HathiTrust
  points users to Research Datasets instead.
- **robots.txt** (https://babel.hathitrust.org/robots.txt): `User-agent: *` / `Disallow: /cgi/`, and every
  page-text, page-image and PDF endpoint lives under `/cgi/`.
- **HTRC transition FAQ** (March 2026 update): reading and downloading a public-domain item through the web
  interface by hand is still fine; public-domain dataset requests continue; Data Capsules ended
  30 September 2026; HTRC closes at the end of 2026.

So `scripts/fetch_hathi.py` was **not written**. The sanctioned route is a Research Dataset request
(https://www.hathitrust.org/member-libraries/resources-for-librarians/data-resources/research-datasets/).

## What the dataset route gives, and what it doesn't

- Text only: a zip of per-page OCR text files plus a METS XML file per volume, and bibliographic JSON.
  Page images are "only provided in limited cases, and by special approval".
- Delivered by **rsync to one static, non-NAT IP address** you give them after approval. A home connection
  usually has a changing IP, so this may need a fixed-IP host (e.g. a small cloud VM or a university machine).
- Two datasets matter here:
  - `ht_text_pd_open_access`: public domain excluding Google-digitized volumes. Non-Google researcher agreement.
  - `ht_text_pd`: all public domain including Google-digitized. Needs Researcher 1's **institution** to have
    signed Google's Distribution Agreement (list on the page above; George Mason is not on it), and binds you
    to that agreement's "no re-hosting, no sharing with third parties" terms.
- Both researcher agreements require:
  - Researcher 1 to be "the responsible permanent full-time faculty or staff member" with an institution and
    an institutional email;
  - **no distribution of the dataset** (clause 4 of the non-Google agreement), use only for the stated
    project, deletion at the end of the project and on request, and deletion of any volume later found to be
    in copyright.
- Consequence for the plan: the texts **cannot go to the public HF dataset** `captgouda24/murdock-recode`.
  Whether a private HF repo readable only by the owner counts as "distribution" is unclear. The draft below
  asks.

## Volume list

- `data/sources/hathi_open_volume_ids.txt`: 898 distinct htids, one per line (the list to attach).
- `data/sources/hathi_open_volumes.csv`: same 898 with rights, our reference keys, entry types, copyright
  class and EA datapoints served.
- Built from `source_availability.csv` rows with `where == hathitrust`, `status == open`, rights not
  ic/icus/und: 1,031 reference rows → 898 volumes (450 books, 448 journal volumes; rights pd 445, pdus 445,
  cc-zero 4, cc-by-nc-nd-4.0 3, cc-by-nc-4.0 1).

## Things to fill in or decide before sending

1. Researcher 1: who is the permanent faculty/staff member and institution? If you are not one, a faculty
   collaborator has to be Researcher 1 and the data lives on machines they control.
2. Which dataset: `ht_text_pd` only works if that institution signed with Google. Otherwise ask for
   `ht_text_pd_open_access` and accept that Google-digitized volumes are out.
3. A static IP to give them after approval.
4. Whether HathiTrust may share the proposal (the draft says yes).
5. Attach the researcher agreement, signed (links on the datasets page), and `hathi_open_volume_ids.txt`.

## Draft email

To: support@hathitrust.org (the address named in both researcher agreements)
Subject: Research Dataset Request

> Dear HathiTrust,
>
> My name is Nicholas Decker, and I am an economist who is researching the reliability of George P. Murdock's
> Ethnographic Atlas, the cross-cultural dataset of 1,291 societies that economists use widely. I am re-coding
> its variables with language models, grounding each code in quoted passages from the same ethnographies
> Murdock cited, and I would like rsync access to a subset of [ht_text_pd / ht_text_pd_open_access]: the 898
> public-domain and Creative Commons volumes listed in the attached file, which hold about 1,030 of Murdock's
> 3,477 cited sources (roughly 450 books and 450 journal volumes).
>
> Researchers: [Researcher 1 name, title, institution, country]; Nicholas Decker, [affiliation], United States.
>
> The research compares Murdock's published codes with codes recovered from his own sources and measures where
> and why they disagree. The outputs are a dataset of re-coded variables, each with page-level citations and
> short quotations, and a paper on the Atlas's measurement error. The full texts will not be redistributed; only
> the codes, citations and short quotations will be published. You may share the details of this proposal.
>
> One question: our working copies of texts live in a private Hugging Face dataset readable only by me, so that
> my own analysis jobs can reach them. Would keeping the HathiTrust texts there count as distribution under the
> researcher agreement, or should they stay only on the rsync host?
>
> Is this subset something you can approve?
>
> Sincerely,
> Nicholas Decker
