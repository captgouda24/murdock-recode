# Plan

## Phase 0: Setup and literature
- Literature check: earlier LLM coding of eHRAF and cross-cultural data; EA reliability studies; corrections to the EA (Bondarenko, Korotayev, Giuliano–Nunn).
- Pull the EA, SCCS and Murdock's source bibliography from D-PLACE (open data, CC BY).

## Phase 1: Source availability
- Match Murdock's sources to the Internet Archive and HathiTrust full text. Record copyright status for each source.
- Pick the pilot: about 50 SCCS societies with public-domain full text.

## Phase 2: Pilot coding
- 10–15 variables: plough use, settlement pattern, jurisdictional hierarchy (local and above), cousin marriage, post-marital residence, descent, female participation in agriculture, subsistence shares, class stratification.
- Pipeline: OCR, then passage retrieval, then coding with Murdock's codebook word for word. Every code needs a verbatim quote and page number (checked automatically), a confidence score, and a "not stated" option. Several models and several samples per code.
- The model never sees the EA codes.
- Contamination check: a run from model memory with no source text.

## Coding pass design (approved 2026-12-12, to-do m07)

The pass asks two questions about every society × variable:
1. **Reliability.** Coding the same sources again, from scratch, do we get Murdock's code? Disagreements here are
   coding noise or arbitrary judgement calls.
2. **Validity.** Even where the code matches the source, should we trust the source? A source can repeat a legend,
   exaggerate, report a joke as fact, describe one unrepresentative group (a mission village, a chief's
   household), describe unusual years (famine, war, resettlement), or simply be wrong.

Each code is tied to the exact passages behind it, so both questions can be answered claim by claim.

### Inputs
- **Texts:** page-chunked OCR of the scans in our Hugging Face datasets (`texts/ia/...`, later `texts/hathi/...`).
  Each chunk keeps the printed page number from the scan's page map (`_page_numbers.json` for IA). Where the
  page map is missing, use the scan's leaf number and mark it `page_kind: "leaf"`.
- **Which sources:** for each society, the references Murdock cited (`data/sources/ea_society_sources.csv`).
  Coding only his sources tests reliability. Other sources found later (eHRAF, newer ethnographies) feed a
  separate, labelled validity check, never the reliability score.
- **Codebook:** Murdock's variable definitions and code categories, word for word, from the D-PLACE EA files.
  The model never sees the EA's code for the society.

### Retrieval
- Pages are split into chunks of about one page, keeping paragraph breaks.
- For each variable, a fixed query set (written once per variable, from the codebook plus synonyms in English,
  French, German and Spanish) selects candidate chunks. A cheap model, or simple keyword scoring, ranks them.
  The top chunks, plus the neighbouring page on each side, go to the coding model.
- If HRAF licenses eHRAF, its paragraph-level subject codes (Outline of Cultural Materials) replace this step for
  the documents it holds: ask for the paragraphs tagged with the matching subject codes.
- Retrieval misses are logged. For the pilot, also run whole-source reading on a subset to measure how much
  retrieval loses.

### Output record (one per society × variable × run)
- **code:** one of Murdock's categories, or `not_stated` (the sources don't say) or `ambiguous` (they say
  conflicting things and no rule settles it).
- **evidence:** one or more verbatim quotes, each with source key, page, and the chunk id. Quotes are checked
  automatically against the OCR text (fuzzy match ≥ 95%); a quote that fails is dropped and the record is
  flagged.
- **murdock_source:** which of Murdock's cited references supports the code (his notes rarely say; this is our
  best guess at the passage he coded from).
- **contrary:** passages that point to a different code, with the same fields.
- **confidence:** 0–1, plus a one-line reason.
- **verdict vs Murdock** (filled in afterwards by comparing with the EA, never shown to the coder):
  `agree`, `disagree`, `unsupported` (Murdock coded it but his sources say nothing about it), or
  `not_in_sources` (the sources we hold don't cover it, e.g. missing pages).

### Evidential tags (per quoted passage)
How does the source know this? One of:
- `observed`: the ethnographer saw it (e.g. "I attended three weddings").
- `informant`: a named or described informant told them.
- `hearsay`: reported second-hand, "it is said", rumours about neighbours.
- `reconstruction`: an elder's recollection, or the ethnographer's reconstruction of "former" practice.
- `norm`: a statement of the rule ("men should marry their mother's brother's daughter") rather than practice.
- `count`: a census, survey, genealogy or other count, with the number given.

Plus flags: `generalisation` (claims about "the X" from one village), `about_subgroup` (true only of chiefs, a mission village, etc.), `about_neighbours`, `humour_or_legend`,
`translated_quote` (the ethnographer quoting another author).

### Context fields (per source, filled once)
Date(s) of fieldwork; place(s) and which subgroup; ethnographer and their role (missionary, colonial officer,
trained anthropologist, traveller); length of stay; language used (own command, interpreter); unusual conditions
at the time: famine, epidemic, missionisation, colonial disruption, forced resettlement, war. Much of this sits
in prefaces and introductions, so the first and last pages of each source always go to the model once.

### Models, runs and cost
- **Coder:** Claude Opus 5.5 (current default). Three independent runs per society × variable, at varied
  retrieval order, for a within-model reliability measure; one Sonnet 5.5 run as a second model.
- **Contamination check:** one run with no source text ("what does the Ethnographic Atlas say about X's
  descent?"). High agreement with the EA there and low support in the text means the model is remembering, not
  reading.
- **Cost, in API-equivalent terms** (one 10x plan-week ≈ $3,000): pilot $100–200; one full Opus pass over the
  ~300M-token corpus $2–3k (about one plan-week); three Opus runs plus one Sonnet run $4–6k. The evidential
  tags and context fields add about 20–30%. Re-OCR of bad scans: about $250 with Haiku 5.5.

### Pilot
- **Societies:** SCCS societies with at least half their EA datapoints covered by sources we hold: 59 now, 91
  if HathiTrust's public-domain scans become available. SCCS overlap gives a second, independent coding to
  compare against.
- **Variables:** about 10, chosen with the EA vs SCCS comparison table (being built now): include some where
  the two codings agree well (to check the pipeline) and some where they disagree most (where re-coding matters).
  Starting list as in Phase 2: plough, settlement pattern, jurisdictional hierarchy, cousin marriage,
  post-marital residence, descent, female agricultural work, subsistence shares, class stratification.
- **Before scaling:** freeze the prompts, query sets and codebook wording, and pre-register them.

### Validation
- **Human sample (later, after the pilot):** a few hundred society × variable pairs, coded blind by trained
  coders from the same passages, stratified by verdict and confidence.
- **Correction:** use the human sample with the Ludwig–Mullainathan–Rambachan method, so regressions that use
  LLM codes have valid standard errors.
- **Validity checks:** for flagged passages (hearsay, norms, generalisations, unusual conditions), compare with
  later or independent ethnographies where we have them.

### Example output record
```json
{
  "society": "SCCS-17 / EA Ab19",
  "variable": "EA012 post-marital residence",
  "run": "opus-5.5-r1",
  "code": "patrilocal",
  "confidence": 0.8,
  "confidence_reason": "Two observed cases and an explicit rule agree; one contrary statement for chiefs only.",
  "evidence": [
    {"source": "doe1931", "page": "84", "page_kind": "printed", "chunk": "doe1931-p084-2",
     "quote": "the bride is taken to her husband's father's compound",
     "tag": "observed", "flags": []},
    {"source": "doe1931", "page": "12", "page_kind": "printed", "chunk": "doe1931-p012-1",
     "quote": "a man should bring his wife to his father's village",
     "tag": "norm", "flags": ["generalisation"]}
  ],
  "contrary": [
    {"source": "roe1909", "page": "210", "quote": "the sons of chiefs live with the wife's people for some years",
     "tag": "hearsay", "flags": ["about_subgroup"]}
  ],
  "murdock_source": "doe1931",
  "context": {"fieldwork": "1926-28", "place": "northern villages", "ethnographer_role": "colonial officer",
              "stay_months": 18, "language": "interpreter", "conditions": ["recent famine"]},
  "verdict_vs_murdock": "agree"
}
```
(Society and source keys above are made up, for illustration only.)

## Phase 3: Evaluation
- Kappa: LLM vs. EA, LLM vs. SCCS, EA vs. SCCS.
- Blind human audit of a stratified sample.
- Pre-register the codebook and prompts before scaling up.

## Phase 4: Scale-up and economics
- Full EA (negotiate eHRAF access with HRAF).
- Re-estimate headline persistence regressions with the instrument correction.
- Coding each source separately, ethnographer effects, panel.

## Risks
Contamination from memorized EA codes; filling gaps with regional stereotypes; focal-date mismatch; Murdock's categories framing the codes; Galton's problem; licensing.
