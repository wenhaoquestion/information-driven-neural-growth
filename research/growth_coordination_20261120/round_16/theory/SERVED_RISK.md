# How much of the observed loss came from the library restriction?

The delayed shared-parent policy saved **12.20 observed nats per seed** against flat search. Both libraries could represent the exact function throughout. On the states the policies actually served, the difference was **−11.90 nats** after integrating over fresh inputs and labels. On one-overlap and disjoint signals the restriction instead incurred a **900.56-nat disadvantage in attainable risk**. A learner's time away from its own best available function explains why observed differences can be smaller or larger than that number. [Original controlled results](../prototype/results/tables.md) · [Reconstruction from the issue archives](check_served_risk.py)

## Decomposition on the original service paths

For arm \(a\) and issue \(t\), let \(r^*_{at}\) be the minimum population row loss over its actual eligible library at the frozen anchor and current truth. Let \(r_{at}\) be the population row loss of the residual that was served, \(\bar L_{at}\) its expected loss **at the 64 issued input rows** under their true label probabilities, and \(L_{at}\) its observed loss. Write \(\Delta\) for served-parent minus flat, and sum over the scored issues. The identity is

\[
 \sum_t\Delta L_t =
 \sum_t64\Delta r^*_t+
 \sum_t64\Delta(r_t-r^*_t)+
 \sum_t\Delta(\bar L_t-64r_t)+
 \sum_t\Delta(L_t-\bar L_t).
\]

The first term prices the family restriction. The second subtracts the two policies’ losses above their own library optima, including time waiting for feedback, rejected proposals and the particular coefficients installed. The final terms are the input-panel and label deviations. The full-cube expectation holds each state fixed as issued and integrates over independent future inputs under that issue's law. It does not condition the original labels on knowing all future states. The following quantities are nats per seed over the full 192 scored issues. Positive contrasts favor flat. [Population proof](POPULATION.md) · [Conditional label analysis](LABEL_NOISE.md)

| Lag | Changed law | Oracle gap | Served above own optimum | Flat above own optimum | Input deviation | Label deviation | Observed contrast |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2 | Shared | 0 | 37.71 | 49.62 | +0.02 | −0.33 | −12.20 |
| 2 | One overlap | 900.56 | 10.77 | 45.38 | +0.96 | −8.57 | +858.34 |
| 2 | Disjoint | 900.56 | 27.45 | 48.30 | +1.39 | −4.30 | +876.81 |
| 2 | Pair | 0 | 19.02 | 136.27 | −1.06 | +5.30 | −113.01 |
| 2 | Stationary | 0 | 25.24 | 130.86 | −0.19 | +2.51 | −103.31 |
| 1 | Shared | 0 | 26.69 | 33.03 | +0.11 | +0.66 | −5.56 |
| 1 | One overlap | 900.56 | 30.47 | 31.75 | −0.20 | −8.71 | +890.36 |
| 1 | Disjoint | 900.56 | 36.99 | 29.38 | +1.90 | −7.75 | +902.32 |
| 1 | Pair | 0 | 26.84 | 183.54 | +1.10 | −1.00 | −156.60 |
| 1 | Stationary | 0 | 24.68 | 186.68 | −0.19 | +2.96 | −159.23 |

When the truth added a pair, empty was optimal in both triple libraries. Their zero oracle **difference** coexists with a shared representation cost of 900.56 nats per seed against the complete truth. A policy allowed to search pairs achieved 6,325.83 observed nats at lag two, below 7,194.02 for served-parent triples and 7,307.03 for flat triples. On the stationary law, retaining the warm anchor throughout had the lowest attainable population risk and saved 24.36 observed nats over served-parent on the delayed clock. [All controls and both clocks](../prototype/results/tables.md)

## Which residuals accounted for the shared-law difference?

The 160 changed blocks below are averaged over all 24 seeds, including every waiting and no-edit block. Each number in parentheses is expected excess nats from that state on a fresh full-cube block, summed across its service blocks and averaged per seed. A half coefficient refers to the correctly signed coefficient on the true triple. All other nonempty mistakes on these paths were on a different physical triple.

| Clock and policy | Empty | Correct half | Exact | Other triple |
|---|---:|---:|---:|---:|
| Delayed, served parent | 5.125 (28.846) | 5.917 (8.139) | 148.917 (0) | 0.042 (0.296) |
| Delayed, flat | 5.000 (28.142) | 7.042 (9.687) | 146.750 (0) | 1.208 (8.586) |
| Prompt, served parent | 2.583 (14.540) | 5.708 (7.853) | 151.458 (0) | 0.250 (1.776) |
| Prompt, flat | 2.542 (14.306) | 4.750 (6.535) | 151.625 (0) | 1.083 (7.698) |

At lag two, reduced occupancy of other triples accounted for **8.29 of 9.13 nats** of the expected changed-phase saving. At lag one the restricted policy served the exact state slightly *less* often. Its lower loss followed from spending fewer blocks with an unrelated triple. State identity, coefficient error, waiting time and predictive loss answer different questions. [Seed service records](../prototype/results/seed_service.csv)

The checker verifies all five archive hashes and the frozen study hash. It compares the full-cube losses and oracle minima to the independently computed prototype population export, then compares the paired observed and input-conditional totals with the published seed contrasts for both phases and the full period. It also verifies identical seasonal, served-parent and flat probabilities on every intended Seattle issue under either clock. [Independent controlled receipt](../prototype/ledger_verification.json) · [Public issuance receipt](../evaluation/execution_receipt.json)
