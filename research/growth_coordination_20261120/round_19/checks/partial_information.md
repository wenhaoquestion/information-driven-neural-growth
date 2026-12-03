# How much does a single measured direction tell us about directional preference?

At Elliott Bay, one pedestrian direction was measured in **5,642 of 26,298 scored hours** in 2023–25. Under the delayed quarter-calendar model, those readings carry 9.180 units of potential Fisher information about a common direction-logit offset. The same hours would carry 49.574 if both directions had been observed. Thus one measured direction retains **18.52%** of the possible information on the partial hours. Their contribution would raise complete-case information from 160.435 to 169.616, recovering **12.74%** of the gap to full measurement across all hours. The registered trees trained on complete pairs. These figures describe the fixed original calendar and masks. [Public evaluation protocol](../evaluation/PROTOCOL.md)

## Which information remains in a measured bit?

Condition on an hour's original forecast and history. Let d be the probability of discordance and s the probability of north-only given discordance. A scalar offset b changes s to logistic(logit(s)+b) while holding the quiet, both-busy and total discordant masses fixed. Evaluate at b=0. The four possible scores (derivatives of log probability) in state order quiet, north-only, south-only, both-busy are 0, 1−s, −s, 0. They have mean zero. Their second moment is the complete-pair Fisher information **k = d·s·(1−s)**.

The marginal busy probabilities are mᴺ = q₁₁ + ds and mˢ = q₁₁ + d(1−s). Their derivatives with respect to b are +k and −k. If only direction j is measured, the observed experiment is Bernoulli with information **k²/[mⱼ(1−mⱼ)]**. Marginalizing the unobserved direction gives this likelihood directly. The measured bit can support an offset in either direction. When neither bit is measured, the contribution is zero under the fixed-mask assumption. The formula also holds at any finite b if s and the marginals are evaluated there.

For a proof of the bound, let a be the chance that direction j is busy given discordance, either s or 1−s. When d<1 let t = q₁₁/(1−d), its busy probability on concordant hours. The variance decomposition for the measured bit is

**mⱼ(1−mⱼ) = k + (1−d)t(1−t) + d(1−d)(a−t)².**

The retention ratio k/[mⱼ(1−mⱼ)] is therefore at most one. With all four probabilities positive it lies strictly between zero and one. If k>0, equality is possible precisely when d=1, because a is interior and the two extra terms cannot both vanish at d<1. When d=1, a single bit identifies the discordant direction. If d=0 or s is an endpoint on the boundary, k=0, and neither a complete pair nor a single bit supplies local information under the fixed-mass offset family; the retention ratio is then undefined. At deterministic marginals interpret the underlying experiment directly, avoiding division by zero. For an interior limiting example take s=t=1/2. Both marginals equal 1/2 and the ratio equals d, approaching zero for rare discordance or one for almost certain discordance.

## Amount by year and observation mask

“Both” and “north only” below describe **measurement availability** regardless of whether the measured pedestrian count crossed the threshold. “Full” is the sum of k had every intended pair been observed. “Complete” counts it only for the actual complete pairs. “Extra” sums the relevant marginal information over the singly measured hours. “Remaining” is full minus complete minus extra. Information is on the common logit-offset scale. Counts are identical under the two clocks.

| Year | Both measured | North measured only | South measured only | Neither measured |
|---|---:|---:|---:|---:|
| 2023 | 3,203 | 4,412 | 1 | 1,142 |
| 2024 | 5,942 | 1,226 | 3 | 1,611 |
| 2025 | 8,737 | 0 | 0 | 21 |
| Total | 17,882 | 5,638 | 4 | 2,774 |

| Release | Year | Full | Complete | Extra from one measured direction | Remaining |
|---|---|---:|---:|---:|---:|
| Delayed | 2023 | 66.645 | 25.692 | 5.594 | 35.359 |
| Delayed | 2024 | 85.346 | 54.437 | 3.586 | 27.322 |
| Delayed | 2025 | 80.512 | 80.306 | 0 | 0.206 |
| **Delayed** | **Total** | **232.503** | **160.435** | **9.180** | **62.887** |
| Prompt | 2023 | 72.422 | 28.316 | 5.774 | 38.332 |
| Prompt | 2024 | 84.758 | 54.004 | 3.564 | 27.190 |
| Prompt | 2025 | 79.453 | 79.251 | 0 | 0.201 |
| **Prompt** | **Total** | **236.632** | **161.571** | **9.339** | **65.723** |

On the delayed clock, the potential single-direction contribution was 9.17817 on north-only measurements and 0.00209 on south-only measurements. Fully missing hours account for 22.494 of the remaining gap, with 40.394 attributable to the unknown counterpart on partial hours. On the prompt clock the two single-direction contributions were 9.33675 and 0.00175. Combined, they recover 12.44% of the complete-case gap. All eight years, both clocks and every mask, including zero-count groups, are available in the [year-by-mask CSV](partial_information.csv).

## Interpretation and verification

These are expected squared scores under the **fitted** four-state distribution with the observed mask treated as fixed. Summation corresponds to information for a shared scalar offset under independent conditional observations, or correctly specified sequential conditional likelihoods with score increments of conditional mean zero. If count availability depends on the unobserved outcomes after conditioning on forecast history, the mask can itself be informative and the state probabilities within a mask may differ. The archive establishes the measurement pattern. It cannot identify the missing counts, calibration within incomplete pairs or gains from a different training policy. Each full-pair comparison keeps the original complete-case-trained q fixed even for the hypothetical better measurement.

The script verified the original Elliott Bay source and ordered sample hashes, reconstructed all 96 chronological monthly **no-edit quarter-calendar** issues per clock, and updated only from complete pairs on the due t−2 or t−1 release. Every monthly mask count agreed with the verified source coverage. It also enumerated the four state scores and collapsed them by the observed north or south bit. The resulting squared-score expectation agreed with each analytic formula on all 140,224 clock-hours, including warm history. All 560,896 reconstructed state probabilities matched the completed, receipt-verified original base forecast ledger with a maximum absolute difference of zero. The CSV reports both individual marginal information sums even in strata where only one was available. A missing ratio denotes a zero denominator. [Pinned source verification](../evaluation/source/source_verification.json) · [Calendar implementation](../evaluation/joint_calendar.py)

From the repository root run `.venv/bin/python research/growth_coordination_20261120/round_19/checks/partial_information.py --check-panels` to reproduce the tables and archived-probability comparison. [Code](partial_information.py) · [Scored totals and verification hashes](partial_information.json)
