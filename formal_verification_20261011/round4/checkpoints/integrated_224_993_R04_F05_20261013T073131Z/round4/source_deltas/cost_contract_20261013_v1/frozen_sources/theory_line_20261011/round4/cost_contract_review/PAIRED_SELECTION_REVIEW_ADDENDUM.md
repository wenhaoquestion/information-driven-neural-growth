# R04-E02-THEORY-01: paired-selection correction addendum

**Revised disposition: make the narrow scalar-interface correction before numerical-adapter assignment.** This supersedes the readiness conclusion of `DEVELOPMENT_FAILURE_REVIEW.md` only because of the newly identified selection-statistic mismatch. Its development, failure and resource findings remain valid. Preserve the original frozen package and prior review; issue a separately hash-bound corrected version. This is not a reason to close the candidate or retune it.

## Source mismatch and bounded witness

The original manifest remains `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7`. The inherited controller (`experiment_line_20261011/round2/code/controller.py`, SHA-256 `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe`) forms `gain = base - row['losses']` elementwise and then computes its mean and `std(ddof=1)/sqrt(n)` at lines 125–135. Growth/deletion eligibility uses that paired mean; CE means independently determine penalized scores.

The executable scalar contract (`contract.py`, SHA-256 `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144`) instead computes `gain = continuation_ce - challenger_ce` at lines 168–176. Exact-real equality does not make these reduction orders interchangeable in floating-point arithmetic. The contract prose promises inherited paired selection, so relying on the prose while leaving the helper unchanged would leave a contradictory implementation interface.

I inspected the parent's source-isolated scalar probe and output without rerunning them:

| Probe artifact | SHA-256 |
|---|---|
| `paired_selection_probe.py` | `05796fe60dff61c8701449d4453150c36aa126024a75715734ce10e12278bd60` |
| `PAIRED_SELECTION_PROBE.json` | `5a07d7a2ccbab0de5a57b7272dd5ed474f75ba72f53eeca8bd2c8dffdff246db` |
| Earlier development/failure review, unchanged | `2d43aecb01014be0b796eed93e6205598828cc79e74676ec4c7f60f08b24aa4a` |

The finite synthetic fixture is continuation losses (.1,.1) and challenger losses (.08,.10400000000000001). The paired mean is .008, but the difference of separate means is .008000000000000007. Paired ddof=1 SE is .012000000000000004, so `.002 + .5*SE` is .008000000000000002. The inherited-style strict test rejects growth while the helper admits it. With parent width 8 and challenger width 12, the admitted challenger also wins the unchanged penalized-score comparison. Thus this is a possible action discrepancy, not merely a different logged statistic.

The witness concerns a two-item synthetic reduction, not a reconstruction of the actual 662-row gate, a learner execution, or evidence about frequency/occurrence in Landsat. That limited scope is enough to refute treating the two floating-point interfaces as generally equivalent. The concern also applies to deletion eligibility's use of the paired mean, though this witness establishes growth discrepancy alone.

## Minimal correction and acceptance check

Pass an explicitly supplied finite `paired_mean_gain` and paired `ddof=1` SE to `accept_challenger`. The future caller must compute them from the elementwise paired loss differences with the inherited reduction semantics. Use these statistics for growth/deletion eligibility. Retain separately computed continuation and challenger CE means for the existing `(mean_CE + .001*width, width, order)` score ordering. Validate the added statistic without changing margins, strictness, penalty, cadence or comparator.

A source regression should preserve this boundary witness and show that the corrected helper rejects it using the paired mean. Retain the finite-statistic checks and existing score/tie behavior. Freeze the corrected signature, caller contract and regression receipt for targeted review before adapter assignment. No learner run, actual gate data, exposed-test access, threshold tolerance or outcome-driven tuning is needed. The exhaustive hypothetical cost simulation does not derive its Boolean outcomes from this helper; a full simulation rerun is unnecessary unless the correction also changes cost formulas or their interface.

## Resources and scope

Active CONTROL and absence of STOP were checked. This addendum used source/probe text reads and hashes only; it executed no diagnostic, learner, model or array operation. The parent's existing resource receipt records one measured source-helper probe of 0.003216249984689057 seconds plus one disclosed untimed scalar discovery invocation; this review does not duplicate or erase that work. No peer source or original review was edited. The added report remains inside the assigned theory review directory and resource limit.
