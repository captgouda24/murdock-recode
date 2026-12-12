# Literature review: recoding, correcting, and validating Murdock's Ethnographic Atlas

*Compiled 2026-12-12 for the murdock-recode project. Question from the PI: "Has anyone done this sort of project before? Really any recoding or even simple case criticism should be included."*

**Verification conventions.** Each item was checked against at least one primary or bibliographic source on the web (publisher page, DOI, repository, or the paper's own text). Notes:

- **[verified]**: title, authors, year and venue confirmed.
- **[partially verified]**: the item exists, but some detail (pages, volume, exact venue) comes from a secondary listing only.
- **[as cited]**: known only through a citation in another verified work. The primary text was not seen.
- **[unverified]**: plausible, but not confirmed. Check before citing.

Where no agreement statistic is reported, the summary says so. None were invented.

---

## Short answer

**No one has published a full, source-grounded recode of the Ethnographic Atlas (EA), with or without LLMs, that reports agreement between the new codes and Murdock's codes.** The work that exists falls into six groups:

1. **Corrections and transcription clean-ups.** Murdock's own corrections in later *Ethnology* installments; Goody's 1974 machine-readable version that applied them; Gray's 1998/1999 "Corrected EA"; Divale, Khaltourina and Korotayev's 2002 SCCS corrections; and the D-PLACE releases v1 to v3.3. These fix typos, data-entry errors, coordinates, language matches and focal years. They are not re-readings of the sources.
2. **Extensions.** New societies coded with Murdock's codebook: Siberia (2004), easternmost Europe (2005), Giuliano and Nunn (2018), the Zurich *Atlas vorkolonialer Gesellschaften* (1999, about 2,240 units), and Walter's "Extended Ethnographic Atlas" (2025).
3. **Indirect validation.** Bahrami-Rad, Becker and Henrich (2021) compare EA codes with DHS data on descendants; Rijpma and Carmichael (2016) compare them with Todd's family types; Fenske (2015) compares polygyny with the DHS.
4. **Old reliability and data-quality literature.** Naroll (1962); Rohner et al. (1973); Whyte (1978); White (1988, 1990); Bradley (1989); Ember et al. (1991). Most of it concerns the SCCS and HRAF-based codes, not the EA.
5. **Critiques.** Leach, Goody, and the reviews of Murdock's 1959 Africa map; Jerven (2011); Cogneau and Dupraz (2015); Lowes (2021); Kerby, Moradi and Odendaal (2025); an LSE workshop in April 2026, "Uses and Abuses of the Murdock Ethnographic Atlas."
6. **LLM coding of ethnographic text (2024 to 2026).** Small tests on HRAF excerpts (Syme et al. 2026; Goodall et al. 2026), GPT tests against Seshat (HiST-LLM 2024), and a few economic-history projects that use LLMs on travel accounts (Coetzee, Querci and others). None of them recodes EA variables.

---

## 1. Recodings, corrections, revisions and extensions of the EA

### 1.1 Murdock's installments and his own corrections
- **Murdock, G. P. (1962–1980). "Ethnographic Atlas," installments I–XXIX, *Ethnology*.** [verified as a series: Open Library describes 29 installments, 1962–1980]. Each later installment carried corrections and additions to earlier codes.
  - URL: https://openlibrary.org/works/OL1181936W
  - *Relevance:* the original coding is itself a sequence of revisions, so the version used matters. D-PLACE cites installments I–XXVII plus Barry (XXVIII), Korotayev et al. (XXX) and Bondarenko et al. (XXXI).
- **Murdock, G. P. (1967). *Ethnographic Atlas: A Summary*. Pittsburgh: University of Pittsburgh Press** (also *Ethnology* 6(2)). [verified] Summary data for 862 or 863 societies in 412 cultural clusters.
  - *Relevance:* the hard-copy volume lists cultural clusters and their "representative" societies. These are missing from the electronic files, and Kincaide, McGuirk and Nunn (2025, below) exploit them.
- **Goody, J. (depositor) (1974). *World Ethnographic Atlas, 1967–1971*. UK Data Archive study no. 4.** [verified] The Pittsburgh machine-readable file of the April 1967 summary, with the corrections and additions from later *Ethnology* issues (up to January 1971) entered by J. R. Goody in August 1974. 863 cultures.
  - URL: https://doc.ukdataservice.ac.uk/doc/4/mrdoc/UKDA/UKDA_Study_4_Information.htm
  - *Relevance:* the earliest documented "corrected EA." The corrections come from Murdock himself, not from re-reading the sources.
- **Murdock, G. P. (1981). *Atlas of World Cultures*. Pittsburgh: University of Pittsburgh Press.** [verified] A revised selection of 563 "better-described" societies in 150 more linguistically based clusters, with some revised codes.
  - URL: https://upittpress.org/books/9780822984856/
  - *Relevance:* Murdock's own second pass over a subset. Differences between the 1967 codes and the 1981 codes for the same society would be a cheap measure of how stable the coder's codes are. We found no paper that tabulates these differences.

### 1.2 Electronic and corrected versions
- **Gray, J. Patrick (1999 [vol. dated 1998]). "A Corrected Ethnographic Atlas." *World Cultures* 10(1): 24–85; codebook: Murdock, Textor, Barry, White, Gray and Divale (1999), "Ethnographic Atlas," *World Cultures* 10(1): 86–136.** [partially verified: title, journal and volume confirmed through ResearchGate, D-PLACE and the Bentzen codebook; page ranges differ slightly between sources]
  - URLs: https://www.researchgate.net/publication/228580573_A_corrected_ethnographic_atlas ; https://d-place.org/societysets/EA
  - The standard 1,267-society electronic EA used in economics. Gray reconciled the electronic file with the printed installments and fixed data-entry and transcription errors; the details are published in the article.
  - Known leftover problems: duplicated rows for Chilcotin and Tokelau (noted at https://devecondata.blogspot.com/2007/10/ethnographic-atlas.html).
  - *Relevance:* this is a correction of the file, not of the ethnographic coding. We found no published count of how many cells Gray changed. That is worth digging out of the *World Cultures* issue.
- **Divale, W., D. Khaltourina and A. Korotayev (2002). "A Corrected Version of the Standard Cross-Cultural Sample Database." *World Cultures* 13(1): 62–98.** [partially verified: listed on Wikipedia and in later works; full text not seen] Corrections to SCCS variables, many of them shared with the EA.
  - The UCI SCCS codebook records later fixes as well, for example Basque and Khmer subsistence variables that summed to 110% (http://eclectic.ss.uci.edu/~drwhite/courses/SCCCodes.htm).
- **Kirby, K. R., R. D. Gray, S. J. Greenhill, F. M. Jordan, et al. (2016). "D-PLACE: A Global Database of Cultural, Linguistic and Environmental Diversity." *PLOS ONE* 11(7): e0158391.** [verified] DOI: 10.1371/journal.pone.0158391
  - Assembles the EA for 1,291 societies: Murdock's installments plus Barry, Korotayev et al., Bondarenko et al. and Gray.
  - Changes: replaces pejorative names; re-matches societies to Glottolog languages; adjusts some coordinates.
  - Focal years: 3% before 1800, 25% in the 19th century, 69% from 1900 to 1950.
  - Shows that EA and Binford codes for the Pumé disagree because they rest on different fieldwork (different Pumé subgroups), and that focal years for matched EA and Binford societies can differ by more than 50 years.
  - Explicitly recommends that "researchers consider coding a random sample of the societies from the original ethnographic sources to assess inter-coder reliability." It reports no EA error audit.
  - *Relevance:* the dataset we will use, and an explicit call for the exercise we propose.
- **D-PLACE dataset releases, `D-PLACE/dplace-dataset-ea`, v3.0–v3.3 (Zenodo; v3.3 published 19 Dec 2025).** [verified: CHANGELOG and Zenodo record] DOI: 10.5281/zenodo.17984267 ; changelog: https://github.com/D-PLACE/dplace-dataset-ea/blob/main/CHANGELOG.md
  - v3.0: "Chekiang" renamed "Kiangsu"; coordinates corrected for Mari (Ch4) and Basseri (Ea6); language (glottocode) matches corrected for Pahari (Ef7) and Ife (Af34); focal year corrected for Gujarati (Ef9).
  - v3.1: an erroneous reference for Ec2 removed.
  - v3.2 and v3.2.1: rebuilt against Glottolog 5.x.
  - v3.3: two marital-residence categories that D-PLACE had added to EA010 and EA012 were removed, the values merged back into Murdock's ten categories, and EA011 recomputed.
  - *Relevance:* the curators correct the EA one case at a time, from issue reports. No changes to substantive codes come from re-reading the sources. We need to pin a version.

### 1.3 Extensions: new societies coded with Murdock's scheme
- **Korotayev, A., A. Kazankov, S. Borinskaya, D. Khaltourina and D. Bondarenko (2004). "Ethnographic Atlas XXX: Peoples of Siberia." *Ethnology* 43(1): 83–92.** [verified via the Lowes (2021) reference list and D-PLACE]
- **Bondarenko, D., A. Kazankov, D. Khaltourina and A. Korotayev (2005). "Ethnographic Atlas XXXI: Peoples of Easternmost Europe." *Ethnology* 44(3): 261–289.** [verified] Codes 17 peoples of the European part of the former Russian Empire and USSR.
  - URL: https://www.lituanistika.lt/content/7186
  - *Relevance:* the only post-Murdock additions made in Murdock's own format and published in *Ethnology*. They are additions, not recodes. These authors (Korotayev's group) also produced the 2002 SCCS corrections.
- **Giuliano, P. and N. Nunn (2018). "Ancestral Characteristics of Modern Populations." *Economic History of Developing Regions* 33(1): 1–17.** [verified] DOI: 10.1080/20780389.2018.1435267
  - Adds the Siberian and East European installments and European groups from Murdock's 1957 *World Ethnographic Sample* to the EA, giving about 1,309 groups. Links them to Ethnologue language maps at the grid-cell level.
  - *Relevance:* the main economics version. Its additions inherit coding from coarser sources (the 1957 WES).
- **Müller, H.-P., C. Kock Marti, E. Seiler Schiedt and B. Arpagaus (1999). *Atlas vorkolonialer Gesellschaften* (Atlas of Pre-Colonial Societies). Berlin: Dietrich Reimer.** [verified]
  - URL: https://www.worlddevelopment.uzh.ch/en/atlas.html
  - Zurich project: about 2,240 to 2,440 cultural units in 95 African, Asian and Melanesian countries, mostly described by colonial-era sources (1890–1950).
  - Its summary says variable definitions are "for the most part … identical with those of the Ethnographic Atlas by G. P. Murdock." Sources were HRAF, the *Atlas Narodov Mira*, area handbooks and, where those were not enough, primary ethnographies.
  - *Relevance:* the largest independent recoding with Murdock's codebook. Its units overlap with many EA societies, so it could provide a second set of codes for agreement checks, though the sources are not independent. We found no published comparison with Murdock's codes.
- **Walter, André (2025). "The Extended Ethnographic Atlas." Working paper.** [partially verified: ResearchGate listing and GitHub repository]
  - URLs: https://www.researchgate.net/publication/392363990_The_Extended_Ethnographic_Atlas ; data at https://github.com/AndreWal/atlas
  - Builds on Müller et al. (1999): 2,105 groups in 2,209 locations, nearly 3,000 group-location observations.
  - *Relevance:* a possible independent comparison for overlapping groups. Whether the paper reports agreement with Murdock's codes is unverified.
- **Kincaide, L.-T., E. F. McGuirk and N. Nunn (2025). "A Comprehensive Concordance between the Ethnographic Atlas and Murdock's Map of Ethnic Groups of the African Continent." Working paper, 24 Jan 2025.** [verified]
  - URL: https://nathannunn.sites.olt.ubc.ca/files/2025/02/Murdock_matching_Jan24_2025.pdf
  - Uses Murdock's 1967 cluster and representative-society structure to match all but 35 of the mapped groups. Michalopoulos and Papaioannou (2013, 2014) had matched only 534 of 826.
  - *Relevance:* linkage error is a separate, documented source of measurement error in the persistence literature.

---

## 2. Reliability and validity of EA and SCCS coding

- **Naroll, R. (1962). *Data Quality Control: A New Research Technique*. New York: Free Press.** [verified]
  - Introduced "data quality control": coding features of the source (length of fieldwork, whether the ethnographer spoke the native language, and so on) and testing whether they predict the substantive codes. Applied to 37 societies.
  - *Relevance:* the direct ancestor of an "ethnographer effects" analysis (Phase 4 of PLAN.md).
- **Rohner, R. P., B. R. DeWalt and R. C. Ness (1973). "Ethnographer Bias in Cross-Cultural Research: An Empirical Study." *Behavior Science Notes* 8(4): 275–308 (page range per Sciencegate; some listings differ).** [verified] DOI: 10.1177/106939717300800401
  - Multivariate tests of systematic ethnographer error in the cross-cultural survey of Rohner's acceptance-rejection project.
  - Finds a "bias of romanticism," but concludes that the substantive correlations are not explained by ethnographer bias.
- **Rohner, R. P. and E. C. Rohner (1981/1982); Whyte, M. K. (1978). "Cross-Cultural Codes Dealing with the Relative Status of Women." *Ethnology* 17(2): 211–237.** [as cited in White 1990]
  - Rohner and Rohner report intercoder reliability of r = 0.70 for 38 societies.
  - White (1990) shows that Whyte's coders projected expectations about the father's role onto ambiguous cases (see below).
- **White, D. R. (1988). "Rethinking Polygyny: Co-Wives, Codes, and Cultural Systems." *Current Anthropology* 29(4): 529–572.** [verified] DOI: 10.1086/203674
  - Introduces new polygyny codes and argues that Murdock's three-way polygyny classification hides major regional differences in marriage systems.
  - *Relevance:* a conceptual critique of an EA variable used in the kinship-intensity indices (Schulz et al.; Enke).
- **White, D. R. and L. A. Brudner-White (1988). "The Murdock Legacy: The Ethnographic Atlas and the Search for a Method." *Behavior Science Research* 22(1–4): 59–81.** [verified; scanned PDF read]
  - URL: https://escholarship.org/content/qt3s5707zc/qt3s5707zc.pdf
  - Asserts that "a number of studies (e.g., White 1988) show that Murdock's codes have amazingly high reliability." Notes that Murdock coded the EA himself with no assistants, and relied on students' codes only when they had done the primary ethnography.
  - *Relevance:* the main source for the claim that the EA is reliable. It is an assertion with a citation, not a new reliability study. With a single coder, intercoder reliability of the EA itself has never been estimated.
- **White, D. R. (1990). "Reliability in Comparative and Ethnographic Observations: The Example of High Inference Father-Child Interaction Measures." *Journal of Quantitative Anthropology* 2: 109–150.** [verified; full text read]
  - Compares four independent SCCS codings of father-child closeness (Paxson, Josephson, Rohner, Whyte). Their composite reliability is only 0.59, rising to about 0.71 to 0.79 after dropping biased items.
  - Missing data run high: 64% for Rohner, 32% for Whyte.
  - Whyte's codes correlate with Rohner's at r = 0.03 on "no-inference" cases, evidence of coder projection on high-inference items.
  - *Relevance:* the best existing quantitative evidence that independent coders reading the same ethnographies diverge on high-inference variables. It is also a template for measurement models that combine several codings.
- **Bradley, C. (1989). "Reliability and Inference in the Cross-Cultural Coding Process." *Journal of Quantitative Anthropology* 1: 353–371.** [as cited in White 1990; reference entry confirmed]
  - Shows that coder agreement falls as the inference required rises. Uses the sexual division of labor in agriculture, a variable built from EA-type codes.
  - Bradley's earlier SCCS work on the division of labor recoded tasks from the sources, for example "The sexual division of labor and the value of children," *Behavior Science Research* 19 (1984–85): 159–185 [partially verified].
  - *Relevance:* directly relevant to the female-participation-in-agriculture variable behind the plough literature.
- **Ember, C. R., M. H. Ross, M. Burton and C. Bradley (1991). "Problems of Measurement in Cross-Cultural Research Using Secondary Data." *Behavior Science Research / Cross-Cultural Research* 25(1–4): 187–216.** [partially verified: HRAF course reference; page numbers from secondary citation]
  - Review of measurement error, data quality controls, high- versus low-inference coding, and missing data in secondary cross-cultural data.
- **Ember, C. R. and M. Ember (2009). *Cross-Cultural Research Methods*, 2nd ed. AltaMira; and the HRAF "Cross-Cultural Comparison" course, ch. 5.** [verified for the HRAF course]
  - URL: https://hraf.yale.edu/wp-content/uploads/2016/06/hraf-ccc-ch5.pdf
  - The standard protocol: two independent coders, data-quality controls, "no information" codes. *Relevance:* our human audit should follow it.
- **EA versus SCCS dates of observation (UCI World Cultures page).** [verified page]
  - URL: http://eclectic.ss.uci.edu/~drwhite/worldcul/Sccs34.htm
  - Compares EA and SCCS focal dates for the same societies. Several differ; for the Mapuche the SCCS date is about 70 years later than the EA's.
  - *Relevance:* a direct EA-versus-SCCS comparison exists only for dates. We found no published society-by-society kappa between overlapping EA and SCCS codes.

---

## 3. Critiques of using the EA (anthropology, history, economics) and validation responses

### 3.1 Anthropological and historical critiques
- **Leach, E. (1964)**, calling the EA "tabulated nonsense" and "grossly misleading." [as cited in Bahrami-Rad et al. 2021; the primary text was not seen]
- **Reviews of Murdock (1959), *Africa: Its Peoples and Their Culture History*, the source of the Murdock map** [as cited in Keulen 2026 and Cogneau & Dupraz 2015]:
  - Gulliver, P. H. (1960), *American Anthropologist* 62: 900–903. Murdock merged minority groups into larger ones and united culturally different neighbors who share a language family. "Useful as long as no one relies on it."
  - Gleason, H. A. (1960), *Language* 36: 470–475. Murdock's linguistic classification is unreliable.
  - Alexandre, P. (1961), *L'Homme* 1(1). Factual errors: major populations omitted, groups wrongly merged or split, and the Peul "mixed race" claim built on a false etymology of "Toucouleur."
  - Lorimer, F. (1960), *Milbank Memorial Fund Quarterly* 38(1): 102–107.
  - *Relevance:* the earliest case-level criticism, mostly aimed at the map and the classification of groups rather than the EA codes.
- **Goody, J. (1973, 1976); Goody–Murdock disagreements of the late 1960s.** [partially verified: Cogneau & Dupraz report a public clash in 1967, and a later paper reports that Goody modified Murdock's codes and got substantially different analyses]
  - Goody's *Production and Reproduction* (1976) re-analyzed EA codes on inheritance, dowry and plough agriculture in Africa versus Eurasia.
  - *Relevance:* Goody is the intellectual ancestor of the plough and gender hypothesis, and he edited the EA codes himself.
- **Jerven, M. (2011). "A Clash of Disciplines? Economists and Historians Approaching the African Past." *Economic History of Developing Regions* 26(2): 111–124.** [verified]
  - Argues that econometric robustness alone cannot validate historical claims. Cited by Bahrami-Rad et al. as a critic of the EA's historical validity.
- **Cogneau, D. and Y. Dupraz (2015). "Institutions historiques et développement économique en Afrique : une revue sélective et critique de travaux récents." *Histoire & Mesure* 30(1): 103–134.** [verified]
  - URL: https://journals.openedition.org/histoiremesure/5189
  - The most detailed critique of how economists use Murdock's data for Africa:
  - Observations span 1830–1960.
  - The Murdock map is neither linguistic nor political; for example, none of Côte d'Ivoire's precolonial kingdoms (Kong, Bouna, Gyaman, Sefwi, Indenie, Kenedougou) appear on it.
  - Questions whether "random measurement error only attenuates" can be assumed without case-by-case justification.
  - Shows that the jurisdictional-hierarchy (centralization) and night-lights results of Michalopoulos and Papaioannou largely reflect population density.
  - *Relevance:* names the non-classical measurement-error problem our project would quantify.
- **Kerby, E., A. Moradi and H. Odendaal (2025). "African Time Travellers: What Can We Learn from 500 Years of Written Accounts?" *Economic History Review* 78(1): 295–332.** [verified] DOI: 10.1111/ehr.13344
  - Only 7.5% of Murdock's African observations date from before 1900. Builds a database of 2,464 travel documents (855 pass quality filters) as an alternative, earlier source base for precolonial Africa.
  - *Relevance:* a focal-date critique, and a corpus of non-Murdock sources.
- **Keulen, S. (2026). "Rethinking Borders in Pre-colonial Africa: A Critical Evaluation of the Murdock Ethnographic Atlas." MSc thesis, Wageningen University (supervisors J. Koch, M. de Haas).** [verified]
  - URL: https://edepot.wur.nl/714210
  - A systematic literature review of how the Murdock map is used and criticized, plus GIS evidence that its borders follow rivers and terrain in non-random ways.
  - Collects the critique literature: Vansina 1989; Müller-Crepon 2025; Paine, Qiu & Ricart-Huguet 2024 (*APSR*); Müller-Crepon, Pengl & Bormann 2022 (LEDA, *Journal of Peace Research*).
- **LSE workshop "Uses and Abuses of the Murdock Ethnographic Atlas" (London, April 2026; organizers L. Gardner, M. de Haas, T. Westland).** [verified via a workshop blog post]
  - Blog post: L. Coetzee, "Beyond Murdock: Moving Fast Enough to Matter, Carefully Enough to Count," D4H blog, 4 June 2026. https://d4h.uni.lu/2026/06/04/beyond-murdock-moving-fast-enough-to-matter-carefully-enough-to-count/
  - Flagged coverage gaps (more than a third of Uganda's recognized ethnic groups are missing), binary coding, and persistence assumptions.
  - The closing panel (Austin, Bolt, Müller-Crepon, de Haas) discussed options ranging from incremental fixes to abandoning the unit of analysis.
  - *Relevance:* the closest active community. They are likely reviewers and possible collaborators.

### 3.2 Economics-side reviews, validations and robustness
- **Lowes, S. (2021). "Ethnographic and Field Data in Historical Economics." In A. Bisin and G. Federico (eds.), *The Handbook of Historical Economics*, Academic Press, ch. 6, pp. 147–177. NBER WP 27918 (2020).** [verified; text read] DOI: 10.1016/B978-0-12-815874-6.00013-7
  - Lists the EA's shortcomings: observations span a millennium; the historical depth of traits is unknown; coverage is non-random; coding loses "subtle distinctions"; Europe is under-represented; the map's boundaries are "noisy and over-simplified."
  - Name-matching Afrobarometer to the Murdock map gives a 42% exact match rate, 54% with Murdock's index.
  - Proposes no recoding.
- **Bahrami-Rad, D., A. Becker and J. Henrich (2021). "Tabulated Nonsense? Testing the Validity of the Ethnographic Atlas." *Economics Letters* 204: 109880.** [verified] (Earlier: "… and the Persistence of Culture," Harvard WP, 2018.)
  - URLs: https://ideas.repec.org/a/eee/ecolet/v204y2021ics0165176521001579.html ; PDF: https://henrich.fas.harvard.edu/publications/tabulated-nonsense-testing-validity-ethnographic-atlas
  - Matches EA (and SCCS) variables to DHS data on about 790,000 individuals from about 300 ethnic groups in 43 countries. Variables include patrilocality, polygyny, reliance on animal husbandry and agriculture, postpartum abstinence, and son preference. Finds positive, significant associations.
  - *Relevance:* the main "the EA is valid" result. It is indirect: it tests whether a code predicts descendants' behavior, which mixes persistence with measurement accuracy, and it cannot separate EA error from cultural change. Our recode gives a direct test.
- **Rijpma, A. and S. G. Carmichael (2016). "Testing Todd and Matching Murdock: Global Data on Historical Family Characteristics." *Economic History of Developing Regions* 31(1): 10–46.** [verified] DOI: 10.1080/20780389.2015.1114415
  - Compares EA family-structure codes with Todd's (1985) country-level family types. Finds general agreement at a coarse level.
- **Fenske, J. (2015). "African Polygamy: Past and Present." *Journal of Development Economics* 117: 58–73.** [verified via reference lists] Relates EA polygyny to modern DHS polygyny.
- **Henderson, M. and W. Whatley (2014). "Pacification and Gender in Colonial Africa: Evidence from the Ethnographic Atlas." MPRA Paper 61203.** [verified]
  - Uses the variation in EA observation dates relative to colonization: longer colonial rule before observation goes with more male-biased lineage and inheritance codes.
  - *Relevance:* direct evidence that EA codes partly record colonial-era change rather than "precolonial" culture. This is a focal-date contamination problem.
- **Moscona, J., N. Nunn and J. A. Robinson (2020). "Segmentary Lineage Organization and Conflict in Sub-Saharan Africa." *Econometrica* 88(5): 1999–2036.** [verified] DOI: 10.3982/ECTA16327
  - Because neither the EA nor the SCCS records segmentary lineage, the authors coded it themselves from ethnographic sources (documented in an online appendix).
  - *Relevance:* a precedent in economics for coding a new variable straight from the sources, though not for recoding existing EA variables.
- **Michalopoulos, S. (2025). "Ethnographic Records, Folklore, and AI." NBER WP 33700 / CEPR DP 20137.** [verified] DOI: 10.3386/w33700
  - Handbook chapter reviewing economists' use of Murdock's data and Berezkin's folklore index. Its final section proposes using LLMs to extract cultural traits from folklore motifs, not to recode the EA.
- **Kinship-intensity papers: Enke, B. (2019), *QJE* 134(2); Schulz, J. F., D. Bahrami-Rad, J. P. Beauchamp and J. Henrich (2019), "The Church, Intensive Kinship, and Global Psychological Variation," *Science* 366: eaau5141; Bahrami-Rad, Beauchamp and Henrich, "Kin-based institutions and economic development" (WP).** [verified as existing]
  - Enke reports that an EA "data quality" proxy predicts his outcomes only weakly.
  - We found no published recode-based critique of the kinship-intensity indices.
- **Plough: Alesina, A., P. Giuliano and N. Nunn (2013), *QJE* 128(2): 469–530.** [verified]
  - The literature contains identification critiques (for example, reverse causality: societies with unequal gender norms adopted the plough). We found **no published paper disputing individual EA plough codes (v39) or female-agriculture codes (v54)** on source grounds.
- **DeMeo, J. "Maps from the Ethnographic Atlas Data: A Defense of the Cross-Cultural Codes and Data Base of G. P. Murdock …" (self-published, Academia.edu).** [verified as existing; low scholarly weight] An advocacy defense. Mention only for completeness.

### 3.3 Galton's problem and sampling (methodological background)
- Naroll, R. (1965), "Galton's Problem: The Logic of Cross-Cultural Analysis," *Social Research* 32. [as widely cited]
- Dow, M., M. Burton, D. White and K. Reitz (1984), "Galton's Problem as Network Autocorrelation," *American Ethnologist* 11: 754–770. [as cited in White & Brudner-White 1988]
- Mace, R. and M. Pagel (1994), "The Comparative Method in Anthropology," *Current Anthropology* 35(5): 549–564. [as cited in Lowes 2021]
- Murdock, G. P. and D. R. White (1969), "Standard Cross-Cultural Sample," *Ethnology* 8(4): 329–369. [standard reference] The SCCS was designed to reduce Galton's problem by picking one society per cultural province with specified focal dates.

---

## 4. Case-level criticism of specific codes or entries

Systematic case-by-case disputes of EA codes are rare in print. What exists:

| Case | Issue | Source |
|---|---|---|
| Pumé (Venezuela) | EA and Binford subsistence codes diverge because they rest on different fieldwork and subgroups (Leeds vs. Savanna Pumé) | Kirby et al. 2016 [verified] |
| Mari (Ch4), Basseri (Ea6) | Coordinates corrected | D-PLACE v3.0 changelog [verified] |
| Pahari (Ef7), Ife (Af34) | Language (glottocode) match corrected | D-PLACE v3.0 [verified] |
| Gujarati (Ef9) | Focal year corrected | D-PLACE v3.0 [verified] |
| Ec2 | Erroneous source reference removed | D-PLACE v3.1 [verified] |
| Marital residence EA010/EA012 (all societies) | Categories added by D-PLACE removed and recoded back to Murdock's 10 | D-PLACE v3.3 [verified] |
| Chilcotin, Tokelau | Duplicated rows in Gray's 1999 file | devecondata blog 2007 [verified page] |
| Basques, Khmer (SCCS) | Subsistence shares summed to 110%; corrected 2009 | UCI SCCS codebook [verified page] |
| Mapuche | SCCS and EA focal dates about 70 years apart | UCI Sccs34 page [verified page] |
| Peul/Fulani, many West African groups | Murdock's classification and race claims disputed; groups wrongly merged or split | Alexandre 1961 [as cited] |
| Côte d'Ivoire kingdoms (Kong, Gyaman, etc.) | Missing from the Murdock map; centralization unit mismatch | Cogneau & Dupraz 2015 [verified] |
| East African minorities | Merged into larger groups | Gulliver 1960 [as cited] |
| Polygyny (all societies) | Three-way code obscures regional systems | White 1988 [verified] |
| Father–child proximity (SCCS) | Coder projection on ambiguous cases | White 1990 [verified] |
| Uganda | More than a third of recognized groups absent | LSE workshop 2026 (blog) [verified blog] |

**Main point:** no one has published a society-by-society audit of substantive EA codes (plough, jurisdictional hierarchy, descent, residence, cousin marriage, female agricultural participation) against the cited sources.

---

## 5. LLM, NLP and ML coding of ethnographic and historical text

- **Syme, K. L., N. Motos and C. D. Placek (2026). "Generating units of cultural analysis with large language models: methods and validation for scalable cross-cultural research." *Royal Society Open Science*.** [partially verified: ResearchGate and SSRC MediaWell listings; the journal page was not seen]
  - URL: https://www.researchgate.net/publication/400674719
  - A human-in-the-loop framework that turns HRAF ethnographic excerpts into binary codes, tested on ritual fasting across 56 HRAF societies with GPT-4.
  - Reports that GPT-4 matched or exceeded human coders on well-defined variables and exposed systematic omissions in the human codes. The agreement statistics were not seen.
  - *Relevance:* the closest positive precedent, though at small scale and on HRAF excerpts rather than full monographs.
- **Goodall, L. S., D. Shilton, D. A. Mullins and H. Whitehouse (2026). "Large language models struggle with ethnographic text annotation." arXiv:2601.12099.** [verified] https://arxiv.org/abs/2601.12099
  - Seven LLMs (Qwen3-4B, Llama-3.2-3B, GPT-OSS-120B, DeepSeek V3.1, GPT-5 Nano, Claude Sonnet 4.5, Perplexity Sonar) annotated 121 ritual features in 567 eHRAF excerpts from 73 cultures.
  - Best F1 was about 0.41 on the 115-feature "morphospace" set and about 0.54 on the 6-feature synchrony set.
  - Human κ = 0.57 (89% raw agreement); LLM-to-LLM κ = 0.23. Human κ predicts LLM F1 across features (r = 0.61).
  - Ordinal, ambiguous and long-text features were hardest.
  - *Relevance:* the strongest negative precedent. Ritual features are vaguer than most EA variables, but the paper warns that ordinal codes such as jurisdictional hierarchy and subsistence percentages will be hard. Human agreement acts as a ceiling, so we need a human baseline.
- **Hauser, J., D. Kondor, J. Reddish, M. Benam, E. Cioni, F. Villa, J. S. Bennett, D. Hoyer, P. François, P. Turchin and R. M. del Rio-Chanona (2024). "Large Language Models' Expert-level Global History Knowledge Benchmark (HiST-LLM)." NeurIPS 2024 Datasets & Benchmarks, *Advances in NeurIPS* 37: 32336–32369.** [verified; author list partially verified]
  - URL: https://proceedings.neurips.cc/paper_files/paper/2024/file/38cc5cba8e513547b96bc326e25610dc-Paper-Datasets_and_Benchmarks_Track.pdf
  - 36,577 Seshat facts posed to LLMs from memory, without source text. Balanced accuracy ran from 33.6% (Llama-3.1-8B) to 46% (GPT-4-Turbo) against a 25% chance baseline, worst for Sub-Saharan Africa and Oceania.
  - *Relevance:* a ready-made "memory-only" contamination and prior baseline, like our planned no-source run. Models know some of this, imperfectly and with regional bias.
- **Dubourg, E., V. Thouzeau and N. Baumard (2024). "A Step-by-Step Method for Cultural Annotation by LLMs." *Frontiers in Artificial Intelligence* 7: 1365508.** [verified] DOI: 10.3389/frai.2024.1365508
  - A methods guide proposing GPT annotation of cultural data, including HRAF. It reports no ethnographic validation of its own.
- **Dunivin, Z. O. (2024). "Scalable Qualitative Coding with LLMs: Chain-of-Thought Reasoning Matches Human Performance in Some Hermeneutic Tasks." arXiv:2401.15170** (expanded as "Scaling hermeneutics," *EPJ Data Science* 14: 28, 2025). [verified]
  - On socio-historical codes, GPT-4 reached κ ≥ 0.6 on 8 of 9 codes; GPT-3.5 had mean κ = 0.34. Asking the model to give its reasoning before coding helped.
  - *Relevance:* evidence that codebooks need adapting for LLMs, and that requiring rationales (our quotes) improves fidelity.
- **Bamman, D., K. K. Chang, L. Lucy and N. Zhou (2024). "On Classification with Large Language Models in Cultural Analytics." CHR 2024, arXiv:2410.12029.** [verified] LLMs are competitive with supervised models on established tasks and weaker on new ones.
- **Coetzee, L., P. Querci, et al. (2026). "Beyond Murdock: Polygyny Across Time." Presentation, LSE workshop, April 2026.** [verified only via the blog post above]
  - Structured LLM annotation of the Time Traveller corpus (more than 700,000 pages of European travel accounts) to trace African marriage structures from 1600 to 1900. Related: Coetzee's LLM extraction of precolonial bead-trade evidence (STIAS DH-AI workshop 2026).
  - *Relevance:* the closest economic-history LLM project, but it builds an alternative to the EA from travel accounts rather than recoding the EA's own sources.
- **Ludwig, J., S. Mullainathan and A. Rambachan (2024/2025). "Large Language Models: An Applied Econometric Framework." NBER WP 33344; arXiv:2412.07031.** [verified]
  - When LLM outputs serve as measurements in downstream regressions, a validation sample and a model of the error structure are needed. Otherwise model and prompt choices can swing the estimates.
  - *Relevance:* the econometric framework for our Phase 3 and 4. It applies in both directions: to LLM codes, and to the EA viewed as one noisy coder.
- **Egami, N., M. Hinck, B. Stewart and H. Wei (2023). "Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning for Social Science Applications of LLMs." NeurIPS 2023.** [unverified details; widely cited] A method for valid inference from LLM labels plus a gold-standard subsample.
- **General LLM-annotation benchmarks:** Gilardi, Alizadeh and Kubli (2023), "ChatGPT outperforms crowd workers for text-annotation tasks," *PNAS* 120(30); Törnberg (2023), arXiv:2304.06588; Ziems et al. (2024), "Can Large Language Models Transform Computational Social Science?" *Computational Linguistics* 50(1). [verified via the Goodall et al. reference list]
- **HRAF machine-learning work.** HRAF's iKLEWS infrastructure project (NSF) and student theses apply ML to OCM-coded eHRAF paragraphs (for example, the VU Amsterdam thesis by H. Shahoud, 2023; HRAF Academic Quarterly 2024-02). [partially verified]
  - Every eHRAF paragraph is hand-indexed with OCM codes. We found **no published automated OCM classifier used in production, and no LLM recoding of EA or SCCS variables from eHRAF.**
  - HRAF publishes an **EA-to-eHRAF concordance** that flags the documents matching each EA society's time and place focus. About 200 or more EA societies are in eHRAF. https://hraf.yale.edu/resources/reference/ea-cases-in-ehraf/ [verified]
  - *Relevance:* a ready-made source list for Phase 4.
- **Seshat, DRH, Pulotu.** All three are human expert-coded. Seshat has described "machine-assisted" workflows, but we found no published LLM coding pipeline for any of them. The HiST-LLM benchmark (above) is the Seshat team's LLM evaluation.

---

## 6. Analogous large cross-cultural coding projects

- **Standard Cross-Cultural Sample** (Murdock & White 1969, *Ethnology* 8: 329–369) and its roughly 2,000 coded variables, many re-coded by different teams (Barry, Whyte, Tuden & Marshall 1972 for political organization, Divale 2004 codebook).
  - Multiple teams coded overlapping concepts on the same 186 societies, which allows the multi-coder reliability analyses in White (1990).
  - *Relevance:* the obvious pilot sample (PLAN.md Phase 1). EA and SCCS codes for the same society were made at different times by different coders.
- **Binford, L. R. (2001). *Constructing Frames of Reference*. University of California Press.** About 339 hunter-gatherer groups, in D-PLACE. Overlaps with the EA and disagrees with it (Pumé example, Kirby et al. 2016).
- **HRAF *Explaining Human Culture*** (https://hraf.yale.edu/ehc/about) [verified]: a curated database of cross-cultural hypothesis tests and their variables. Useful for listing the hypotheses that depend on EA codes.
- **Seshat: Global History Databank** (Turchin, P. et al. 2015, *Cliodynamics* 6(1)) [standard reference].
  - Shows how much coding choices matter: **Beheim, B. et al. (2021). "Treatment of missing data determined conclusions regarding moralizing gods." *Nature* 595: E29–E34**, DOI 10.1038/s41586-021-03655-4 [verified]. Recoding the roughly 61% of missing values that had been treated as "absent" reversed the main result of Whitehouse et al. (2019), and the original paper was retracted.
  - *Relevance:* a vivid precedent for "how a coding convention changes headline conclusions." Directly analogous to how EA "no information" and missing cells are handled in persistence regressions.
- **Database of Religious History** (Slingerland, E. and B. Sullivan 2017, "Durkheim with Data," *Journal of the American Academy of Religion* 85(2)) [standard reference]. Expert-poll coding with per-entry source attribution: a model for source-grounded provenance.
- **Pulotu** (Watts, J. et al. 2015, *PLOS ONE* 10(9): e0136783) [verified via the Lowes reference list]. Austronesian religion database coded from sources with page-level citations, which is close to our quote-and-page design.
- **Global Jukebox / Cantometrics and "Social Factors"** (Wood, A. L. C., K. R. Kirby, C. R. Ember, et al. 2022, *PLOS ONE* 17: e0275469) [verified]. Societies matched to EA, SCCS and Binford, with new social-factor codes and a reported reliability test on a random sample (S1.7).
- **Slingerland, E., Q. D. Atkinson, C. R. Ember, O. Sheehan, M. Muthukrishna, J. Bulbulia and R. D. Gray (2020). "Coding Culture: Challenges and Recommendations for Comparative Cultural Databases." *Evolutionary Human Sciences* 2: e29.** [verified] DOI: 10.1017/ehs.2020.30
  - Covers reliability, reproducibility, unit of analysis, and expert buy-in across eHRAF, DRH, Seshat and D-PLACE.
- **Watts, J., J. C. Jackson and C. Arnison (2022). "Building Quantitative Cross-Cultural Databases from Ethnographic Records: Promise, Problems and Principles." *Cross-Cultural Research*.** [partially verified; volume and issue unconfirmed]
  - Recommends recording source metadata (ethnographer, date, place) and using it to detect and adjust for source bias. Close to our per-code provenance design.
- **Atlas vorkolonialer Gesellschaften** (Müller et al. 1999) and **Walter (2025)**: see §1.3.

---

## Gaps: what has NOT been done

1. **No full source-grounded recode of the EA exists.** Every later version (Goody 1974, Gray 1999, D-PLACE 2016–2025, Giuliano & Nunn 2018) inherits Murdock's substantive codes and corrects only transcription, coordinates, names, language links and focal years. The extensions (Korotayev et al. 2004, Bondarenko et al. 2005, Müller et al. 1999, Walter 2025) add societies; they do not re-read Murdock's sources for his societies.
2. **The EA's intercoder reliability has never been measured.** Murdock was the only coder. The "amazingly high reliability" claim (White & Brudner-White 1988) is asserted, not estimated. Multi-coder reliability evidence exists only for some SCCS variables (White 1990: composite reliability as low as 0.59 on a high-inference construct).
3. **No published variable-by-variable comparison of EA and SCCS codes** for the roughly 186 overlapping societies, beyond focal dates. This is cheap and should be our first table.
4. **No one has propagated documented EA measurement error into the economics persistence estimates** (plough, kinship intensity, jurisdictional hierarchy). Validation papers (Bahrami-Rad et al. 2021; Rijpma & Carmichael 2016) test predictive validity against modern data. Critics (Cogneau & Dupraz 2015; Jerven 2011) argue that the errors may be non-classical but do not measure them. Ludwig, Mullainathan and Rambachan (2025) give the econometric framework, but no one has applied it to the EA.
5. **No source-provenance layer.** Neither the EA nor D-PLACE links individual codes to page-level evidence. Pulotu and the DRH are the only comparative databases with fine-grained source attribution, and they are not the EA.
6. **LLM precedents are small and mixed.** The closest are:
   - Syme et al. (2026): GPT-4 on 56 HRAF societies for one construct, positive.
   - Goodall et al. (2026): 7 LLMs on 121 ritual features, negative (best F1 about 0.4 to 0.54).
   - HiST-LLM (2024): memory-only Seshat knowledge, 46% balanced accuracy at best.
   - Coetzee, Querci et al. (2026): LLM coding of travel accounts as an alternative to the EA.

   None codes Murdock's variables from Murdock's sources, none requires a verbatim quote and page for each code, and none compares against the EA.

**Closest precedents, in order:**
1. D-PLACE's explicit recommendation (Kirby et al. 2016) to recode a random sample from the original sources.
2. The multi-coder reliability analyses of White (1990) and Bradley (1989).
3. Independent codings with Murdock's codebook from overlapping sources (Müller et al. 1999; Walter 2025).
4. Indirect validation (Bahrami-Rad, Becker & Henrich 2021).
5. Small LLM-on-HRAF studies (Syme et al. 2026; Goodall et al. 2026).
6. The 2026 LSE "Uses and Abuses of the Murdock Ethnographic Atlas" community, which is moving toward AI-assisted alternatives but, as far as we can find, has not recoded the EA itself.

### Items to chase (could not fully verify)
- The full text of Gray (1999) "A Corrected Ethnographic Atlas": number and type of corrections.
- Bahrami-Rad et al. (2021): variable-level correlations, and which matched variables performed poorly.
- Syme, Motos & Placek (2026): journal page and agreement statistics.
- Walter (2025): whether the paper reports agreement with Murdock's codes for overlapping groups.
- Leach (1964) primary text; Goody–Murdock exchange (1967); Alexandre (1961) review in *L'Homme*.
- Whether any 1967-versus-1981 (*Atlas of World Cultures*) code changes have been tabulated.
