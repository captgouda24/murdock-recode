# Coding pass v1: results

60 societies, 24 variables, 1,440 records, coded blind from the sources Murdock cites. Rules were fixed beforehand in `data/coding/v1/protocol.md`. No person has checked any of this yet.

## What we found

Murdock coded 1,155 of the 1,440 records.

| Compared with his code | Records |
|---|---|
| Our reading matches | 582 |
| Our reading differs | 195 |
| We judged that his sources can't settle it | 378 |

Where we gave a code, it matched his in 582 of 777 cases (75%).

The 195 differences then went through three checks:

| Stage | Result |
|---|---|
| Blind reviewers, codes labelled only A and B | 79 clearly ours, 106 leaning ours, 5 either, 5 leaning Murdock |
| Defenders of Murdock, on the 79 | 21 defensible, 27 a difference of definition, 31 no defence found |
| My reading of the quotes for the 31 | 22 strong, 9 doubtful |

So 22 cases look like errors in the Atlas: 2.8% of the 777. This is not an error rate. The 106 "leaning" cases never reached the last two stages, the 582 matches were hardly checked, and the sample is not random.

The 22 are in `docs/coding_v1_hand_check.md`. By variable: slavery 3, premarital sex 3, political succession 3, family form 3, farming by sex 2, farming share 2, plough 2, and one each for class, settlement pattern, community size and high god.

## Where Murdock's sources don't settle the code

378 was too strict. Reviewers looked at all 147 cases outside the subsistence shares and a sample of 25 of the 231 shares:

| Ruling | Not shares (147) | Shares (25) |
|---|---|---|
| Murdock's code is a reasonable reading | 85 | 15 |
| The text can't settle it | 42 | 10 |
| A third code fits better | 20 | 0 |

## Agreement by variable

High: residence 96%, descent 93%, plough 90%, marriage payments 89%. Low: gathering by sex 35%, herding by sex 37%, farming by sex 56%, premarital sex 59%.

## Cautions

- **Same model.** The adjudicator, reviewers and defenders are the same model and may share blind spots.
- **Selected evidence.** Reviewers started from pages our coders had chosen, though they also searched the texts.
- **Easy test cases.** Reviewers backed the agreed code in 98 of 100 controls, but 79 of those used a random wrong alternative.
- **Unblinded steps.** The defenders and I knew which code was Murdock's.
- **Sources.** The 60 are societies whose sources we could get, mostly one source each. Murdock may also have used works he did not cite.
- **Memory.** The model partly recalled Murdock's codes for nine societies. Without them agreement is 76%.
- **Unclear categories.** The codebook leaves room on what counts as the local community, "mostly women" against "women alone", and whether silence means absence.

## Files

- `data/coding/v1/final/`: records with quotes and pages; `scores.csv`: comparison with the Atlas
- `data/coding/v1/audit/rulings.csv`: blind rulings; `defence.csv`: defence round and my reading
- `scripts/score_coding_v1.py`, `scripts/audit_v1_build.py`, `scripts/audit_v1_score.py`
