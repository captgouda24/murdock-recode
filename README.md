# murdock-recode

Recoding Murdock's *Ethnographic Atlas* (EA) from its source ethnographies with LLMs.

Goals:
1. **Validate** the existing EA codes: recode them blind from Murdock's own sources and measure agreement with the EA and with the SCCS.
2. **Measurement-error correction**: use the two independent codings (Murdock and LLM) as instruments for each other in the major cultural-persistence regressions.
3. **Code each source separately**: measure how much sources disagree and estimate ethnographer effects (gender, profession, era).
4. **Panel**: code each source at its own observation date.
5. **New variables** not in the EA.

See [`docs/PLAN.md`](docs/PLAN.md). Data rules: [`DATA_STORAGE.md`](DATA_STORAGE.md). Dataset inventory: [`data/MANIFEST.md`](data/MANIFEST.md).

## Storage
- Code, codebooks, prompts, EA/SCCS codes, LLM outputs: this repo.
- Source corpus (scans, OCR, passages): HF dataset `captgouda24/murdock-recode`. **It is public**, so it may hold only public-domain or openly licensed material. In-copyright sources need a separate private location (not yet chosen).
- **Never** stored anywhere outside a licensed environment: eHRAF text and anything from a HathiTrust data capsule.
