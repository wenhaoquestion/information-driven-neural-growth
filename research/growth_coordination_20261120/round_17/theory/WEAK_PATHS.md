# From one review to the registered weak-stream policy

Across all 24 weak-law seeds, fitted H=8 saved **39.21 observed nats per seed** against coarse H=8 on the delayed clock. The paired 95% interval was **16.72 to 61.70 nats saved**, with a saving on 19 seeds and a loss on five. The same fitted head cost **90.03 nats** relative to leaving the commissioned warm pair alone and **88.76 nats** relative to the fixed probability bank. Each seed contributed the original 12,288 scored rows, including 32 pre-change blocks. [Original per-seed contrasts](../prototype/results/seed_contrasts.csv) · [Read-only reconstruction](check_weak_paths.py)

## Leaving empty in a changed regime

The one-review experiment starts with four wholly changed blocks, the correct unit warm pair and an empty incumbent. Find every actual ranking with precisely these conditions using the rankings' original history IDs. The four blocks have 256 valid rows. The histories are repeatedly sampled from a single evolving policy, with selection into the empty state affected by prior reviews. The denominator below is the number of observed ranking opportunities meeting the conditions, including their final reviews if censored. Grouped counts across seeds describe those paths. [Independent-episode experiment](DISCOVERY.md)

| Delayed policy | Opportunities | Nominated true tuple | Upper crossings on true tuple | Upper crossings on other tuple | Subsequent installations of true tuple |
|---|---:|---:|---:|---:|---:|
| Coarse H=1 | 543 | 69 | 4 | 10 | 4 |
| Fitted H=1 | 678 | 86 | 5 | 8 | 5 |
| Coarse H=8 | 160 | 21 | 10 | 3 | 10 |
| Fitted H=8 | 104 | 15 | 9 | 3 | 9 |
| Fine H=8 | 142 | 18 | 10 | 4 | 10 |
| Named fitted H=1 | 1,005 | 1,005 | 19 | 0 | 18 |
| Named fitted H=8 | 37 | 37 | 15 | 0 | 15 |

Every qualifying ranking opened a review on this archive. The fitted H=8 full search nominated \(ABC\) on 15/104 such rankings, versus 37/37 for the named-tuple diagnostic. H=1 produced many more opportunities. Repeated opportunities overlap in their four training blocks, so treating these review counts as independent trials would understate uncertainty. Once already serving a term, the head can also swap tuples, delete, or refit its coefficient. These opportunities have a different incumbent comparison.

Across **all 3,840 changed seed-issues** on the delayed fitted H=8 path, the head actually served the target on 1,419, another tuple on 1,941 and empty on 480. Contiguous spells of target identity account for 41 runs, bounded by the beginning and end of the changed window. Coarse H=8 served the target on 1,285 issues, other tuples on 1,933 and empty on 622. Named H=8 served the target on 3,347 and empty on 493. Thus 9 of the selected empty-to-target reviews installing the true tuple and 1,419 issues serving that tuple refer to different units of analysis. The latter includes service after swaps and refits.

## Matched forecast differences

These are mean **observed loss of fitted H=8 minus the indicated policy** in nats per full scored seed. Intervals on the primary clock use mean ±1.96 paired standard errors over 24 independent seeds. Lower favors fitted H=8. [Complete paired comparisons, all laws](../prototype/results/paired_intervals.csv)

| Comparator | Delayed difference [95% interval] | Prompt difference |
|---|---:|---:|
| Coarse H=8 | −39.21 [−61.70, −16.72] | −65.60 |
| Fitted H=1 | +31.75 [−0.93, +64.42] | +21.62 |
| Fine H=8 | +6.06 [−21.20, +33.32] | −12.64 |
| Fitted pair H=8 | −6.36 [−44.60, +31.88] | −2.00 |
| Named fitted H=8 | +132.26 [+104.11, +160.40] | +140.65 |
| Fixed bank | +88.76 [+59.18, +118.34] | +94.66 |
| Warm pair alone | +90.03 [+60.15, +119.91] | +95.63 |
| Warm fitted residual | +1.89 [−31.06, +34.84] | +16.86 |
| Immediate fitted reselection | −107.08 [−137.45, −76.71] | −106.23 |
| Uncorrected base | −1,139.37 [−1,174.08, −1,104.66] | −1,133.77 |

Holding H=1 instead gives a fitted-minus-coarse difference of −57.50 delayed and −35.04 prompt. Within the coarse class, H=8 minus H=1 costs 13.45 delayed and 52.18 prompt. On the full-strength law the delayed fitted-minus-coarse H=8 difference was −0.42 [−7.30, +6.45]. On stationary truth it was −53.75 [−86.36, −21.14] even though every nonzero triple worsens population loss at the correct anchor. A win over the coarse editing policy can therefore arise when both policies are making harmful edits. [Stationary reviews](NULL_REVIEWS.md)

## Work paid by the actual paths

Totals below cover all 24 weak seeds and all 192 scored issues on the delayed clock. Distinct ranked representations include empty and a retained incumbent where appropriate. The derivative count includes endpoint evaluations. Each charged shadow has 64 rows, including those retired after a decision. [Original event ledgers and digest manifest](../prototype/results/controlled.json)

| Policy | Historical rankings | Representations ranked | Scalar derivative evaluations | Shadows issued | Used | Discarded |
|---|---:|---:|---:|---:|---:|---:|
| Coarse H=1 | 2,379 | 2,095,899 | 0 | 2,238 | 2,238 | 0 |
| Coarse H=8 | 1,531 | 1,348,811 | 0 | 4,412 | 3,090 | 1,322 |
| Fitted H=1 | 2,304 | 510,413 | 21,795,840 | 2,304 | 2,304 | 0 |
| Fitted H=8 | 1,183 | 262,342 | 11,191,180 | 4,527 | 3,446 | 1,081 |
| Fine H=8 | 1,400 | 2,465,400 | 0 | 4,433 | 3,221 | 1,212 |

Fitted H=8 spent 69,184 shadow-row forecasts on panels discarded under delay. Prompt fitted H=8 used all 4,608 shadows. H=1 issues at most one shadow per review, giving it zero overlap discards on either clock. The fixed bank uses 1,761 experts per 64-row synthetic issue, representing 112,704 expert-row contributions. Its grouped mixture shares eight shifted sigmoid evaluations per row across triples. Four saved float64 loss vectors occupy 56,352 bytes before priors and other state. The fitted head's single-tuple service and its four-block search have separate costs. [Native accounting definitions](../prototype/API.md) · [Recorded study runtime across all laws and policies](../prototype/results/runtime.json)

The checker verifies the SHA-256 digests of the weak probability and event archives, recomputes all 624 seed/clock/policy totals from original issued rows, then checks the detailed score CSV. The per-issue state counts and review counts use their respective original ledgers. No replay or regenerated forecast enters these results.
