# When extending a served pair finds the right triple

Extending the warm pair reduced the 12-feature search from **220 physical triples to 10**, with the same one-residual serving capacity. The restriction preserved the best possible forecast when the new triple contained both coordinates of the pair. It excluded the true triple when just one coordinate overlapped or when the triple was disjoint. With the correct warm coefficient, exclusion costs **0.0879451 expected nat per changed row**, or **900.56 nats** across 160 blocks. [Registered design](../BRIEF.md) · [Population proof for every anchor](POPULATION.md)

All 24 controlled seeds commissioned the correct unit pair under both release clocks. The table gives cumulative **served-parent minus flat** observed loss per seed over all 192 scored blocks. Negative values favor the restricted search. The intervals are paired means ±1.96 seed standard errors. Exact service measures the fraction of changed-phase cases issued on the entire generating function, including seeds and blocks where recovery never occurred. [Issued scores and strong controls](../prototype/results/tables.md) · [Decomposition on the original paths](SERVED_RISK.md)

| New signal | Lag two, observed nats [95% interval] | Lag one, observed nats | Lag two, exact service parent / flat |
|---|---:|---:|---:|
| Triple containing the warm pair | −12.20 [−17.95, −6.46] | −5.56 | 93.07% / 91.72% |
| Triple sharing one coordinate | +858.34 [+832.79, +883.90] | +890.36 | 0% / 93.49% |
| Disjoint triple | +876.81 [+850.52, +903.09] | +902.32 | 0% / 92.27% |
| A second pair | −113.01 [−157.58, −68.45] | −156.60 | 0% / 0% |
| Stationary warm pair | −103.31 [−146.82, −59.79] | −159.23 | 89.51% / 45.99% |

On the primary shared law, both libraries had zero approximation error. Integrating over fresh independent inputs and labels at the states actually served gave a delayed difference of −11.90 nats. Of the −9.13 nats accrued after onset, **−8.29** came from spending less time on unrelated triples. The named-term gate, which received the correct physical tuple in advance but still had to choose a coefficient and pass validation, scored 6,317.95 nats versus 6,318.45 for served-parent. On the added-pair law, the adaptive pair control beat both triple policies. With stationary truth the fixed warm anchor beat both. [Per-state loss accounting](SERVED_RISK.md) · [Predictable and realized loss](LABEL_NOISE.md)

## Capacity when commissioning goes wrong

The warm **physical indices** determine which children can be generated. The frozen signed coefficient also changes every prediction. For an anchor of magnitude \(x\), the gap between the best generated and flat forecasts on any of the three triple laws is

\[
 B(x)\,{\bf1}\{\text{the true triple is absent from the generated library}\},
 \qquad (B(0),B(0.5),B(1))=(0.0724723,0.0765869,0.0879451)
\]

in nats per row. This library contrast cancels any error due to the common frozen anchor. For example, half-strength \(+AB\) generates the true shared child, yet even its best forecast remains **0.021495 nat per row above the truth**. With an empty anchor the served-parent arm has only the base. A ranked warm pair may open a library and flat may add the true triple, but one residual alone cannot supply both the missing pair and the triple. The proof also accounts for a weak predictive pair arising from logistic nonlinearity in the shared law. Its association is too small to justify even the smallest candidate coefficient. All 302,369 legal anchor/residual configurations per law were verified on the 8,192 full input cells. [Derivation, reachable functions and named controls](POPULATION.md)

The absence of observed anchor mistakes across these seeds is consistent with the simulated warm law. On the delayed clock its probability of freezing an empty or incorrect *physical* pair is at most \(2.08\times10^{-8}\). The estimated probability of an incorrect signed entry is about **0.147%**, almost entirely from halving the correct pair. The calculation accounts for all 264 competitors and the actual feedback cut. Seattle commissioned empty under both clocks. [Warm-cut proof and simulation](COMMISSION.md) · [Seattle’s warm scores](../checks/warm_parent.md)

## What a fresh gate can establish

At one open review, a prospectively chosen nominee has at most a **10%** chance of reaching \(\log10\) if the incumbent gives the conditional joint law of the valid labels. Restricting the retrospective search changes its selection error, while both models use the same fresh threshold. With 256 independent labels the 95% simultaneous bound on the historical gain error is 0.21635 nat per row for two selected states among a previously frozen parent’s children, versus 0.26638 across all triples. The first historical window overlaps warm selection and the incumbent there is empty. Accounting for both facts gives 0.13319 for that first search. Later overlapping windows, repeated reviews, informative availability and two directions settling together each require their own assumptions. In a seven-row exact example, reusing the ranking labels gave a false pass on 15.68% of draws. Independent confirmation labels on the same inputs gave 0.77%. [Assumptions, bounds and native check](VALIDATION.md)

The old data can be identical under a shared and a disjoint continuation. Before any changed outcome arrives, a forecaster who already knows these two possibilities still incurs a minimum of about 2.69743 excess nats per 64 rows at equal prior probabilities. A positive-probability native path makes the two candidate triples agree on every search and validation case. The models approve different triples with identical validation gains. Their expected next-block ordering reverses by world, saving 11.4600 nats for the restricted model under shared truth and costing it 11.4600 under disjoint truth. The same positive validation outcomes are possible under stationarity, where both choices increase next-block expected loss. [Indistinguishable-history proof](HIDDEN_LAW.md) · [Constructive paths on both release clocks](COUNTEREXAMPLES.md)

## Search cost and the directional holdout

On the delayed shared law the restricted head scored **1.80 million candidate–row combinations per seed**, versus **37.19 million** for flat. Historical sign multiplications fell from 18.58 million to 0.44 million. The grouped kernel evaluates at most five logistic losses per valid row independently of the number of candidate products. The restricted model searched more often on its own path, so it evaluated **219,413** grouped losses versus **211,093** for flat. On matched opportunities the numbers of shifted losses and review rows agreed, while tracked kernel workspace fell from **90,968 to 27,128 bytes**. The native timing rehearsal measured 81.3 versus 490.4 microseconds per later issue under lag two, including the work actually scheduled in that fixture. [Checked counters, memory scopes and timings](COST.md) · [Registered resource ledger](../prototype/costs.md)

On Seattle’s 2025 holdout, both warm cuts selected empty. Flat could consider 69 triples, but it never found a strict historical improvement on either clock. Both heads issued **identical seasonal probabilities on all 17,516 direction-hours**, including 2,936 missing labels. Their observed difference on 14,580 settled rows and their difference under every completion were exactly zero. With two-month release, the narrower library scored **53,576** history candidate–row combinations versus **14,840,552** for flat. The site measures the cost and consequence of requiring a usable warm parent. Neither clock observed an active public parent from which a child could grow. [Verified public results, missing-label bounds and costs](../evaluation/RESULTS.md) · [Calendar function distinctions](../checks/public_identifiability.md)

The lead’s common-history calculation keeps the incumbent and issue fixed to measure what two libraries nominate. Its restricted candidate can retain a flat incumbent outside the restricted library. Its forward score therefore answers a different question from the complete policy trajectories and their approximation costs above. [Common-history study](../checks/common_history_controlled.md) · [Parent coverage results](../checks/parent_coverage.md)

## Reproduction

All eight checks passed after resumption. The 11 model-lock digests and 21 controlled-study freeze digests matched. Run the checks from the workspace root using the project environment. The controlled and public audits read the released issue archives. Constructed examples use separate fixture inputs. Timing results depend on the recorded environment. [Model lock](../prototype/model_lock.json) · [Study freeze](../prototype/freeze.json) · [Controlled reproduction](../prototype/reproduction.json) · [Public reproduction](../evaluation/reproduction.json) · [Round 15 synthesis](../../round_15/SYNTHESIS.md)

~~~sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_population.py
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_commission.py
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_hidden_law.py
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_validation.py --native
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_counterexamples.py
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_cost.py
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_label_noise.py
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_served_risk.py
~~~
