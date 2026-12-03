# Controlled prefix audit from the probabilities sent

Across **960 controlled paths**, every partial issue and settlement stayed within the allowance, including the terminal drain. The tightest remaining margin was **0.053431165139 nat**, for the small budget on the persistent law under prompt release, seed 91807, global issue 215. The primary budget's tightest margin was **0.279754937736 nat** on that same issue. Both values use the worst completion of the outstanding rows. On replacement under two-block release, the primary wrapper delivered **90.15%** of the proposal's probability displacement on materially divergent panels. Discarding positive net gains reduced that share to **6.75%**. [Final release receipt](../prototype/results/runtime.json) · [Original archive hashes](../prototype/results/controlled.json)

## Margins and material exposure

Each entry gives the **minimum remaining loss margin in nats / effective exposure in percent**. The minimum is over all 24 seeds and every original row prefix for that law, clock and wrapper. The exposure ratio pools material issues across those seeds. Budgets are per stream.

| Law | Delay | Small, B=.64 | Primary, B=3.2 | Large, B=12.8 | No reinvestment, B=3.2 |
|---|---:|---:|---:|---:|---:|
| Replace | 2 | .146 / 84.2 | .725 / 90.2 | 2.855 / 95.2 | .725 / 6.7 |
| Replace | 1 | .160 / 90.9 | .786 / 94.8 | 2.945 / 97.8 | .841 / 9.6 |
| Persist | 2 | .160 / 12.7 | .761 / 37.2 | 1.987 / 76.5 | .800 / 14.2 |
| Persist | 1 | .053 / 31.7 | .280 / 64.5 | 2.619 / 92.3 | 1.208 / 17.3 |
| Reverse | 2 | .099 / 85.5 | .494 / 90.9 | 1.952 / 95.2 | .494 / 3.7 |
| Reverse | 1 | .227 / 92.5 | 1.129 / 95.7 | 4.976 / 98.1 | 1.138 / 5.6 |
| Pulse | 2 | .146 / 22.5 | .559 / 48.6 | 2.855 / 74.0 | .725 / 10.2 |
| Pulse | 1 | .160 / 48.8 | .786 / 72.4 | 2.489 / 89.5 | .841 / 11.9 |
| Weak emergence | 2 | .154 / 29.9 | .755 / 47.8 | 2.553 / 65.0 | .800 / 4.7 |
| Weak emergence | 1 | .253 / 43.6 | 1.011 / 57.0 | 2.334 / 69.5 | 1.403 / 5.1 |

The four wrappers faced the same **33,566 material panels** across all five laws and both clocks. With no reinvestment, 7,487 of those panels started with at most one-quarter of their original budget in free capital. On that subset the wrapper served 3.61% of available proposal displacement. Its smallest free balance after reserving an issue was 0.010189 nat, while its smallest true remaining loss margin across the full study was 0.493739 nat. Discarded gains explain why the two minima need not coincide.

| Wrapper | Full exposure on material panels | Effective exposure, all material | Material panels starting depleted | Effective exposure, depleted |
|---|---:|---:|---:|---:|
| Small | 16,193 | 74.61% | 13 | 2.05% |
| Primary | 20,696 | 82.85% | 8 | 15.91% |
| Large | 24,614 | 90.13% | 0 | — |
| No reinvestment | 387 | 6.19% | 7,487 | 3.61% |

No material issue in the 960 paths had $\lambda\le10^{-6}$. An exposure can still be too small to convey much of a proposal. These descriptive counts reuse the same underlying streams across budgets, clocks and laws.

## Original-probability reconstruction

This audit uses binary excess log loss of the protected **emitted** probability $m$ against the reference $r$. For each original row it computes $\ell_0=\log[(1-r)/(1-m)]$, $\ell_1=\log(r/m)$ and $w^{\rm sent}=\max(\ell_0,\ell_1)$. On an issue prefix, prior settled rows contribute their observed excess losses, all outstanding rows contribute their adverse binary losses, and rows of the new panel enter in original order. On a release prefix, each resolved row replaces its former $w^{\rm sent}$ by $\ell_y$. Thus issuance can only raise this maximum excess loss and settlement can only lower it. Every simulated controlled row is valid. The permanently missing-row case has a separate finite check. [Prefix identity and missingness](INVARIANT.md) · [Study archive schema](../prototype/STUDY_API.md) · [Independent checker](check_controlled.py)

The checker uses the study's prescribed materiality threshold, $\max_i|p_i-r_i|>10^{-10}$, for the unblended proposal $p$. Across material panels its **effective exposure** is the ratio $\sum|m-r|/\sum|p-r|$ of probability displacement actually served to that available. It gives larger disagreements proportionately more weight. An issue is classified as depleted if its free capital *before reserving that issue* is at most one-quarter of its stream's initial allowance. This can reflect outstanding liabilities as well as past settled losses. Both definitions were set before reading the results.

At each issue and release the audit independently reconstructs capital, charges, outstanding liabilities, free capital and discarded positive net gains. It compares these sums with the original event receipts. Under no reinvestment the sharp remaining margin $B-U$ also includes accumulated discarded gains. All four wrappers can have a small numerical difference between quoted liability and liability computed from the emitted binary64 probabilities. The check includes this difference on the still-open rows and uses a stream-wide absolute comparison tolerance of $3\times10^{-10}$ nat.

The independent small fixture uses three two-row panels and explicitly enumerates all unsettled binary label assignments at each issue under both release delays and both capital rules. Run `.venv/bin/python -B research/growth_coordination_20261120/round_18/theory/check_controlled.py --fixture-only` to run this check separately.

The case and event archives for all five laws matched their recorded SHA-256 digests, and the study manifest matched the final runtime receipt. From the scored originals, the audit checked **23,592,960** row-prefix allowances: 24 seeds × 5 laws × 2 clocks × 4 wrappers × 192 issues × 64 rows × 2 operations. Warm issues had zero disagreement and zero reservation. For each wrapper the checker independently recomputed the tightest issue with 45-digit logarithms applied to exact binary64 input values. The large-budget and no-reinvestment minima were 1.952158760298 and 0.493738599777 nats respectively, both on the reversal law, delay two, seed 91821, global issue 61. The largest positive binary64 difference between a recomputed row price and the stored quoted charge was $2.22\times10^{-16}$ nat. This is a floating-point comparison. The directly checked margins were much larger.

Run `.venv/bin/python -B research/growth_coordination_20261120/round_18/theory/check_controlled.py` to reproduce the complete audit. It reads only the finalized controlled outputs and performs no model fits or updates.

