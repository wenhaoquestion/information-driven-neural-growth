# Which component stumps actually vetoed a direct pair?

On the delayed interaction law, **one of 25** direct-pair proposals that beat both the incumbent and global refit was stopped by a component stump. It was a nuisance pair. All 24 seeds ultimately served the planted interaction. On the delayed main-effect control, the component comparisons stopped **19 of 24** proposals passing the same first two hurdles. These counts concern the decision available on its original history. Removing a hurdle for the whole deployment could change subsequent nominees. [Sealed controlled outcomes](../prototype/results/controlled.json) · [Review-level reconstruction](check_gate_results.py)

## Threshold flow

The unit below is a complete, nonterminal original review in the **direct** arm where the incumbent was global and the nominee was a pair. S0 and S1 are the stumps on the lower- and higher-ID nominated features. A “sole” veto means that removing this one hurdle would have admitted T, with every other hurdle and original issued forecast fixed. Both-veto events require removing both component hurdles to admit T. All component-vetoed decisions retained I.

| Law and lag | Global→pair trials | Beat I | Beat I and R | S0 alone vetoed | S1 alone vetoed | Both vetoed | T first served |
|---|---:|---:|---:|---:|---:|---:|---:|
| Interaction, 2 | 204 | 25 | 25 | 1 | 0 | 0 | 24 |
| Interaction, 1 | 235 | 25 | 25 | 0 | 1 | 0 | 24 |
| Main effect, 2 | 861 | 24 | 24 | 15 | 2 | 2 | 5 |
| Stationary, 2 | 893 | 1 | 1 | 0 | 0 | 0 | 1 |

On the delayed interaction, 144 reviews validated entirely before the change and 24 straddled it. None beat I. The 36 wholly post-change trials supplied all 25 incumbent passes. On seed **92418**, the pair (0,9) nominated at issue 59 earned **3.7106, 3.8595, 0.5168 and 2.8092 nats** over I, R, S0 and S1 respectively. Feature 0's stump blocked the edit. I stayed in service at issue 64. The planted pair (0,1) first served on that path at issue 69. On the prompt interaction, the sole S1 veto came before the change on seed 92423, opening 48 for (5,10). The gain over feature 10's stump was 1.8223 nats, below log 10. The planted pair subsequently served at issue 64. The other 189 pre-change prompt trials included one accepted nuisance pair. [Original event archive definitions](../prototype/STUDY_API.md)

Each delayed arm had 936 openings across 24 seeds, with 912 complete decisions capable of service and 24 final two-stage censored reviews. Each prompt arm had 1,152 openings, 1,128 decisions capable of service and 24 complete terminal reviews. Among the terminal trials the direct arm had 19 global→pair nominees on main effect and 23 on stationary, all censored. The remaining terminal openings had other current topologies or nominees. Neither interaction clock had a terminal global→pair trial. The per-review table excludes these terminal events and all refit-only or stump-opening reviews.

## First attempts and eventual service

“Post-change” here requires an opening at absolute issue 56 or later, so all four validation issues are in the new regime. The first two columns use seeds with an actual service-capable trial of the specified type as denominator. The last two columns use all 24 seeds. With the topology retained at the two-feature cap, a different pair that first enters service prevents the planted pair from subsequently serving.

| Interaction arm | First post-change pair trial accepted, any identity | First post-change planted-pair trial accepted | Ever served planted pair | Ever served another pair |
|---|---:|---:|---:|---:|
| Direct, lag 2 | 12/24 | 24/24 | 24/24 | 0/24 |
| Staged, lag 2 | 23/23 | 23/23 | 23/24 | 0/24 |
| Direct, lag 1 | 1/23 | 22/22 | 22/24 | 2/24 |
| Staged, lag 1 | 24/24 | 23/23 | 23/24 | 1/24 |

Every seed's first direct pair trial **from the beginning of the stream** was rejected in every stratum. Restricting the first attempt by feature identity but allowing pre-change evidence gives a different rate again. The first (0,1) trial passed on 23/24 seeds attempting it on the delayed interaction and 19/22 on the prompt interaction. Every seed with a rejected first (0,1) trial later served it. One prompt direct seed already held (5,6) at issue 48, before the change. Another first served (0,11) at issue 60. Thus the high rate after the correct pair was nominated coexists with missed eventual recovery.

No interaction is planted on either control. All 24 direct seeds attempted a pair on both controls. The first such trial passed on **0/24** on each. Eventual service reached **5/24** on main effect and **1/24** on stationary. Three of the five main-effect pairs included the true marginal feature 0. The stationary pair was (5,11), first served at issue 119 on seed 92412. Staged growth eventually served a pair on **4/24** main-effect seeds and **1/24** stationary seeds.

The theoretical bounds condition on an original nomination and require the issued reference forecast to specify the visible conditional law or satisfy an appropriate one-sided likelihood condition. Across all **2,193** service-capable direct jumps, none had I, R, S0 or S1 agree with the generating A probability on every visible validation row even to $10^{-12}$. Stationarity of the generator at 0.5 still permits a history-dependent bank to issue a different probability. These observed event fractions therefore neither estimate test size under an exact reference nor give a familywise error rate. The 24 interaction seeds are shared across clocks and controls. [Finite guarantee and enumerated power](GATE.md)

## What the gate cost

Counts below cover the scored period and its terminal drain across the original 24 seeds in each stratum. Scan counts are structural candidates evaluated at openings. Shadow role-rows count unserved role references, including roles whose forecast array aliases another role. Distinct shadow score-rows count the additional visible-row binary scoring work after the served probability and array reuse are accounted for. The immediate pair searches all eligible pairs at every opening and has zero on both shadow measures.

| Law and lag | Direct scans | Immediate pair scans | Direct shadow role-rows | Direct distinct shadow score-rows | Direct / immediate pair / shared bank seconds |
|---|---:|---:|---:|---:|---:|
| Interaction, 2 | 15,912 | 61,776 | 393,216 | 277,495 | 4.74 / 15.37 / 3.49 |
| Interaction, 1 | 18,330 | 76,032 | 475,392 | 329,171 | 5.12 / 15.19 / 3.00 |
| Main effect, 2 | 68,640 | 61,776 | 905,088 | 616,243 | 16.54 / 14.87 / 3.47 |
| Stationary, 2 | 71,448 | 61,776 | 931,200 | 627,106 | 15.23 / 12.56 / 3.10 |

On the delayed interaction, the staged arm evaluated 5,413 structural candidates, emitted 352,384 shadow role-rows and scored 235,964 distinct shadow rows. The direct arm's early accepted pairs curtailed expensive search. On stationary and main effect it repeatedly searched both stumps and pairs while still global, so it evaluated more structural candidates than the immediate pair. Times are sums of measured per-arm issue, ordinary release and terminal release calls on the recorded workers. Add the bank column once for a standalone arm. Each stratum had 392,527,872 scored bank expert-row forecasts. [Original timing and work receipt](../prototype/results/runtime.json)

The checker verified the frozen controlled manifest, four NPZ and four event archives, and the hashes of every array it consumed. It repriced original role probabilities against released A, recovered every cumulative role loss and gain for all 7,920 staged and direct reviews with **zero floating-point discrepancy**, and matched effective state IDs and issue forecast hashes at every service-capable closure. Run `.venv/bin/python -B research/growth_coordination_20261120/round_24/theory/check_gate_results.py` from the repository root. [Checker](check_gate_results.py)
