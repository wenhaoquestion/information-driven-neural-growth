# When does post-deployment growth pay?

**Decision, November 20, 2026.** Take the model that retains its adaptive parent at each new split into the next research comparison. Keep online updating with fixed routing as the deployment default for a trained tree. For the new I-94 task, plain online logistic regression (FTRL) was the lowest-loss model tested. The evidence for adding capacity comes from persistent, representable interactions in controlled streams. Across the three historical deployments, hard growth tied frozen routing once and lost twice. [Decision record](STATUS.md) · [City results](../continuation_20261120/application/shared_offset/README.md)

## The practical test

At the start of an observed hour, predict whether at least 4,000 vehicles will pass westbound I-94 station 301. The replay assumed the previous hour's volume was available and marked it missing after gaps. The team fixed the threshold, features, deployment date, 45 routing predicates and 32-leaf cap before downloading the records. Models shared one online FTRL trajectory. After 17,491 warm-up hours, the frozen copy kept all six learned leaves and continued updating their calibration. Every forecast preceded its label. [Protocol and source](evaluation/PROTOCOL.md) · [UCI dataset](https://archive.ics.uci.edu/dataset/492/metro%2Binterstate%2Btraffic%2Bvolume)

| Model on 23,084 scored hours | Cumulative log loss (nats) | Mean per hour |
|---|---:|---:|
| FTRL | 1,867.5741 | 0.080903 |
| Frozen routing, live calibration | 1,873.4840 | 0.081159 |
| Local parent/child mixture at new splits | 1,874.1772 | 0.081189 |
| Hard growth | 1,883.9452 | 0.081613 |

One leaf opened an evening split at 20:00 on April 4, 2016. Its evidence reached 10.680 nats against a 10.674 threshold. Hard growth increased future cumulative loss by **10.4612 nats** relative to freezing. With a retained parent, the increase was **0.6931 nats** and the final child weight was 0.000029. With only one new split, local mixing and a deployment-wide equal-prior mixture of hard and frozen paths issue the same forecasts. This one station and operating threshold give an exact historical contrast. The physical onset or cause of a traffic change is unknown. [Primary results](evaluation/results.json) · [Local gate results](checks/transfer_results.json)

**Independent check.** The lead replay loaded the archive directly, reimplemented FTRL, found the first eligible crossing using prefix likelihood matrices, and scored from differences in Bayesian log marginals. All six split dates and features matched. All three primary arm totals and the global mixture agreed within 10⁻⁷ nats. The local transfer separately checked its prefix identity using the actual reversible prototype. [Traffic replay](checks/replay_traffic.py) · [Prototype replay](checks/transfer_gates.py)

## Detection, persistence and cost

Before the first new split, the growing and frozen models issue identical forecasts. On a later visit with true success probability $p$ and forecasts $q_f,q_g$, the expected saving from growth is $D(p\Vert q_f)-D(p\Vert q_g)$ in nats, where $D$ is Bernoulli relative entropy. Growth improves expected deployment loss when those expected savings sum to a positive amount over the remaining visits. A split certifies evidence accumulated through its triggering label. The tree-wide 5% false-promotion bound assumes a fixed true common offset on each null leaf and allows its incoming forecast to vary predictably. Future loss and operating cost require separate measurements. [Growth test](../continuation_20261120/application/shared_offset/THEORY.md)

**Why a mature leaf can take so long.** Suppose a fair gate has accumulated $W$ independent pre-change visits at success probability 0.5. Afterward the two sides have persistent probabilities $0.5-d$ and $0.5+d$, with the incoming forecast fixed at 0.5. The candidate children must overcome their likelihood losses on the old regime. For the implemented grid and allowance the critical value is $d_*=0.120603$. Above it, conditional on reaching the change unsplit and with room to grow, delay divided by $W$ converges in probability to $d_*/(d-d_*)$. Below it, even an informative gate can be missed indefinitely with probability approaching one as $W$ increases. For offsets ±1 the ratio is **1.092**. Across 96 fresh paths the median delay rose from 306 visits after 256 warm-up visits to 8,645.5 after 8,192. With an already informative fixed baseline, a separate case predicted a delay of 1.044 times warm-up length and gave 1.049 in a 16,384-visit warm-up replay. A city leaf has a changing fitted baseline and an irregular visit rate. [Derivation and critical case](theory/DELAY.md) · [Delay checks](theory/check_delay.json) · [Original 40-seed reconstruction](checks/rebuild_shift.py)

| Controlled deployment, 40 paired paths each | Post-warm-up splits | Hard minus frozen, nats/visit | Parent/child mixture minus frozen |
|---|---:|---:|---:|
| Lasting interaction for 2,400 visits | 40/40 | −0.095378 | −0.095089 |
| Same interaction for 512 visits, then removed | 38/40 | +0.003101 | +0.000274 |
| No interaction | 0/40 | 0 | 0 |

All 38 gates that favored the child at removal returned to at least half weight on the parent, with a median of 235 further visits. During the 1,888 recovery visits the mixture still lost 0.00978 nats/visit against freezing. The full-horizon result includes both the initial benefit and that recovery cost. The 40 seeds replicate the specified generator. A single historical stream does not provide 23,084 independent replications of the decision to grow. [Matched experiments and paired intervals](reversible/README.md) · [Evaluation review](PROTOCOL_REVIEW.md)

**What the candidate guarantees.** After each promotion, issue the probability $w p_{parent}+(1-w)p_{child}$, starting at equal weights. Update both experts and their weights by the likelihood each assigned to the observed label. The child forecast includes any descendant mixtures. From gate birth, cumulative loss is within $\ln 2$ nats of the better of those two live trajectories on every prefix. A fixed pruning of the realized tree can cost one such term per exposed decision. Existing gates carried across a scoring boundary instead pay the negative log of their weight on the chosen option at that boundary. Switching comparators can incur larger suffix losses. Recursive predictive weighting has classical antecedents in context-tree weighting. [Proof and comparator](reversible/theory.md) · [Willems, Shtarkov and Tjalkens](https://doi.org/10.1109/18.382012)

**Resource trade.** On I-94, growth processed 1,038,780 candidate-side updates after deployment, versus zero when frozen. The local mixture used the same search, plus 6,620 parent forecasts and updates and 48 bytes of additional persistent numeric payload for the gate. Both growing versions still held seven leaves. Freezing can save more memory than the benchmark copy realizes because it retains dormant search arrays. These counters exclude Python object overhead and cannot value a forecast improvement in operating dollars. [Cost audit](COSTS.md) · [Traffic cost counters](evaluation/results.json)

**Next decision.** Test the retained-parent model against FTRL, frozen routing, and the single global hard/frozen mixture on prospectively chosen deployments. Evidence for local weighting specifically requires multiple new splits with different subsequent performance. Use paired full-deployment loss and search/parent-update cost to decide whether to promote it. Hard growth has earned a role as the mechanism control.

## Reproduce the lead checks

Run these commands from the project root. The traffic replay reads the archived source and compares its independently reconstructed events and losses with the specialist's saved results.

```sh
work=research/growth_coordination_20261120
.venv/bin/python -B "$work/checks/rebuild_shift.py"
.venv/bin/python -B "$work/checks/replay_traffic.py"
.venv/bin/python -B "$work/checks/transfer_gates.py"
```
