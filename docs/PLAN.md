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
