# Coding rules, pass v1 (frozen 2026-12-24 before any coding)

You are coding societies from the ethnographic sources George Murdock himself cited. Codebook: `codebook.md`. Societies and
their texts: `societies.csv`. Texts: `pages/<file>`, OCR with a marker line per scan leaf: `@@ leaf=57 page=41 how=ia`.

**Blindness.** Code only from the texts. Do not open anything outside this folder, search the web, or use what you remember of
the Ethnographic Atlas, D-PLACE, the SCCS, or other literature. If you recall Murdock's code, ignore it.

**What to code.** The society named, at `focal_group` / `focal_year` if the text distinguishes. All 24 variables, one record each.
1. Read the preface, table of contents and index first. Then search the text for each variable with several terms (in the text's
   own language; allow for OCR errors and native terms) and read the surrounding pages, not just the matching line. Read whole
   chapters on economy, marriage, kinship and government where they exist.
2. Choose a code only if the text supports it. If the text says nothing: `not_stated`. If it conflicts, or is too vague to choose
   between categories: `ambiguous`. In both cases put your best single code in `best_guess`, or null if there is no basis at all.
3. Subsistence shares (EA001-005) are rarely stated. Use a code only if the text gives a proportion, says the activity is absent, or
   describes it as so dominant or trivial that one bin follows. Otherwise `ambiguous` with a `best_guess`; best guesses across
   the five should add up to about 100%.
4. Search actively for evidence against your code and record it in `contrary`. Do not smooth over conflicts between sources.
5. An activity's absence needs a quote too (e.g. a statement of what they live on). Absence inferred only from silence is `not_stated`.

**Quotes** are verbatim from the text file, OCR errors included, at most about 40 words; use ` ... ` for an omission. Give the file
name, leaf, and the printed page (check it against running heads; use null if unknown).

**Tag** each quote with how the author knows it:
- `observed`: a specific scene, case or act the author witnessed. Reserve it for this.
- `count`: a census, genealogy, survey or other tally.
- `estimate`: the author's own rough figure.
- `informant`: a named or described local told the author.
- `hearsay`: second-hand, "it is said", other travellers' reports.
- `reconstruction`: former practice, recalled or reconstructed.
- `norm`: what people should do, not what they do.
- `author_generalisation`: a flat general statement whose basis is not given. This is the usual case.

**Flags** (list, may be empty): `about_subgroup`, `about_neighbours`, `focal_mismatch` (different group or period from the focal one),
`post_contact_change`, `moralising`, `legend_or_joke`, `exaggeration_suspected`, `translated_quote`.

**Validity.** `validity` is 0-1: how likely the coded claim was true of the society, given how the author knows it. `confidence` is 0-1:
how clearly the text supports this category. A plain rumour can have high confidence and low validity. Explain either in a few words
when it is below 0.6.

## Output: `records/<soc_id>.jsonl`, one JSON object per line
First one context line per source:
{"record":"context","soc_id":"","source":"<file>","author_role":"","fieldwork":"","place_and_subgroup":"","length_of_stay":"","language":"","conditions":[],"stated_reliability":"<what the author says about how they know, with leaf>","text_problems":""}
Then 24 lines:
{"soc_id":"","variable":"EA012","code":"EA012-8","best_guess":null,"confidence":0.8,"validity":0.8,"evidence":[{"text":"<file>","leaf":57,"page":"41","quote":"","tag":"","flags":[]}],"contrary":[],"reason":"<one or two sentences>"}

Run `python3 check_records.py codebook.md pages records/<soc_id>.jsonl` after each society and fix every problem honestly: correct the
quote or leaf from the text, or drop the quote and reconsider the code. Never alter a quote merely to pass.

## Run notes (procedure only; the rules above are unchanged)
- 2026-12-24, batch 1 (Eh1, Ca37, Se1): r1 and r2 both Opus; Opus adjudicator.
- 2026-12-24, batch 2 (all other societies): r1 Opus, r2 Sonnet, Opus adjudicator. Changed because two runs of one model gave the same
  code every time both coded, and missed the same passages, so their agreement was not independent evidence.
- Ghilzai, Sumbanese and Seminole added when open-access copies completed their sources. Tucano waits for OCR.
