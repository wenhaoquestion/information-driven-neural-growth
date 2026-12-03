# What a delayed replacement test establishes

The review compares two forecasts sealed for the same fresh block. A gain of \(\log 10\) qualifies the challenger and can change the **next unissued block** after release. It never recovers the losses already incurred on validation. On the registered replacement law, a correctly nominated \(-CD\) challenger beats the old \(+AB\) incumbent by the threshold on **98.34%** of fresh 64-row tests. Each block still served by the old term costs **13.28 expected nats** against immediately serving the new truth. [Registered design](../BRIEF.md) · [Exact power and timing](DELAY.md)

## Freshness, dependence and repeated decisions

| Question | Result |
|---|---|
| Does searching many entries invalidate the next test? | A challenger chosen from prior releases can have a valid per-review false-qualification bound of **10%**. It is sufficient that, conditional on issue information and the validity mask, the incumbent's product Bernoulli law be correct on the evaluated rows. A directional conditional supermartingale assumption also suffices. Reusing the validation outcomes to select the challenger or to choose which rows count can invalidate the bound. [Proof, informative missingness and repeated reviews](BLOCK_TEST.md) |
| Is calibrated hourly risk enough? | For 64 fair hourly marginals, a constant pair sign and an empty-to-\(+1\) test, qualification requires at least 42 successes. Its probability is **0.84%** under independent labels. The sharp maximum is **13.64%** under pairwise independence and **76.19%** under marginal calibration alone. All three cases use identical forecasts on fresh rows. [Dependence counterexamples](DEPENDENCE.md) |
| Why not normalize the review like the bank? | With calibrated hourly marginals, the geometric mean of the hourly likelihood ratios has expectation at most one under arbitrary dependence. In this dictionary that mean is at most \(e^2<10\), so swapping in that statistic would make qualification impossible at the registered threshold. The bank uses mean expert loss to learn mixture weights. [Mean-ratio calculation](DEPENDENCE.md) · [Bank update and comparator](BANK.md) |
| Does a successful review ensure a future saving? | Its reduction is measured only on the sealed validation trajectories. A terminal qualification can have zero serving exposure. An infinite sequence of fresh tests can produce a false first fill almost surely, even with independent fair labels and the actual historical-score opening rule. [Repeated-test construction](BLOCK_TEST.md) |

For Seattle, we reconstructed all **19 reviews** across both clocks from the issued forecasts. Shared openings leave **13 distinct comparisons**. Holding each comparison's incumbent hourly probabilities fixed, the largest possible qualification probability over compatible within-month dependence laws ranged from **61.95% to 94.53%**. Each maximum is attainable for that panel. These figures describe what the hourly marginals permit. Estimating Seattle's actual false-qualification rate would require evidence about its joint label law. [Marginal assumptions, sharp bounds and all 13 reviews](MARGINAL_AUDIT.md)

## What waiting costs

At lag \(L\), a fresh true challenger ready at the onset \(s\) can first serve at \(s+L\). If the search needs the first changed receipt to nominate it, its earliest installation is \(s+2L\). For the primary clock these are two and four stale blocks respectively. Rejections, other nominees and an occupied review slot can extend either wait.

Over the 160 shifted blocks, a prescribed test that immediately retries the true challenger after every rejection loses **13.50 expected nats** at lag one and **27.01** at lag two against the immediate true correction. If its first nomination waits for a changed receipt, these totals become **26.78** and **53.56**. These calculations hold the tested pair and incumbent fixed until the swap succeeds. With the actual historical score, a positive expected single-block gain can take several releases to overturn the old score. The native fixture traces this delay through alternative challengers and a pending review. [Derivation, finite-horizon censoring and release replay](DELAY.md)

The deployed rule can keep accepting fresh wins and still lose to a permanent slot. On a periodic stream with two-block delay, **all 63 installed swaps** beat the incumbent by at least 9.79 nats on their validation blocks. The new term first serves two blocks later. Replaceable loses **365.30 more nats in expectation** across 192 scored blocks, and loses on every realization. The deficit grows linearly with further cycles. [Construction, proof and native replay](REPAIR_FAILURE.md)

On the registered disjoint-replacement simulation, all 24 delayed runs reached the new term, with a median delay of 14 blocks. Replaceable saved **2,018.60 nats** on average against permanent and cost **52.71 nats** against immediate selection. Over Seattle's 8,758 settled hours, replaceable cost **12.974 nats** against permanent on the two-month clock and saved **24.723 nats** on the one-month clock. The lowest delayed loss was 2,164.169 nats for the entry fixed at the end of warm-up. [Controlled paired results](../prototype/results/tables.md) · [Seattle results](../evaluation/RESULTS.md)

## What replacement and extra computation can buy

On the persistent additive law with true logit \(h+AB-CD\), the best predictable single-entry policy incurs **900.56 expected excess nats** over 10,240 shifted rows relative to two known additive corrections. Even a selector allowed to see every current feature and change its entry separately on each row still incurs **354.82**. The best possible probability mixture respecting the bank's 5% prior-share floor incurs **408.93**. These comparators use the registered fixed base. The two-term oracle receives the identities and signs for free. [Capacity proofs and numerical enumeration](CAPACITY.md)

One served correction also leaves a full-table search bill. On a constructed width-37 fixture with 355 calendar pairs, 1,421 entries and two outstanding 744-row panels, the replaceable policy's peak numerical payload was **95,912 bytes**. The fixed bank used **616,176 bytes**. The bank reconstructs expert forecasts from saved signs and logits; it need not materialize a dense panel-by-expert table. These counts exclude Python metadata, caller storage and transient kernel workspace. [Native work and memory checks](CAPACITY.md)

## Relation to Round 5

Round 5 established the pathwise sharp log-loss bound for a sealed panel's marginal mixture, the difference from a joint mixture over trajectories, and a delayed posterior bound for separate feedback chains. Round 12's bank uses one chronological posterior with fixed share and per-block mean losses. Its exact decomposition adds the price of using stale weights and retains the distinction between block means and total hourly loss. The fresh head-to-head threshold, arbitrary-dependence pass bounds, delayed replacement cost and one-slot representation gap concern different questions. [Round 5 panel identities](../../round_05/theory/MARGINALS.md) · [Round 5 feedback chains](../../round_05/theory/DELAYED_COMPARATOR.md) · [Round 12 bank decomposition](BANK.md)

## Reproduce

All seven checkers passed at handoff, including both marginal-audit modes. The sealed Seattle reviews reproduced all 19 native gains exactly. The 7 model-lock and 16 study-freeze file digests also matched. Run from the project root. [Round 12 synthesis](../SYNTHESIS.md) · [Model lock](../prototype/model_lock.json) · [Study freeze](../prototype/freeze.json)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_block_test.py
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_dependence.py
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_marginal_audit.py
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_marginal_audit.py --seattle research/growth_coordination_20261120/round_12/evaluation
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_delay.py --certify --native
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_repair_failure.py
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_capacity.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_bank.py --prototype
~~~
