# Replacing a correction under delayed feedback

A replaceable slot **saved 2,018.60 nats per stream** against a permanent slot when the original +AB interaction was replaced by −CD. The primary two-block delay gave a paired 95% interval of **1,992.09 to 2,045.12 nats saved**. All 24 seeds benefited. Both policies initially installed the correct +AB. The experiment therefore shows recovery from an interaction that became obsolete. The strongest comparator on this law was immediate selection from the same historical scores. It beat the replaceable policy by 52.71 nats per stream [45.92, 59.50], winning on all 24 seeds. [All six policies on both clocks](results/tables.md)

## Registered loss comparison

Each law uses 24 paired seeds. Every stream contains 24 warm blocks, then 192 scored blocks of 64 cases. The law changes at scored block 33. The two-block clock releases block t−2 before issuing t. The prompt clock releases t−1. Each reported mean covers the full 12,288 scored cases per seed, including those before a policy installs or repairs its slot. Intervals are mean ± 1.96 standard errors of the seed differences and are unadjusted across contrasts.

| Law after change | Delayed replaceable | Delayed permanent | Delayed difference [95% interval] | Wins / ties / losses | Prompt difference [95% interval] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Replace +AB with −CD | 6,893.10 | 8,911.71 | −2,018.60 [−2,045.12, −1,992.09] | 24 / 0 / 0 | −2,049.82 [−2,076.24, −2,023.41] |
| Reverse +AB to −AB | 6,977.06 | 11,036.16 | −4,059.09 [−4,084.85, −4,033.34] | 24 / 0 / 0 | −4,113.91 [−4,139.23, −4,088.59] |
| Remove +AB | 7,640.09 | 8,660.16 | −1,020.06 [−1,033.82, −1,006.30] | 24 / 0 / 0 | −1,034.85 [−1,049.87, −1,019.84] |
| Keep +AB and add −CD | 7,190.63 | 7,178.55 | +12.08 [−3.30, +27.46] | 9 / 0 / 15 | +16.91 [+0.85, +32.97] |
| Keep +AB | 6,784.31 | 6,784.31 | 0.00 [0.00, 0.00] | 0 / 24 / 0 | 0.00 [0.00, 0.00] |

On the primary replacement law, the delayed clock cost replaceable 40.11 more nats than the prompt clock [33.39, 46.82]. Immediate selection was best on replacement and reversal on both clocks. On removal it had the lowest delayed loss (7,624.68), while replaceable had the lowest prompt loss (7,616.42). Warm-fixed had the lowest mean loss on addition and stationary data under both clocks. The mixture bank averaged 7,584.69 nats on delayed replacement. It assigned half its initial weight to empty, updated weights using mean case loss for each released block, and shared 5% back to the initial prior. [Absolute, paired and per-seed losses](results/seed_outcomes.csv)

## What actually served

On delayed replacement, replaceable first served the correct pair **and offset** a median of 14 blocks after the change, with a range of 10–39. Immediate selection reached it in a median of 9.5 blocks. The permanent slot remained at +AB for all 24 streams. With prompt release, the replaceable median fell to 11.5 blocks. A zero delay in the service ledger means the entry already served on the first changed block. Unreached streams are right-censored after scored block 192. [Repair times and censoring](results/seed_repair.csv)

![Share of all 24 seeded paths actually serving the changed correction on each issue](results/changed_service.png)

Both permanent curves stay at zero on all three changes shown. The removal curves can fall after reaching 100% because a later issue can refill an empty slot. Under delayed release, all 24 removal streams eventually served empty and all ended empty. There were 27 actual deletions and three later departures from the correct empty state. On the additive law every replaceable stream served −CD at least once, but only 15 of 24 served it at the end under either clock. A one-slot policy can serve either true component individually. It cannot serve both on the same case. On the delayed clock 173 of the 175 additive-law swaps switched between the two true components. [Installed transitions and reviewed alternatives](results/reviews.csv)

The audit distinguishes a mistake about identity or magnitude from a prediction-redundant change. Delayed replacement had 154 reviews, 95 installations and 71 swaps across all seeds. It passed through 47 entries that did not match the then-current generating correction. These were 24 installations of half-strength −CD and 23 of half-strength +AB. None of the installed changes on these replacement streams left an already-correct entry for a wrong entry under the law in force on that issue. In stationary data the policies made identical scored forecasts and no swaps. All five delayed laws had zero installed replacements classified as prediction-redundant on their effective synthetic issue. [Complete classifications and exposure](results/controlled.json)

## Release, issue and pending reviews

At the scoring cut the later clock had released 23 of 24 warm blocks and the prompt clock all 24. The fixed warm arm chose its entry only after processing the due release for that first scored issue. The last outstanding warm block on the delayed clock could still update an active search or the bank. A tested panel uses its actual original base, signs, incumbent and challenger trajectories. A later release can install only for a subsequent issue. Four terminal reviews on the delayed additive law and two on the prompt additive law met the threshold after the last issue. They installed nothing and received zero future exposure. [Numerical interface](API.md) · [Boundary fixture](panel_fixture.json)

For example, replacement seed 91200 used A=9, B=3, C=0, D=4. During the first scored block, +AB challenged empty. Its 64 stored forecasts earned a 13.726-nat confirmation advantage. Both policies continued serving empty on scored block 2 and installed +AB for scored block 3. After the law changed, replaceable installed half-strength −CD for block 41, then −CD for block 47 after a 2.336-nat confirmation advantage, above ln(10). The permanent head stayed at +AB. The raw records retain the accepted and rejected reviews and both original trajectories. [Review receipts by seed](results/reviews.csv) · [Primary case ledger](results/replace_cd.npz)

On the delayed replacement law, 294,912 scored forecasts included 148,050 positive labels. At probability threshold 0.50 replaceable issued 147,965 alarms and permanent issued 147,577. There were 29,462 upward switches and 29,074 downward switches. False alarms fell from 56,188 to 43,111, and misses fell from 56,661 to 43,196. Across these cases their mean absolute probability difference was 0.1656. The other thresholds, 0.20 and 0.80, and all six policies are included in the action export. [Seed-level actions and denominators](results/seed_actions.csv)

## The price of maintaining the slot

For 12 signed coordinates, the dictionary has 66 coordinate pairs, four nonzero offsets per pair, and one empty entry. Replaceable and permanent each served at most one correction. Through warm fit, deployment and terminal settlement on the delayed replacement law, replaceable maintained scores over **3,663,360 expert-case combinations per seed**. Permanent stopped updating after its first installation and averaged **415,520**. The optimized calculation used 912,384 signed products and 55,296 distinct shifted log losses for replaceable. The bank mixed all 265 entries per case and updated 57,240 individual weights over its lifetime. Score-table counts, computed operations and actual served terms are reported separately. [Lifetime resources](costs.md)

The two review heads retained 3,176 bytes of static numeric arrays each. Their peak pending numeric payload was 3,584 bytes on the delayed primary law, compared with 13,568 for the bank. The Python entry catalog occupied an additional 25,728 bytes per head on this runtime. On the separate variable-length fixture, median scored issue/release times were 0.353/1.215 µs per case for replaceable, 0.274/0.210 for permanent, 0.319/1.173 for immediate and 2.485/1.424 for the bank under delay two. Timing includes public-call validation and feedback handling. Native row-level timing for registered seeds and separately traced temporary allocation peaks are available. [Timing and allocation scope](timing.json) · [Cost receipts](results/resources.json)

## Reproducibility

The shared model and independent boundary fixture were locked before the registered generator and both clocks ran. The public evaluator's implementation lock carries matching hashes for the numerical module, API, fixture and model lock. The portable tests also passed after extracting the archive into a fresh directory. [Shared model and fixture](shared_model.zip) · [Model lock](model_lock.json) · [Study freeze](freeze.json) · [Reproduction instructions](REPRODUCTION.md)

An independent chronological replay regenerated all 19,906,560 warm and scored forecasts, 13,737,600 bank weights, 3,206 prospective reviews and 1,342 installations. All six qualifying terminal reviews were blocked from installation. The maximum forecast difference was 2.67×10⁻¹⁵ and the largest cumulative-loss difference was 1.82×10⁻¹² nats. [Independent verification receipt](ledger_verification.json)

The five archives store issue-time baseline probabilities and signs, labels and validity, case-level forecasts for each arm, bank weights, incumbent and challenger IDs, pending review blocks and issued challenger probabilities under both clocks. The controlled JSON stores release timelines, horizon settlements, eligibility windows, native work, timings and paired summaries. [Replacement](results/replace_cd.npz) · [Reversal](results/reverse_ab.npz) · [Removal](results/remove_ab.npz) · [Addition](results/add_cd.npz) · [Stationary](results/stationary.npz)
