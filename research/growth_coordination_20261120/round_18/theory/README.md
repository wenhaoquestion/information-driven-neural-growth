# Round 18 theory and verification

**Warm-start growth improved issued log loss against the fixed warm fitted reference on both registered delayed comparisons.** On the replacement law the primary wrapper saved **664.36 nats per seed** over 12,288 cases, with a paired 95% interval of **629.60–699.13 nats saved** and savings on all 24 seeds. At Thomas Street it saved **2.283 nats over 11,662 direction-hours**. The unrestricted proposal saved 3.745 nats there, the quarter calendar saved 23.388 nats against the same reference, and the protected and reference shift schedules covered the same number of busy shifts. The public holdout had complete eventual outcomes and eight monthly issues. Missing-outcome behavior was tested by enumeration. [Registered design](../BRIEF.md) · [Controlled per-seed comparisons](../prototype/results/seed_contrasts.csv) · [Public results](../evaluation/RESULTS.md)

## The exact commitment

For each issued row, charge the larger of the reference-relative losses on its two possible outcomes. Let \(E\) be the sum of charges on outstanding issues and \(\kappa_j\) the net gain on valid rows of settled panel \(j\), minus the original charges for its permanently missing rows. On the unrestricted binary completion space, the **largest possible excess loss on issued forecasts** at that point is

\[
 U=E-\sum_{\rm settled}\kappa_j.
\]

The original outcomes realizing every outstanding or missing row's maximum also realize their sum. Under reinvestment this equals \(B-(C-E)\), where \(C-E\) is free capital. Each new issue reserves at most half of free capital. A release changes free capital by its returned reservation plus its net pessimistic gain. Their sum is nonnegative, even if the whole panel is permanently missing. Hence \(U\le B\) throughout. For no reinvestment subtract discarded positive panel gains from the expression \(B-(C-E)\). These results hold for every realized history, including histories in which earlier releases change later model choices. The proof requires neither correct forecast probabilities nor independent labels. [Proof, partial releases and missingness](INVARIANT.md)

The controlled check reconstructed **23,592,960 row prefixes** from the original emitted probabilities on all five laws, both clocks and four protected policies. The smallest remaining margin above worst-case loss was **0.053431 nat** at the small budget and **0.279755 nat** at the primary budget. On the public primary the worst feasible gain was **−37.200 nats** on each clock, within the 74.4-nat allowance. The finite mask/label enumeration separately traced the guarantee under overlapping and permanently missing outcomes. Mathematical identities use exact arithmetic. The archive audits give their numerical tolerances and check the tightest margins independently. [Controlled audit](CONTROLLED.md) · [Public audit](PUBLIC.md) · [Binary64 issue-price checks](ROUNDING.md)

## What the constraint costs

* **When the proposal is useful.** On delayed replacement, the protected path served 90.15% of the proposal's available displacement on materially divergent panels. Discarding positive net gains reduced that fraction to 6.75%. Conditional on the original cases, the best panel-specific mixture of the two issued predictors could have saved 721.98 expected nats per seed. The primary wrapper saved 674.21. Its spending cap accounted for 45.55 of the 47.77 nats left and taking the largest affordable exposure accounted for 2.21. [Original-issue oracle decomposition](UTILITY_PATHS.md)
* **When funds are depleted.** In a 64-row fixture, ten adverse or completely missing panels reduced exposure from 4.938% to 0.004883%. Restoring the original exposure required 18 successive favorable panels at lag one or 30 at lag two. A separate IID example gives positive probability of exposure converging to zero even with a correct proposal. A larger budget or reinvestment can increase both the realized gains and the losses on particular sequences. [Exposure bounds and counterexamples](EXPOSURE.md)
* **When the proposal is wrong or obsolete.** If the reference is conditionally correct, every different forecast increases expected marginal log loss. On the late phase after a 16-block pulse, the primary wrapper lost 2.96 expected nats against the reference. On an observed prefix or a new site, the deterministic certificate alone establishes neither improved accuracy nor better shift coverage. An arbitrarily small positive budget can change which tied shift is chosen. [Expected-risk proof and fixed-slot example](UTILITY.md) · [Full schedule analysis](../checks/shift_breakpoints.md)

## Two-expert comparison

The equal-prior Bayesian mixture pays for the reference and the unblended adaptive proposal. With frozen simultaneous issuance, summed valid log likelihoods divided by the predeclared row cap \(M\), and one lane per unit of delay \(d\), its valid-row regret is at most **\(dM\log2\)** against the better original expert. On the delayed controlled streams this is 88.72 nats, versus the primary wrapper's 3.2-nat lifetime allowance against the reference over all completions. A panel of correlated rows can require the factor \(M\). Feedback lag can require the factor \(d\). Retrospectively assigning outcomes to permanently missing rows leaves the issued lane weights based on different evidence and can violate the valid-row bound. [Proof, sharpness and counterexamples](MIXTURE.md) · [Original mixture and costs](MIXTURE_PATHS.md)

The protected implementation also keeps both predictors and pays for charging all intended rows before validity is known. On the public delayed path the standalone primary issue cost, including one calendar, was 81.527 microseconds per direction-hour in the reported run. This timing includes commissioning on the first scored call. [Public cost report](../evaluation/RESULTS.md) · [Controlled runtime and numerical environment](../prototype/results/runtime.json)

## Reproduction

From the workspace root, run the nine independent checkers using the project Python. The finite examples use fixed designs or deterministic enumeration. The archive checks authenticate original issued files and run without redeploying a predictor. The oracle checker writes its 200 aggregate rows to standard output. [Saved aggregate results](utility_paths.csv)

~~~sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
theory_dir=research/growth_coordination_20261120/round_18/theory
for part in invariant exposure mixture population controlled public mix_paths
do
    .venv/bin/python -B "$theory_dir/check_$part.py" || exit 1
done
.venv/bin/python -B "$theory_dir/check_rounding.py" --native
.venv/bin/python -B "$theory_dir/check_utility_paths.py" | diff "$theory_dir/utility_paths.csv" -
~~~
