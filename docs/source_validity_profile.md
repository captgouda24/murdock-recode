# What the Ethnographic Atlas rests on: a first look from the bibliography

A metadata-only first pass at the validity question: who wrote Murdock's sources, when, about when, and how
much of the Atlas rests on single authors or disputed works. No source text was read. Script:
`scripts/profile_sources.py`. Outputs in `data/processed/`: `society_source_profile.csv` (one row per society),
`source_types.csv` (one row per reference, with the guessed author type and the cue), `author_concentration.csv`,
`contested_works.csv`.

## Headline findings

1. **Sources are attached to societies, not to codes.** In D-PLACE's EA, every data point of a society cites
   the same list of references (true for all 1,291 societies). So the bibliography tells us which works a
   society's codes came from, never which work a given code came from. Tying a code to a passage has to be
   reconstructed from the texts: that is the core of the coding pass, not a by-product.
2. **A quarter of the Atlas rests on one author.** 404 societies (31%) cite only one author, carrying 37,976
   data points (31%); 306 societies cite a single work (28,764 data points). The median society has 2
   sources. One-author societies are most common in Oceania and insular Southeast Asia (56% of societies)
   and least common in Africa (25%).
3. **Much of North America is reconstruction.** For the median society the sources were published 16 years
   after the Atlas's focal year, but in North and Central America the median gap is 70 years and 81% of
   societies have a gap of 30 years or more: Murdock coded a pre-reservation "ethnographic present" (focal
   years around 1850–1880) from salvage ethnography of the 1910s–1930s, largely elderly informants'
   memories. Elsewhere 18–31% of societies have gaps of 30+ years. This is the clearest systematic validity
   risk in the metadata: codes describe remembered or reconstructed institutions, not observed ones.
4. **The bibliography includes works Murdock could not have used.** 60 societies cite at least one work
   published after the instalment in which their codes appeared (4,423 data points); e.g. the !Kung codes,
   published 1967, cite Lee, Shostak and Howell from 1972–1981. D-PLACE appears to have merged later bibliographies
   (probably from Gray's 1999 corrections and later additions). For the "which source did Murdock use" question, restrict to works
   published before the coding date.
5. **Concentration in a few prolific authors is modest overall but strong locally.** The 20 authors who are a
   society's sole source cover 94 societies and 6,429 data points (5.3% of the Atlas). The largest: Julian
   Steward (12 Great Basin Shoshoni bands), C. K. Meek (14 Nigerian societies, Jukun to Ngizim; a colonial
   government anthropologist), Johannes Wilbert (7 Venezuelan societies), Omer Stewart (6 Ute/Paiute bands),
   S. F. Nadel (6 Nuba groups), Louis Tauxier (6 West African; a French colonial administrator). A single
   author's errors or framing propagate across whole regional clusters, and those clusters are not
   independent observations.
6. **Contested ethnographies: present, but mostly diluted.** Chagnon is the sole source for the Yanomami
   (80 data points) and Fortune's *Sorcerers of Dobu* the sole source for the Dobuans (72). Mead's Samoa and
   Arapesh books, Turnbull on the Mbuti, Malinowski on the Trobriands and E. M. Thomas on the !Kung are each
   one of several sources (Samoa 80 data points; Arapesh 75; Mbuti 83; Trobriands 84; !Kung 89). Turnbull's
   *The Mountain People* (the Ik), Castaneda and the Tasaday are not in the Atlas.
7. **Who wrote the sources (rough guess, 51% of references classified).** Of the 1,699 references with a cue:
   1,383 professional venues (81%), 160 colonial-government venues (9%), 75 missionary (4%), 47 travel
   accounts (3%), 34 handbooks/surveys (2%); 1,778 references have no usable cue (mostly books with no
   publisher in the bibliography). Colonial venues are concentrated in Africa (24% of typed African
   references vs ~1% elsewhere: AOF bulletins, Sudan Notes and Records, Belgian colonial institute memoirs,
   Native Administration reports). "Professional" here means the venue, not the author: missionaries and
   officers published in *Africa*, *Man* and *JRAI* too (e.g. Archdeacon Owen on the Luo).

## Data points with no source at all

33,035 data points (27%) cite nothing. Most are the five administrative or derived variables present for every
society (EA090, EA094, EA112, EA113, EA202) and later additions coded from secondary compilations (Gray 1999
with Bourguignon 1973 or Murdock 1957; Carol Ember's concordance). They are not part of the source-grounding
exercise.

## Region by region

| Region | Societies | One author | Typed refs: colonial / missionary / traveller | Median gap, sources minus focal year | Gap ≥ 30 years |
|---|---|---|---|---|---|
| Africa | 527 | 25% | 24% / 7% / 2% | 12 | 18% |
| North & Central America | 303 | 27% | 1% / 1% / 2% | 70 | 81% |
| South America | 93 | 32% | 1% / 7% / 6% | 12 | 24% |
| Eurasia | 203 | 33% | 1% / 2% / 3% | 14 | 31% |
| Oceania & insular SE Asia | 165 | 56% | 1% / 1% / 3% | 12 | 24% |

Africa's risks are colonial framing (officers writing for administration: chieftaincy, "customary law",
land tenure seen through indirect rule). North America's are temporal: reconstruction decades after the
focal date, and heavy reliance on the Bureau of American Ethnology and University of California series
(professional, but salvage work with few informants). Oceania's is thinness: many societies rest on one
fieldworker.

## How the author types were guessed, and how good the guess is

Regular expressions on author, title, journal (expanded with `data/sources/journal_abbrev.csv`), book title,
publisher and place: e.g. "Rev.", "Mission", *Anthropos* (missionary); "District Commissioner", "Native
Administration", Schutzgebiet, colonial bulletins (colonial); "Travels", "Reise", "Voyage", "Expedition"
(traveller); BAE, Smithsonian, university series, anthropology journals, theses (professional). Professional
venues before 1890 are marked low confidence. US Government Printing Office imprints (Smithsonian/BAE) count
as professional, not colonial.

Hand checks of three random samples of 30 classified references found 3–5 wrong labels per sample, which led
to fixes (the Bishop Museum was being read as a bishop; "Among the" in titles flagged professional work as
travel writing; a journal called *Educational Administration* was read as colonial). The remaining known
weakness is that the venue stands in for the author: missionaries and officers who published in academic
journals are labelled professional, and authors whose books lack publisher details are unknown (Junod, a Swiss
missionary, and Grigson, an Indian Civil Service officer, both come out unknown). Treat the type shares as
lower bounds for missionary and colonial authorship. A better pass would classify authors, not works, using
biographical knowledge (an LLM pass over the ~2,000 distinct authors would be cheap) and check a sample.

## What this implies for the validity reassessment

- **Time is the first-order issue for North America.** For each code, the coding pass should record whether
  the passage describes the author's own observation or an informant's account of the past, and how far in
  the past (the evidential tags in `docs/PLAN.md` cover this). Expect more reconstruction, and more
  idealised "norm" statements, than elsewhere.
- **Sole-author societies are where a source-quality judgement changes codes most**, because there is no
  second account to cross-check. These are the highest-value societies for finding a later or independent
  ethnography (restudies) to compare against.
- **Regional clusters coded from one author** (Steward's Shoshoni, Meek's Nigerian plateau, Nadel's Nuba)
  should be treated as one observation for some purposes, and their codes checked against each other: an
  author's template can make neighbouring societies look more alike than they were.
- **Post-coding works in the bibliography** must be excluded when asking "did Murdock's source say this", but
  are useful as later evidence when asking "was the code right".
- **Colonial authorship in Africa** suggests a targeted check of political and legal variables (jurisdictional
  hierarchy, succession, land tenure, slavery) where administrators had their own reasons to see order,
  chiefs and "tribes".

## Societies to examine first

Standard Cross-Cultural Sample societies (the planned pilot pool), ranked by validity flags and by how much
of their source material we already hold ("usable": share of data points whose sources are openly available).

| Society | Region, focal year | Sources | Usable | Why |
|---|---|---|---|---|
| Sirionó | Bolivia, 1940 | 1 (Holmberg) | 100% | One author, one book; a famous portrait of "simple" foragers that later work (e.g. Stearman's restudy) reads as a population reduced by epidemics and displacement |
| Yukaghir | Siberia, 1850 | 1 (Jochelson) | 100% | One author; sources ~70 years after the focal year |
| Deg Xit'an | Alaska, 1880 | 3 (Osgood) | 67% | One author; 78-year gap |
| Tsonga | Mozambique, 1920 | 1 (Junod) | 100% | One missionary author |
| Blin | Eritrea, 1850 | 1 (Munzinger) | 100% | One 19th-century traveller and consul |
| Madia (Maria Gond) | India, 1938 | 1 (Grigson) | 100% | One colonial officer |
| Manchu | China, 1920 | 1 (Shirokogoroff) | 100% | One author |
| Tupinambá | Brazil, 1600 | 10 | 60% | Coded from 16th–17th-century missionary and captive/traveller accounts (Léry, Staden, Thevet, Abbeville, d'Évreux) plus Métraux's 1948 synthesis; a classic case for checking hostile or sensational reports (cannibalism) |
| Abkhaz | Caucasus, 1880 | 4 | 50% | Mostly secondary surveys of the Caucasus (Byhan, Lotz, Luzbetak) written 40–75 years after the focal year |
| Mbuti | Congo, 1930 | 8 | 12% | Turnbull; 35-year gap; few sources in hand |
| Yanomami | Venezuela, 1965 | 3 (Chagnon) | 0% | Sole, contested author; in copyright |
| Dobuans (not in the SCCS) | Papua New Guinea | 1 (Fortune) | – | Sole source is the work behind Benedict's "paranoid" Dobu |

The first seven are the cheapest informative tests: one author each, already fully available, so the coding pass
can check every code against the only text Murdock used, and a later ethnography can then test whether that
text was right.

## Caveats

- Everything here is from bibliographic metadata as D-PLACE records it; author types are guesses (see above).
- Focal years are D-PLACE's `main_focal_year`; 8 societies have none.
- Source dates are the edition year in the bibliography, not the date of writing: old accounts cited in modern
  editions or translations (e.g. Léry and Staden for the Tupinambá) inflate the "gap". The North American gap is
  not mainly this effect: there the cited works are themselves 20th-century fieldwork.
- "One author" uses the first author's surname, so co-authored works count once and two authors with the same
  surname would merge (rare; checked for the top names).
