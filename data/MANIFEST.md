# Data manifest

Every dataset: source, date retrieved, size, SHA-256, location (repo path + branch, or HF URL), **copyright status** (`public-domain` | `in-copyright` | `licensed-no-redistribution` | `open-CC-BY` ...).

The copyright column decides what can go into a public release later. Never leave it blank.

| Dataset | Source | Retrieved | Size | SHA-256 | Location | Copyright |
|---|---|---|---|---|---|---|
| `data/dplace/ea/data.csv` | https://github.com/D-PLACE/dplace-dataset-ea @ 5aa46ee (v3.3) | 2026-12-12 | 14.0 MB | `69c3ce90ae8a11ac…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/dplace/ea/sources.bib` | https://github.com/D-PLACE/dplace-dataset-ea @ 5aa46ee (v3.3) | 2026-12-12 | 996 KB | `ee682cf0bfd20f8c…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/dplace/ea/societies.csv` | https://github.com/D-PLACE/dplace-dataset-ea @ 5aa46ee (v3.3) | 2026-12-12 | 173 KB | `0c665e055fa1fa73…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/pilot/v0/records.jsonl` | Hand-coded pilot (Claude reading IA scans of man1882, radcliffebrown1922 [archive.org andamanislanders00radc], playfair1909, dobrizhoffer1822 vols II–III); see docs/pilot_v0.md | 2026-12-13 | 64 KB | `867be3fbe9ac0280…` | GitHub `murdock-recode` @ `main` | derived; quotes from public-domain texts |
| `data/dplace/sccs/data.csv` | https://github.com/D-PLACE/dplace-dataset-sccs @ 734044b | 2026-12-12 | 35.4 MB | `9c948569221994b3…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/dplace/sccs/sources.bib` | https://github.com/D-PLACE/dplace-dataset-sccs @ 734044b | 2026-12-12 | 107 KB | `75c05a5dbf282052…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/sources/ea_sources.csv` | built by scripts/build_source_list.py from data/dplace/ea | 2026-12-12 | 476 KB | `20c944c02650913e…` | GitHub `murdock-recode` @ `main` | derived (CC-BY-NC-4.0) |
| `data/sources/ea_society_sources.csv` | built by scripts/build_source_list.py from data/dplace/ea | 2026-12-12 | 290 KB | `5c23d2511f6b9c57…` | GitHub `murdock-recode` @ `main` | derived (CC-BY-NC-4.0) |
| `data/sources/matches_hathi.csv` | scripts/match_hathi.py against HathiTrust hathi_full_20261201.txt.gz (1.24 GB, SHA-256 0a5f60e9a9d332cb…; not stored, re-downloadable) | 2026-12-12 | 5.7 MB | `92dd45095c7bee07…` | GitHub `murdock-recode` @ `main` | derived from HathiTrust catalog metadata (CC0) |
| `data/sources/raw/ia_responses.jsonl` | scripts/match_ia.py: Internet Archive advancedsearch API responses (cache) | 2026-12-12 | 5.5 MB | `c4529918ed897732…` | GitHub `murdock-recode` @ `main` | IA metadata (no restriction stated) |
| `data/sources/matches_ia.csv` | scripts/match_ia.py from the cache above | 2026-12-12 | 0.9 MB | `07ccee754f605e2a…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/sources/journal_abbrev.csv` | LLM-expanded journal abbreviations (575 strings; 533 high, 26 medium, 16 low confidence; not yet verified against catalogs) | 2026-12-12 | 0.1 MB | `dce2131383d12c6b…` | GitHub `murdock-recode` @ `main` | own work |
| `data/sources/renewals.csv` | scripts/check_renewals.py against NYPL cce-renewals @ ebb6156 (https://github.com/NYPL/cce-renewals, CC0; 445,386 renewal records 1950–1991; not stored, re-clonable) | 2026-12-12 | 185 KB | `561c2b9b634c99d8…` | GitHub `murdock-recode` @ `main` | derived (CC0 source) |
| `data/sources/candidates_to_verify.csv` | scripts (container/reprint candidates for not-found refs) | 2026-12-12 | 0.2 MB | `e2b5e378a9aa4ad8…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/sources/candidates_verified.csv` | LLM verdicts on candidates_to_verify.csv (697 rows; from model knowledge, not checked against outside sources) | 2026-12-12 | 0.3 MB | `84a65356737c0338…` | GitHub `murdock-recode` @ `main` | own work |
| `data/sources/source_availability.csv` | scripts/combine_matches.py (now incl. verified candidates, journal volumes, renewals, US gov works) | 2026-12-12 | 0.5 MB | `6fd917abf0b8da82…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/sources/society_availability.csv` | scripts/combine_matches.py | 2026-12-12 | 0.1 MB | `d4567185dd566ee5…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/sources/fetch_ia_log.csv` | scripts/fetch_ia.py: log of every file fetched from Internet Archive and where it went | 2026-12-12 | 0.1 MB | `d733e9606ecffcbe…` | GitHub `murdock-recode` @ `main` | own work |
| HF `captgouda24/murdock-recode` `texts/ia/<key>/<identifier>/` | Internet Archive scans of US-public-domain sources (≤1930): OCR text, page numbers, text PDF, metadata. 225 references, 522 files | 2026-12-12 | 4.56 GB | per file in log | HF public dataset (main) | public domain (US) |
| HF `captgouda24/murdock-recode-private` `texts/ia/<key>/<identifier>/` | Internet Archive scans of 1931+ sources (possibly in copyright, incl. those found unrenewed). 115 references, 250 files | 2026-12-12 | 2.36 GB | per file in log | HF private dataset (main) | in copyright or uncertain; private only |
| `data/sources/hathi_open_volumes.csv` | source_availability.csv rows where == hathitrust, status == open (rights not ic/icus/und): 1,031 refs → 898 distinct volumes | 2026-12-12 | 0.1 MB | `aeb7ad3376f0d9db…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/sources/hathi_open_volume_ids.txt` | same 898 htids, one per line (for a HathiTrust dataset request) | 2026-12-12 | 25 KB | `04a50d3c30e02654…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/sources/hathi_ark_ia_map.csv` | archive.org advancedsearch (identifier-ark): 65 IA-digitized HathiTrust volumes → IA identifiers | 2026-12-12 | 5 KB | `a502019218db1eb9…` | GitHub `murdock-recode` @ `main` | IA metadata |
| `data/sources/raw/ia_hathi_responses.jsonl` | scripts/match_ia_hathi.py: archive.org advancedsearch responses for 652 volumes (pass 1) + 328 journal volumes (pass 2, by volume number); resume cache | 2026-12-12 | 2.6 MB | `a7b7463b4d872aa9…` | GitHub `murdock-recode` @ `main` | IA metadata |
| `data/sources/matches_ia_hathi.csv` | scripts/match_ia_hathi.py: IA candidates for open HathiTrust volumes not yet covered by IA downloads; `good` = verified copy (157 volumes, 153 not yet held = 148 IA items) | 2026-12-12 | 0.3 MB | `9c141b393b0cd5b8…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/sources/hathi_remaining.csv` | scripts/match_ia_hathi.py: 515 open HathiTrust volumes with no IA copy, by EA datapoints, with reader links | 2026-12-12 | 0.1 MB | `7b9c0a4cf7942273…` | GitHub `murdock-recode` @ `main` | derived metadata |
| `data/processed/ea_sccs_agreement.csv` | scripts/compare_ea_sccs.py from data/dplace (EA vs SCCS agreement, 126 variable pairs, 186 societies) | 2026-12-12 | 33 KB | `c77be38044dfdff8…` | GitHub `murdock-recode` @ `main` | derived from D-PLACE (CC BY-NC 4.0) |
| `data/processed/ea_sccs_confusion/` | scripts/compare_ea_sccs.py: one EA × SCCS cross-tab per pair (35 CSVs) | 2026-12-12 | 0.1 MB | per file (regenerate with the script) | GitHub `murdock-recode` @ `main` | derived from D-PLACE (CC BY-NC 4.0) |
| `data/sources/hathi_rereview_candidates.csv` | HathiTrust volumes to ask HathiTrust to re-review: US books/chapters 1934–1963, never reviewed (rights reason bib), no renewal found or US government; 36 references in 29 volumes (from source_availability + matches_hathi + renewals) | 2026-12-13 | 0.01 MB | `e984a8121a1c7939…` | GitHub `murdock-recode` @ `main` | catalogue metadata (own work) |
| `data/processed/society_source_profile.csv` | scripts/profile_sources.py: one row per EA society: number of sources and authors, source years, gap to focal year, post-coding sources, guessed author types | 2026-12-13 | 0.12 MB | `5b87cae05240e0a9…` | GitHub `murdock-recode` @ `main` | derived from D-PLACE EA (CC BY-NC 4.0) and own work |
| `data/processed/source_types.csv` | scripts/profile_sources.py: guessed author type per reference (missionary/colonial/traveller/professional/compilation/unknown) with confidence and cue | 2026-12-13 | 0.33 MB | `f02bd828723e09e0…` | GitHub `murdock-recode` @ `main` | derived from D-PLACE EA (CC BY-NC 4.0) and own work |
| `data/processed/author_concentration.csv` | scripts/profile_sources.py: authors who are a society's sole source, with societies and data points | 2026-12-13 | 0.01 MB | `2651354cb02248d3…` | GitHub `murdock-recode` @ `main` | derived from D-PLACE EA (CC BY-NC 4.0) and own work |
| `data/processed/contested_works.csv` | scripts/profile_sources.py: EA societies citing well-known contested ethnographies | 2026-12-13 | 0.00 MB | `f4ad039d8ca6d454…` | GitHub `murdock-recode` @ `main` | derived from D-PLACE EA (CC BY-NC 4.0) and own work |

HF dataset (**public**): https://huggingface.co/datasets/captgouda24/murdock-recode. Upload only rows whose copyright status is `public-domain` or `open-*`.

Notes:
- `data/dplace/ea/` and `data/dplace/sccs/` are complete copies of each dataset's `cldf/` folder (codes, variables, societies, data, sources.bib, licence). Rebuild them with `python3 scripts/download_dplace.py`.
- The SHA-256 column is shortened to 16 hex characters. Run `sha256sum <file>` for the full value.
