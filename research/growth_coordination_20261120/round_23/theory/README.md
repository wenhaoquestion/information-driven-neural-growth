# When does one guarded decision change the forecast?

**Most of the measured controlled benefit arrived after the first three issues in both switch orders.** On the original delayed common-then-subgroup streams the whole gain was +14.256 nats per seed. Guarded prefixes attributed +.322 to the first three issues and +13.935 to later issues. Unguarded prefixes attributed −.506 and +14.762. Positive gain throughout means unguarded loss minus guarded loss, with parent fallback available to both. The 24 original seed paths supplied 73,573 withheld A readings. [Registration](../BRIEF.md) · [Predictions and paired intervals](PREDICTION_RESULTS.md)

A later gain can come from the original fork continuing to predict. Freezing the chosen trees on the very same switch histories would have yielded larger later gains of +49.14 and +17.57 per seed, respectively. In the fresh Fremont comparison the guard **lost 2.760 nats** under two-month feedback. In the Thomas transfer the delayed policies tied on measured outcomes. [Frozen versus adapting choices](../checks/frozen_persistence_controlled.md) · [Field results and fixed controls](FIELD.md)

## What the two decompositions establish

- **Both recover the same original score.** On guarded prefixes, switch one more issue from U to G and continue both alternatives with U. On unguarded prefixes, change the current issue from U to G and continue both alternatives with G. Adjacent differences telescope at every original target and class. Each interaction between decisions is credited to its latest issue in the first order and its earliest in the second. Both orders can give zero to a decision necessary for a three-way interaction. [Proof and finite subset enumeration](DECOMPOSITIONS.md)
- **Four forecasts per target suffice for the aggregate mechanism test.** Compare the two native forecasts with the two paths that switch just before the target’s three-issue window. This independently recovered observed and expected scores for all 4,608 target panels across the 24 delayed streams. The two primary later-minus-near estimates were +13.613 [4.990, 22.237] and +15.268 [6.221, 24.314]. [Independent reconstruction](RECENT_WINDOW.md) · [Shared assessment-label uncertainty](ASSESSMENT.md)
- **Equal current forecasts can lead to different edits.** Two free native trees agree on the entire covariate cube, see the same recent data, then choose a merge and a refit. Their next differing forecasts are .500000 and .731059. Conversely two paths can synchronize on the committed tape once the ordered tree and live review agree, even with an obsolete shadow in flight. [Conditions and native counterexamples](STATE.md)
- **An opposite answer across orders is possible.** In a 28-issue constructed learner, both orders recover +13.914 held-out nats at delay two. Later minus near is +9.591 on guarded prefixes and −4.588 on unguarded prefixes. A review that opened at issue 3 and closed at issue 6 changes the forecast according to the new rule at closure. Its whole-suffix effect reverses sign with the continuation rule. All 116 literal paths start from the same warm state. [Finite fixture](FIXTURE.md)

The registered simulation had 57 and 50 different dispositions out of 4,608 candidate times per prefix order. The implementation used 7,947 and 7,027 suffix issue visits, respectively, against 444,672 visits per order if every transition had been replayed with its prefix cached. These figures measure avoided visits. For all 96 streams across the four registered conditions, the six-worker original run used 29.86 seconds elapsed, 95.45 user CPU seconds and 6.78 system CPU seconds, with peak single-worker RSS of 70,287,360 bytes. [Operating and replay costs](../prototype/results/runtime.json) · [Work by target window](../prototype/results/controlled_work.csv)

## Reproduction

The project environment supplies Python, NumPy and SciPy. The rational fixture checks every switch subset and binary outcome vector on seven issues. The native fixtures rebuild short constructed tapes. The archive checks read the original R22 forecasts, saved R23 switch trees and the two site reports. The following command reruns the checks in fresh processes and verifies the inputs and output fingerprints. [Verification receipt](verification.json) · [Verifier](verify.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_23/theory/verify.py
~~~

The Round 22 clean receipt now covers all 36 public deterministic files, 5,880 array payloads in five controlled archives and all six theory outputs. The reconciliation also pins the lead's primary-score file that the older theory manifest omitted. [Round 22 clean reconciliation](../../round_22/theory/CLEAN_REPRODUCTION.md)
