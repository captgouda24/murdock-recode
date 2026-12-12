# Ethnographic Atlas vs SCCS: how often do two codings of the same society agree?

Built by `scripts/compare_ea_sccs.py` from the D-PLACE copies of the EA (v3.3) and SCCS in `data/dplace/`.
Full results: `data/processed/ea_sccs_agreement.csv` (one row per pair) and `data/processed/ea_sccs_confusion/`
(a cross-tab per pair).

## What was matched

- **Societies.** All 186 SCCS societies match exactly one EA society through D-PLACE's `xd_id`.
- **Copied variables (91 pairs).** SCCS variables 201–292 and a few others are the EA codes copied into the
  SCCS ("identical to EAxxx"). They agree 100% on every variable, so they carry no information about
  reliability; they are listed only for completeness.
- **Independently coded variables (35 pairs).** For the SCCS, Murdock and collaborators re-coded many traits
  from sources pinned to one time and place: Murdock & Morrow 1970 (subsistence), Murdock & Wilson 1972
  (settlement, family, residence, descent, succession), Tuden & Marshall 1972 (political organisation),
  Murdock & Provost 1973 (division of labour by sex; cultural-complexity scales), Murdock 1970 (kin terms).
  Outside coders: Broude & Greene 1976 and Frayser 1985 (premarital sex), Paige & Paige 1981 (circumcision).
  White's 1989 bridewealth code is probably recoded from the EA and is flagged "possibly derived".
  Category schemes differ, so both sides were mapped onto a common, usually coarser, scale (the `common_scale`
  column; mappings are in the script). κ is Cohen's kappa; weighted κ uses linear weights for ordered scales.

Caveat: many of the "independent" codings are by Murdock himself or his students, a few years after the EA,
often from the same ethnographies. Disagreement therefore measures **coding noise and re-pinpointing**, not
source error. Agreement is an upper bound on what a check against different sources would find.

## Headline findings

1. **Broad structural traits are coded consistently.** Class stratification (κ 0.93), descent (0.91),
   agricultural intensity (weighted κ 0.88), levels of jurisdiction above the community (0.86), settlement
   fixity (0.85), principal crop (0.82), cousin terminology (0.79) and marital residence (0.77) all agree well.
2. **Quantities agree much worse, even with the same bins.** Mean community size uses identical size
   classes in both codings, yet only 47% of societies get the same class (weighted κ 0.60). Shares of
   subsistence from hunting, fishing, husbandry and agriculture agree only moderately (κ 0.64–0.67), even
   after collapsing to three levels; gathering is worst (κ 0.22).
3. **The division of labour by sex is the noisiest family.** For agriculture, animal husbandry, gathering
   and fishing only 46–62% of societies get the same code (κ 0.21–0.38; weighted 0.37–0.53). Metal working
   and hunting look fine on raw agreement (96%) only because nearly every society is "males only"; their
   κ is near zero.
4. **Norms are shaky.** Girls' premarital sex norms vs Broude & Greene: 62% agreement, κ 0.43 (n = 108);
   vs Frayser: κ 0.45 (n = 33). Political sovereignty levels (Tuden & Marshall) agree less than Murdock's
   own jurisdictional-hierarchy scale (κ 0.50 vs weighted 0.86).
5. **Some disagreement is definitional, not error.** Circumcision agrees 95% once one notes that Paige &
   Paige lump subincision with "absent" (all five mismatches, the Northern Aranda, Lesu, Samoans, Tikopia and
   Marquesans, practise subincision or superincision). Mappings like this must be checked before reading a low κ as noise.

## All independent pairs, least reliable first

| EA variable | SCCS variable (source) | n | exact agreement | κ | weighted κ |
|---|---|---|---|---|---|
| EA044 Sex differences: metal working | SCCS140 Manufacturing: Metal (sexual division of labor) (Murdock & Provost 1973) | 75 | 96% | -0.014 | -0.014 |
| EA001 Subsistence economy: gathering | SCCS11 Gathering - Contribution to Food Supply (Murdock & Morrow 1970) | 182 | 77% | 0.220 | 0.254 |
| EA051 Sex differences: hunting | SCCS106 Food Collection: Large Land Fauna (sexual division of labor) (Murdock & Provost 1973) | 137 | 96% | 0.271 | 0.271 |
| EA053 Sex differences: animal husbandry | SCCS114 Food Production: Large Domestic Animals (sexual division of labor) (Murdock & Provost 1973) | 85 | 46% | 0.210 | 0.371 |
| EA054 Sex differences: agriculture | SCCS111 Food Production: Crop Tending (sexual division of labor) (Murdock & Provost 1973) | 124 | 46% | 0.327 | 0.456 |
| EA050 Sex differences: gathering | SCCS99 Food Collection: Vegetal (sexual division of labor) (Murdock & Provost 1973) | 104 | 58% | 0.335 | 0.500 |
| EA052 Sex Differences: fishing | SCCS104 Food Collection: Fishing (sexual division of labor) (Murdock & Provost 1973) | 128 | 62% | 0.378 | 0.532 |
| EA078 Norms of premarital sexual behavior of girls | SCCS165 Premarital Sex Attitudes - Female (Broude & Greene 1976) | 108 | 62% | 0.434 | 0.544 |
| EA078 Norms of premarital sexual behavior of girls | SCCS961 Restrictions on Premarital Sex (Frayser 1985) | 33 | 64% | 0.446 | 0.550 |
| EA031 Mean size of local communities | SCCS63 Community Size (Murdock & Wilson 1972) | 148 | 47% | 0.389 | 0.598 |
| EA072 Political succession | SCCS77 Local Political Succession, Primary (Murdock & Wilson 1972) | 142 | 72% | 0.638 | – |
| EA006 Transactions at marriage: prevailing type | SCCS1195 Bridewealth (White 1989 (likely EA-based)) | 75 | 77% | 0.645 | – |
| EA040 Domestic animals: type | SCCS6 Animals - Domesticated (Murdock & Morrow 1970) | 178 | 73% | 0.651 | – |
| EA033 Jurisdictional hierarchy beyond local community | SCCS83 Levels of Sovereignty (Tuden & Marshall 1972) | 182 | 66% | 0.500 | 0.663 |
| EA002 Subsistence economy: hunting | SCCS9 Hunting - Contribution to Food Supply (Murdock & Morrow 1970) | 182 | 82% | 0.648 | 0.676 |
| EA003 Subsistence economy: fishing | SCCS7 Fishing - Contribution to Food Supply (Murdock & Morrow 1970) | 184 | 81% | 0.638 | 0.679 |
| EA004 Subsistence economy: animal husbandry | SCCS5 Animal Husbandry - Contribution to Food Supply (Murdock & Morrow 1970) | 186 | 83% | 0.666 | 0.717 |
| EA048 Sex differences: boat building | SCCS147 Miscellaneous: Boatbuilding (sexual division of labor) (Murdock & Provost 1973) | 73 | 94% | 0.614 | 0.735 |
| EA005 Subsistence economy: agriculture | SCCS3 Agriculture - Contribution to Local Food Supply (Murdock & Morrow 1970) | 186 | 78% | 0.666 | 0.754 |
| EA008 Domestic organization | SCCS68 Form of Family (See 79, 80) (Murdock & Wilson 1972) | 185 | 81% | 0.705 | 0.757 |
| EA049 Sex differences: house construction | SCCS148 Miscellaneous: Housebuilding (sexual division of labor) (Murdock & Provost 1973) | 146 | 76% | 0.604 | 0.761 |
| EA009 Marital composition: monogamy and polygamy | SCCS79 Polygamy (Murdock & Wilson 1972) | 185 | 82% | 0.717 | 0.762 |
| EA012 Marital residence with kin: prevailing pattern | SCCS69 Marital Residence (Murdock & Wilson 1972) | 184 | 88% | 0.772 | – |
| EA047 Sex differences: pottery making | SCCS136 Manufacturing: Pottery (sexual division of labor) (Murdock & Provost 1973) | 90 | 86% | 0.637 | 0.774 |
| EA045 Sex differences: weaving | SCCS128 Intermediate Processing: Loom Weaving (sexual division of labor) (Murdock & Provost 1973) | 66 | 82% | 0.675 | 0.783 |
| EA027 Kin terms for cousins | SCCS643 Patterns for Cross-cousins (Murdock 1970 (kin term patterns)) | 141 | 84% | 0.793 | – |
| EA029 Agriculture: major crop type | SCCS4 Crops - Principal (Murdock & Morrow 1970) | 141 | 91% | 0.817 | – |
| EA046 Sex differences: leather working | SCCS134 Manufacturing: Leather (sexual division of labor) (Murdock & Provost 1973) | 58 | 81% | 0.684 | 0.817 |
| EA030 Settlement patterns | SCCS150 Scale 2- Fixity of Residence (Murdock & Provost 1973 (scale 2)) | 186 | 82% | 0.696 | 0.847 |
| EA030 Settlement patterns | SCCS61 Fixity of Settlement (Murdock & Wilson 1972) | 186 | 82% | 0.696 | 0.847 |
| EA033 Jurisdictional hierarchy beyond local community | SCCS157 Scale 9- Political Integration (Murdock & Provost 1973 (scale 9)) | 184 | 84% | 0.764 | 0.858 |
| EA037 Male genital mutilations | SCCS562 Circumcision (Paige & Paige 1981) | 92 | 95% | 0.861 | – |
| EA028 Agriculture: intensity | SCCS151 Scale 3- Agriculture (Murdock & Provost 1973 (scale 3)) | 186 | 87% | 0.819 | 0.875 |
| EA043 Descent: major type | SCCS70 Descent - Membership in Corporate Kinship Groups (Murdock & Wilson 1972) | 167 | 94% | 0.913 | – |
| EA066 Class differentiation: primary | SCCS158 Scale 10- Social Stratification (Murdock & Provost 1973 (scale 10)) | 186 | 96% | 0.928 | 0.932 |

## What to pilot first, and why

- **Division of labour by sex (EA050–EA054)** and **subsistence shares (EA001–EA005)**: the largest
  disagreements on concrete, checkable facts, and among the most used EA variables in economics (e.g.
  plough and gender-norms papers). A source-grounded recode can say which coding the text supports.
- **Community size (EA031)**: same bins, half the societies disagree; the sources usually give numbers, so
  an LLM can quote them.
- **Premarital sex norms (EA078)** and **political succession (EA072)**: low agreement and heavy use;
  also the variables most exposed to the validity problems (hearsay, idealised norms, observer bias).
- **Controls**: stratification (EA066), descent (EA043) and cousin terms (EA027) agree well, so they serve
  as a check that the LLM reproduces Murdock where human codings already converge.

## Caveats

- Harmonised scales lose detail; a different mapping could move κ by a few points (see the script).
- SCCS codings are pinned to a time and place that sometimes differs from the EA's focal year or sub-group;
  some disagreements are real differences between those cases.
- SCCS11 (gathering) has code labels and descriptions that are offset from each other in D-PLACE; the
  labels were used. Its low κ is partly that problem and partly the EA's 6–15% bin straddling the SCCS's 10%.
- Only the first value was used where a society has several sub-case codings (none occurred in these pairs).
