# When preserving the warm interaction pays

With the correct warm interaction \(+AB\), keeping it and adding \(-CD\) saves **900.56 expected nats** over the best one-slot forecast when both effects persist. Protecting the same \(+AB\) costs **933.04 nats** when \(-CD\) replaces it. A fresh test often approves the addition under *both* laws. The comparison changes sign because keeping the anchor changes which forecasts the model can serve afterward. [Design](../BRIEF.md) · [Proof and full-cube check](CAPACITY.md) · [Fresh-test probabilities](GATE.md)

## Capacity and the cost of choosing an anchor

Both oracles in the table know the changed law immediately. Protected chooses its best legal residual around the **same fixed** \(+AB\); repair chooses its best single entry including empty. Loss differences cover 160 changed blocks of 64 fresh, independent rows and use natural logarithms. Positive values favor repair.

| Changed logit relative to the common base | Best protected forecast | Best one-slot forecast | Protected minus one slot, expected nats |
| --- | --- | --- | ---: |
| \(+AB-CD\) | \(+AB-CD\) | \(+AB\) or \(-CD\) | −900.56 |
| \(-CD\) | \(+AB-CD\) | \(-CD\) | +933.04 |
| \(-AB\) | \(+AB\) | \(-AB\) | +4,249.24 |
| Empty | \(+AB\) | Empty | +1,091.49 |
| \(+AB\) | \(+AB\) | \(+AB\) | 0 |

For example, if equal-duration shifts consist only of addition or disjoint replacement, with probability \(w\) of addition, the oracle difference is approximately \(-900.56w+933.04(1-w)\). Protecting the correct warm anchor has lower expected loss when \(w>0.50886\), to the displayed precision. This illustrates the effect of regime frequency for the stipulated mixture. Actual policy losses also include the time each model spends serving suboptimal entries. [Conditional excess-risk decomposition](CAPACITY.md)

In the registered delayed runs, growth saved **859.34 nats per seed** against repair on addition. Starting with the 900.56-nat capacity advantage, growth surrendered 44.05 nats by serving suboptimal legal entries, repair surrendered 1.73 nats, and the realized inputs and labels moved the paired difference another 1.10 nats toward growth. All 24 growth runs eventually served both exact terms, after a median of **15.5 blocks**. Under disjoint replacement, growth cost **884.83 nats per seed**. These figures reconcile the full 192 scored blocks with their original issued forecasts. On addition the fixed warm anchor and fixed warm two-term controls both lost to growth, while immediate residual selection saved another 7.74 nats over growth. [All laws and clocks decomposed](PATH_RISK.md) · [Registered policy comparisons](../prototype/results/tables.md)

Commissioning can freeze the wrong magnitude even when it finds the right edge. A warm \(+0.5AB\) prevents the residual from supplying the missing half, because the entire anchor pair is masked. Its best protected forecast costs **220.11 nats** over the additive truth. With a wrong unit anchor on an unrelated edge, that cost rises to **1,833.60 nats**. Under the registered IID warm law, the computed chance of any anchor error is about **0.147%** on the delayed clock and **0.143%** on the prompt clock. Almost all of this probability comes from the half-strength error. The 24 registered warm histories selected the full-strength true pair on both clocks. [Warm-error bounds, witnesses, and seed replay](COMMISSIONING.md)

**An empty anchor gives exactly the single-slot repair path.** All entries remain eligible. Rescoring the arrived warm blocks against empty, with the same original base, row mask, decay and order, reproduces the original score table. The two heads start with equal tables and an empty incumbent. Each due release compares the same two sealed forecasts, updates the same scores and leaves the same winner under the tie rule. Induction over releases and issues gives identical installations and forecast probabilities, including missing blocks and terminal settlements. Protected still pays the warm reread. A native fixture verifies identical paths through six installations at each lag and counts **1,472** or **1,536** extra warm rows reread. [Pathwise executable](check_paths.py)

## What a finite deployment can recover

With the correct anchor and a prescribed true residual on the additive shift, the fresh 64-row test passes with probability **84.478%–84.490%**. Swapping \(+AB\) for \(-CD\) as the only term passes **33.199%** of tests despite exactly zero expected gain. Under the two-block lag, an immediate nomination can first change service two blocks later. If the first nomination needs a changed outcome it must wait at least four blocks from onset to service. A terminal pass can have zero exposure. [Derivation and timing check](GATE.md)

If the same correct candidate is proposed at onset, retried immediately after each rejection, and retained after its first installation, delayed growth costs **13.32 expected nats** above additive truth across the changed window. A single slot choosing between the two real terms costs **900.56**. On disjoint replacement, the corresponding totals are **949.40–949.41** for protected growth and **27.01** for repair. These prescribed schedules isolate the release lag and the effect of retaining an obsolete anchor. The deployed score table must also find and nominate the candidate. [Finite-window formula and score inertia](GATE.md)

A constructed deterministic stream exhibits the harm through the actual decision rules. Every block contains all 64 vectors of six signs with base \(1/2\). Warm labels and the first 36 scored blocks agree perfectly with \(+AB\), then labels reverse for the last 44. Every eligible distinct-pair residual is a fair sign conditional on \(AB\) over the panel. Strict convexity of the logistic normalizer makes any such nonzero offset worse on every complete block, so protected stays at \(+AB\). Repair reaches \(-AB\) eight blocks after reversal under prompt release and ten blocks after reversal under delayed release. From that point every row costs protected exactly one extra nat. The total realized losses of protection over repair were **2,472.81** and **2,326.83 nats** respectively. This fixture exercises the native rule on deterministic labels; the table above integrates the registered stochastic law. [Executable native counterexample](check_paths.py)

## What would demonstrate a genuine two-term gain?

Reconstruct the signed offsets on the actual panel, check whether a single entry can reproduce them, score both single-term ablations, and compare protected with the competing one-slot policy and both fixed warm controls on the *same* settled rows. The known synthetic law additionally permits exact population loss for every legal configuration. On a restricted panel, two active dictionary IDs can cancel, coincide with a single column or increase only the magnitude of one direction. Across each intended Spokane month, **28,600** legal two-term configurations exactly reproduce an empty or single forecast. [Issued-loss decomposition and stronger test](EVIDENCE.md) · [Monthly geometry](../checks/calendar_capacity.md) · [Lead's exposure attribution](../checks/coexistence.md)

The registered gate compares only the current incumbent and nominee. A stronger diagnostic compares the specified two-term forecast with every fixed single entry on fresh labels. On the additive law it passed on **66.19%** of 16,384 independent 64-row windows. A finite bound guarantees **at least 97.21% power over 256 IID rows**. False-qualification claims require a correctly specified joint or sequential predictive null. Within-month hourly calibration alone does not establish one. A probability bank can also benefit from mixing distinct forecasts without exactly representing two additive logit terms. [Assumptions, proof, simulation and ablation counterexample](EVIDENCE.md) · [Bank approximation limits](CAPACITY.md)

The **original Spokane registration has no primary loss contrast**. Both City endpoints returned sub-hourly timestamps in the warm period, violating the registered hourly-source rule. A separately registered supplemental replay marks those warm hours missing. Over its 15,585 settled holdout hours, growth saved 91.187 nats against repair on the delayed clock and lost 552.648 on the prompt clock. Keeping both warm-selected terms fixed beat growing the residual by 85.495 nats on the delayed clock. [Original outcome receipt](../evaluation/registered_outcome.json) · [Supplemental results](../evaluation/RESULTS.md)

Among months actually served by two terms in the supplemental replay, growth beat every single entry by at least \(\log 10\) on four delayed months and zero prompt months. Even on the delayed clock, one fixed single entry chosen in hindsight across all two-term months beat growth by **122.31 nats**. That entry was selected using the outcomes and is a descriptive comparator. [Monthly and pooled all-singles audit](SPOKANE.md) · [Lead's outcome-blind projection](../checks/one_slot_projection.md)

## Reproduce

All seven checkers below passed. The controlled reconstruction matched all 240 paired seed totals and verified 46,080 scored block comparisons. The supplemental public check verified all 48 scored issue hashes and the comparisons on 45 clock-months in which two terms served. The 13 files listed in the native model lock and 21 in the controlled study freeze matched their recorded digests. Run from the project root. [Model lock](../prototype/model_lock.json) · [Study freeze](../prototype/freeze.json)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_capacity.py
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_commissioning.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_gate.py --certify --native
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_paths.py
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_evidence.py --simulate
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_path_risk.py
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_spokane.py
~~~
