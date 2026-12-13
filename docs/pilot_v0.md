# Pilot v0: hand-coding three societies from the held texts

**What this is.** A test of the "Coding pass design" in `docs/PLAN.md`, run by hand before any pipeline is built. Claude read the scans directly, with no API calls, and wrote one record per society × variable using the PLAN schema. Output: `data/pilot/v0/records.jsonl` (48 records = 3 societies × 16 variables).

**Variables:**
- Subsistence shares: EA001–005
- Sexual division of labour: EA050–054
- Community size: EA031
- Premarital sex: EA078
- Headman succession: EA072
- Controls: EA066 class, EA043 descent, EA027 cousin terms

Codes and labels are taken from `data/dplace/ea/codes.csv`.

## Societies and texts

| Society | EA sources | Read | Not held |
|---|---|---|---|
| Andamanese Eh1 (SCCS 79) | man1882; radcliffebrown1922 | both | none |
| Garo Ei1 (SCCS 69) | burling1963; playfair1909 | Playfair 1909 | Burling 1963 (in copyright) |
| Abipón Sh3 (SCCS 183) | dobrizhoffer1822; metraux1946chaco | Dobrizhoffer vol. II | Métraux 1946 |

All three were chosen because EA and SCCS disagree on several pilot variables. They also cover three regions: Andamans, NE India and the Chaco.

**Two of the four HF items were wrong. Both must be fixed before any pipeline run.**
- `texts/ia/radcliffebrown1922/dli.ernet.233845` is **not Radcliffe-Brown**. It is a 1979 Mittal reprint of Mouat, *Adventures and Researches among the Andaman Islanders* (1863), mislabelled in the DLI metadata. The pilot used archive.org `andamanislanders00radc` (Cambridge 1922) instead.
- `texts/ia/dobrizhoffer1822/anaccountabipon00colegoog` holds **vol. I only**, which covers Paraguay's geography and natural history. The Abipón ethnography is in vols II–III. The pilot used `accountofabipone02dobr` and `03dobr`. The availability tables count this source as covered.

So 1 of 4 "held" items is the wrong book and 1 of 4 is the wrong volume. Every item needs a title-page and running-head check before it counts as held: see "Changes" below.

## Results against Murdock's EA codes (48 records)

| Verdict | Andamanese | Garo | Abipón | Total |
|---|---|---|---|---|
| agree | 12 | 9 | 9 | 30 |
| disagree | 2 | 0 | 0 | 2 |
| unsupported (text cannot fix a bin; best guess consistent) | 2 | 2 | 5 | 9 |
| not_in_sources (Murdock's code must come from the unheld source) | 0 | 5 | 2 | 7 |

Among the 32 records where the held texts support a code, Murdock agrees on 30.

**The two disagreements, both Andamanese:**
1. **EA001 gathering.** Man (p.123) estimates "one-third" of food as roots, fruits and honey, which is the 26–35% bin. Murdock coded 36–45%. That is defensible because the EA definition counts small land fauna (iguana, larvae) as gathering. This is a *definitional* disagreement, not a reading error, so the prompt must quote the EA definition.
2. **EA027 cousin terms.** Murdock coded Eskimo, following Man. Radcliffe-Brown (pp.63–65) reads Man's list as using sibling terms for cousins, which is Hawaiian. Murdock's own EA comment already records this conflict. The pipeline should show the model the EA comment field and record both readings when the sources conflict.

**Against SCCS:** 21 agree and 7 disagree, with 7 consistent but unbinnable and 12 n/a. In every disagreement the held text sides with EA, not SCCS:
- Andamanese gathering: SCCS has <10%, against Man's one-third.
- Andamanese fishing (sex): SCCS has "males predominantly", against Man pp.145–146, where women's net fishing is said to yield more.
- Garo fishing: SCCS has "none", against Playfair p.48, "fish form an important item".
- Garo hunting (sex): SCCS has "task absent", against Playfair p.48, men spear animals in drives.
- Garo agriculture: SCCS has "<50%", against "essentially an agriculturist".
- Abipón gathering (sex): SCCS has "females exclusively", against p.432, honey is "the business of the men".

This is three societies, so it is anecdote, not estimate. It does suggest the EA–SCCS gaps in `docs/ea_sccs_comparison.md` are partly SCCS coding error rather than EA error.

## How often the sources could not support a code

**Subsistence shares (EA001–005), 15 records.** Only 7 got a bin:
- 4 because the activity is absent (no farming or herding). Those are easy.
- 3 from general statements such as "essentially an agriculturist", plus Man's one-third estimate.

The other 8 are "ambiguous" or "not_stated". No source gives proportions beyond Man's single estimate. **Murdock's share bins are mostly his own judgement, not something a text states.** The pipeline must be allowed to say "unsupported as a precise bin" and give a `best_guess`. Otherwise it will invent precision. Scoring agreement on these needs a ±1-bin tolerance, reported separately.

**Sex division (EA050–054).** Answerable whenever the text describes the task. The hardest case is "differentiated but equal" versus "males/females more": the sources almost never weigh the work. Man p.146 is the one exception, and it is hearsay.

**EA031 community size.** Answered for 1 of 3. Garo settlement size changed under pacification (p.40: villages of "two or three hundred houses" in "former days", now "small hamlets"). Dobrizhoffer gives only the nation's total of about 5,000.

**Norms (EA078, EA072, EA066, EA043).** Usually answerable, and nearly always with a contrary passage or a qualification (14 of 48 records carry `contrary`). EA078 Garo is the clearest validity case:
- the matching rule (p.68: "no obloquy … unless she is found later to be an expectant mother") is an **Atong subgroup** custom, said to be "no longer in favour";
- Playfair's general judgement (p.70) is that unmarried women's "moral standard … is a high one".

Murdock's code matches the subgroup rule word for word.

## Evidential mix (80 quotes)

| Tag | Count | Flag | Count |
|---|---|---|---|
| observed | 65 | generalisation | 8 |
| norm | 6 | about_subgroup | 6 |
| informant | 4 | translated_quote | 2 |
| reconstruction | 2 | | |
| translated_quote | 2 | | |
| hearsay | 1 | | |

**"observed" is inflated.** Most passages are the author's flat general statements ("The Garo is essentially an agriculturist"). From the sentence alone you cannot tell whether the author saw it, was told it, or assumed it. Proposals:
- an `author_generalisation` tag, kept separate from `observed`. Reserve `observed` for first-person, dated or specific scenes;
- an `estimate` tag for statements like Man's "it may be fairly estimated that one-third".

**Validity issues met in only three societies:**
- depopulation before fieldwork (Radcliffe-Brown p.17, Andaman syphilis from about 1870);
- pacification changing settlement size (Garo);
- a dying subgroup custom (Atong);
- missionary moralising (Dobrizhoffer p.41: Abipón youths "never indulge in licentious gratifications");
- sources contradicting each other (Man vs Radcliffe-Brown on chiefs and on cousin terms);
- a mission sub-case that the "wild Abipones" passages may not describe (the EA sub-case is "those in contact with mission").

The `context` block covers ethnographer and conditions. It also needs `focal_mismatch`: whether the passage describes the EA focal group and year.

## OCR and page mapping

- **`_djvu.txt` has no page breaks.** Page attribution needs `_djvu.xml` (one OBJECT per leaf) plus `_page_numbers.json`. The pilot fetched both from archive.org. HF stores only the djvu.txt.
- **Off-by-one.** djvu.xml OBJECT index *i* is `leafNum` *i+1*. Checked on 3 items by matching against running heads: shift +1 gave 319, 425 and 387 matches; shift 0 gave none.
- **Gaps.** `page_numbers.json` has gaps (Radcliffe-Brown leaves 53 and 55), which need interpolation.
- **DLI items** (Man, Playfair) have no `page_numbers.json`. A running-head inference (offset mode in a ±12-leaf window) was checked against the heads by hand. Final check of the stated pages against the automatic map: **13 of 80 citations (16%) differ**:
  - Playfair: 10, off by 2 in places, apparently where plates are inserted;
  - Radcliffe-Brown: 3, at the two gap leaves;
  - Man: none among cited pages (one uncited leaf was wrong: 224 → 183, against a head reading 179).
  
  An automated pipeline would have cited wrong pages at about that rate.
- **OCR noise is heavy but quotable.** Examples: `nohma`/`nolr(yni` for nokma/nokrom, `tlieir`, `Garo*s`, `thp^`, `u^`, `chchhe`, broken `-` hyphenation, double spaces. An automated check (rapidfuzz `partial_ratio` ≥ 90 against the cited leaf ±2, after normalising whitespace and hyphens) verified **79 of 80** quotes. The miss was a quote with an internal "…" elision. Quote verification must split on ellipses.
- The 1822 English Dobrizhoffer is a translation, so quotes are translated. Its OCR was the cleanest.

## Time per record

Wall clock is not meaningful here: the work was interleaved with fixing the wrong-book and wrong-volume items. By effort:
- an easy record (absent activity, explicit descent) took 1–2 searches;
- sex-division and norm records took 3–6 searches plus reading 2–5 pages each;
- shares took the longest and produced the least.

About a third of total effort went to **page mapping and source verification**, not to coding. Roughly, 48 records cost about 150 regex searches and about 90 pages read.

## Changes for the real pipeline

**Sources and texts**
1. **Verify every held item** before coding. Match the title page against the bibliography entry (author, title, year), and check volumes with running heads. Store `verified_item: true/false`, plus which volumes are present, in the availability table. Fix the two HF items above.
2. **Store `_djvu.xml` (or hOCR) and `_page_numbers.json` on HF** next to every djvu.txt, all public domain. Build a `pages.jsonl` per item with `{leaf, page, page_kind: printed|interpolated|running_head|inferred}`. Apply the +1 shift, check the map against running heads, and fall back to running-head inference for DLI scans. Cite only pages whose `page_kind` is printed or running_head; flag the rest.

**Retrieval**
3. Use **per-variable keyword lists plus a table-of-contents/index lookup.** Every useful passage here was found by small keyword sets, for example:
   - premarital: chastity, unchastity, virgin, lapse, intercourse, marriage;
   - succession: chief, headman, succeed, hereditary, nokma;
   - division of labour: women + {fish, dig, collect, gather}.
   
   Use a window of the matched leaf ±1. The printed index (Playfair, Radcliffe-Brown) was a better locator than full-text search. Keep retrieval recall-oriented and send 10–20 page windows per variable. For EA027, search vocabularies for "cousin".

**Prompt**
4. Include the **full EA code definitions** (EA001's "small land fauna" rule; EA050 code 8 "sex diff unspecified"), Murdock's **EA comment** for the society/variable, and the **focal group and year**. Do not show the model Murdock's code itself in the blind run.

**Schema additions**
5. Add:
   - `best_guess` (when `code` is ambiguous or not_stated);
   - `verdict_vs_sccs`;
   - `focal_mismatch`;
   - an `estimate` tag;
   - an `author_generalisation` tag;
   - a `definition_issue` flag;
   - `leaf` on each evidence item, as well as page.
   
   Split verdicts into agree / disagree / unsupported (held text can't fix the code) / not_in_sources (Murdock's code relies on an unheld source). They mean very different things for reliability.

**Scoring**
6. Score shares with ±1-bin tolerance and report them separately. Expect about half "unsupported".
7. **Validity is not a separate pass.** The flags that matter (subgroup, dated custom, missionary, post-contact change) come out of the same reading. The coding prompt should ask for them directly, with the contrary passages.

**Next step:** run the automated version on the same 48 cells and compare it with these hand records, as the first reliability benchmark. Then scale to the roughly 20 societies with all sources held *and verified*.
