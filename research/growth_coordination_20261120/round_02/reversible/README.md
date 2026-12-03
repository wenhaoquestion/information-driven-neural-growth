# When two branches disagree about growth

**Recommendation for the research lead.** Advance local weighting to a prospective comparison on deployments where at least two trained routes can open new splits. On the controlled stream where one interaction lasted and the other disappeared, local weighting saved **9.359 cumulative nats** against one global hard/frozen weight over 4,800 forecasts. It won on all 40 seeds. When both interactions lasted or both disappeared, global weighting won on every seed by about 0.693 nats. Keep both policies in the comparison. The observed frequency of discordant evidence on real deployments will determine which trade-off matters.

## Paired results

Each entry for an arm is its mean **cumulative** pre-update log loss in nats. The intervals use the 40 paired seed differences (mean ± 1.96 standard errors). The three conditions share all covariates and uniforms and have identical outcomes through scored visit 1,024. [Protocol written before scoring](PROTOCOL.md) · [All scores and event histories](results.json)

| Interaction after visit 1,024 | Hard | Frozen | Local | Global | Local − global [95% interval] | Difference per visit | Local wins / ties / losses |
|---|---:|---:|---:|---:|---:|---:|---:|
| One persists, one disappears | 3,098.205 | 3,327.107 | 3,089.540 | 3,098.899 | −9.359 [−9.500, −9.218] | −0.001950 | 40 / 0 / 0 |
| Both persist | 2,847.225 | 3,327.107 | 2,848.611 | 2,847.918 | +0.693147 [+0.693147, +0.693147] | +0.0001444 | 0 / 0 / 40 |
| Both disappear | 3,347.226 | 3,327.107 | 3,328.493 | 3,327.800 | +0.693052 [+0.693044, +0.693059] | +0.0001444 | 0 / 0 / 40 |

Across the common first 1,024 visits, local weighting cost 0.693142 nats more than global. During the remaining 3,776 it saved 10.052063 nats in the mixed condition. The corresponding remaining-window differences were +0.000005 nats when both interactions persisted and −0.000091 when both disappeared. The latter control briefly favored local weighting during recovery as evidence accumulated at different speeds on its two routes. All seeds had the same final preference within each condition. [Window-level losses and intervals](results.json)

![Mean cumulative local-minus-global loss. The one-persistent-route curve falls to minus 9.36 nats. Both homogeneous controls end close to plus 0.693 nats.](prefix_losses.png)

## What the two models learned

The existing tree learned its root on bit A on warm-up observation 32. At the cut after 288 observations, it had two leaves. The deployment streams introduced a B interaction on each route, moving conditional risk from 0.5 to 0.269 or 0.731. The mixed stream subsequently returned one route to risk 0.5. The persistent route alternated between A = 0 and A = 1 across seeds. Hard and frozen use the original five-offset calibrator, and frozen keeps updating it. Local gates use the round-one implementation and open only at new splits. The global mixture starts at deployment with equal weights on the entire hard and frozen trajectories. [Scorer](run.py) · [Local rule](../../reversible/reversible.py)

Every stream had **two post-cut promotions, on two distinct deployment leaves, with zero nested promotions**. Each selected B. Across the 80 distinct seed/route openings, the median delay was 430 deployment visits (242–733), or 219.5 visits to the affected route (114–351). Each delay includes the opening label. All openings preceded signal withdrawal, so each seed's split history was identical in all three conditions. Once A and B have both been used, both are constant within the resulting leaf.

In the mixed condition, cumulative **hard minus frozen** loss averaged **−238.953 nats** on the persistent route and **+10.052 nats** on the transient route. These signs held on every seed. The first route's evidence gave the global mixture essentially all its endpoint weight on hard growth. The local gates could retain the hard gain on one route while returning weight to the adaptive parent on the other. The route table includes both signed losses and their negatives (hard-over-frozen log-likelihood gains), all four arm totals, opening times and topology counts for **all 120 seed/condition records**. [Per-seed route table](routes.csv)

## Why the sign follows the route evidence

For a deployment prefix, let $H_i$ and $F_i$ be the joint outcome likelihoods under hard and frozen forecasts restricted to original route $i$. On each route the two forecasts coincide through its promotion. Hence an equal prior launched locally on its next visit gives the same local joint as an equal prior from deployment. The two independent gates and the single shared gate give

$$
Q_{\rm local}=\tfrac14(H_0+F_0)(H_1+F_1),\qquad
Q_{\rm global}=\tfrac12(H_0H_1+F_0F_1).
$$

Subtracting gives $Q_{\rm local}-Q_{\rm global}=-(H_0-F_0)(H_1-F_1)/4$. Opposite hard/frozen preferences favor local weighting, matching preferences favor global, and a tie on either route makes the cumulative losses equal. The local prior assigns a quarter to each of the two policies in the global mixture. This bounds local minus global above by ln 2 on every prefix in this two-route design. Both homogeneous controls approached that allowance. With nested promotions, the recursive branch likelihood must account for any additional gate decisions. [Round-one recursive proof](../../reversible/theory.md)

The online scorer checked both identities at every prefix and matched the local learner's hard component to a separately updated hard tree. An independent implementation regenerated the draws, located each eligible crossing from Bernoulli counts, reconstructed the offset likelihoods and compared all four issued loss paths. Across 576,120 prefixes per arm including the empty prefixes, the largest loss discrepancy was **1.03 × 10⁻¹⁰ nats**. It also checked route-level signed losses, split addresses, node IDs, opening times, eligibility ages, evidence values and thresholds. [Independent verifier](verify.py) · [Verification receipt](verification.json)

## Extra work and scope

When the global implementation shares coincident hard/frozen states, both mixtures average **9,152.775** calibrator forecast/update pairs and **4,352.775** gate forecast/update pairs per 4,800 rows. This adds 4,352.775 calibrator pairs to hard growth. Both mixtures perform the same 9,600 candidate-side updates as hard growth. Local weighting holds two gate odds instead of one, for **8 additional numeric bytes** over shared global at the final four-leaf width (2,096 versus 2,088 counted bytes). A global implementation carrying two full trees uses 9,600 calibrator pairs, 4,800 gate pairs and 3,016 counted bytes. These are logical operations and numeric payloads. They exclude object overhead and do not measure latency. [Detailed costs](costs.md) · [Machine-readable counts](cost_results.json)

The experiment deliberately constructs two balanced deployment routes, uses an exactly representable B interaction and fixes one withdrawal time. It isolates independent weighting across disjoint routes. Deeper gates can add calibrator updates at several ancestors on one prediction. A single new promotion makes the two mixtures coincide. The stream design and the realized route preferences support a mechanism test. Deployment prevalence and real-world benefit require separate evidence.

## Reproduce

From the project root, use the project Python environment with NumPy and Matplotlib. The scorer records the protocol and model source hashes. The independent verifier replays every scored forecast. The exhibit script exports the full route table and the figure.

```sh
work=research/growth_coordination_20261120/round_02/reversible
.venv/bin/python -B "$work/run.py"
.venv/bin/python -B "$work/verify.py"
.venv/bin/python -B "$work/cost.py"
.venv/bin/python -B "$work/exhibits.py"
```
