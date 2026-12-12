# Data manifest

Every dataset: source, date retrieved, size, SHA-256, location (repo path + branch, or HF URL), **copyright status** (`public-domain` | `in-copyright` | `licensed-no-redistribution` | `open-CC-BY` ...).

The copyright column decides what can go into a public release later. Never leave it blank.

| Dataset | Source | Retrieved | Size | SHA-256 | Location | Copyright |
|---|---|---|---|---|---|---|
| `data/dplace/ea/data.csv` | https://github.com/D-PLACE/dplace-dataset-ea @ 5aa46ee (v3.3) | 2026-12-12 | 14.0 MB | `69c3ce90ae8a11ac…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/dplace/ea/sources.bib` | https://github.com/D-PLACE/dplace-dataset-ea @ 5aa46ee (v3.3) | 2026-12-12 | 996 KB | `ee682cf0bfd20f8c…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/dplace/ea/societies.csv` | https://github.com/D-PLACE/dplace-dataset-ea @ 5aa46ee (v3.3) | 2026-12-12 | 173 KB | `0c665e055fa1fa73…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/dplace/sccs/data.csv` | https://github.com/D-PLACE/dplace-dataset-sccs @ 734044b | 2026-12-12 | 35.4 MB | `9c948569221994b3…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/dplace/sccs/sources.bib` | https://github.com/D-PLACE/dplace-dataset-sccs @ 734044b | 2026-12-12 | 107 KB | `75c05a5dbf282052…` | GitHub `murdock-recode` @ `main` | open-CC-BY-NC-4.0 |
| `data/sources/ea_sources.csv` | built by scripts/build_source_list.py from data/dplace/ea | 2026-12-12 | 476 KB | `20c944c02650913e…` | GitHub `murdock-recode` @ `main` | derived (CC-BY-NC-4.0) |
| `data/sources/ea_society_sources.csv` | built by scripts/build_source_list.py from data/dplace/ea | 2026-12-12 | 290 KB | `5c23d2511f6b9c57…` | GitHub `murdock-recode` @ `main` | derived (CC-BY-NC-4.0) |
| `data/sources/matches_hathi.csv` | scripts/match_hathi.py against HathiTrust hathi_full_20261201.txt.gz (1.24 GB, SHA-256 0a5f60e9a9d332cb…; not stored, re-downloadable) | 2026-12-12 | 5.7 MB | `92dd45095c7bee07…` | GitHub `murdock-recode` @ `main` | derived from HathiTrust catalog metadata (CC0) |

HF dataset (**public**): https://huggingface.co/datasets/captgouda24/murdock-recode. Upload only rows whose copyright status is `public-domain` or `open-*`.

Notes:
- `data/dplace/ea/` and `data/dplace/sccs/` are complete copies of each dataset's `cldf/` folder (codes, variables, societies, data, sources.bib, licence). Rebuild them with `python3 scripts/download_dplace.py`.
- The SHA-256 column is shortened to 16 hex characters. Run `sha256sum <file>` for the full value.
