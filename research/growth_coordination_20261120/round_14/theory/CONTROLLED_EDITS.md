# What each mutable-two review actually tested

## Three gains on the same fresh comparison

At an issued nomination, let \(S,T\) be the native incumbent and challenger states. On the law \(g\) governing that block, write \(R_g(S)\) for the expected row loss over all independent signs, the exogenous offset and the Bernoulli label. The full-cube gain is \(64[R_g(S)-R_g(T)]\). It answers whether switching from this particular incumbent to this particular challenger improves the issuing regime in expectation. The sign does not establish that the candidate is the risk-minimizing legal state. [Fixed-law edit derivation](EDITS.md)

On the 64 specific input rows that were issued, let \(\theta_i\) be the generator's true probability and \(p_i,a_i\) the sealed incumbent and challenger probabilities. The panel's expected gain, conditional on its inputs, and the recorded gain after observing the labels are

\[
 G_X=\sum_i \theta_i\log(a_i/p_i)+(1-\theta_i)\log[(1-a_i)/(1-p_i)],\qquad
 G_Y=\sum_i Y_i\log(a_i/p_i)+(1-Y_i)\log[(1-a_i)/(1-p_i)] .
\]

Positive gain favors the challenger in all three calculations. The gate uses only \(G_Y\ge\log 10\) and the valid-count condition. Feedback at the end of the horizon can qualify a review without installing it. An installation is dated by its first effective issue; the law on that issue determines whether its original edit still has positive population gain. That comparison holds the two states fixed and addresses only the first service, without attributing future labels or downstream decisions to this edit.

The audit checks the sealed freeze and each original NPZ hash. It retains the native full-dictionary IDs, independently relabels each seed's hidden pairs and computes population risks using the full-cube reduction. It reconstructs both fresh probabilities from each nominated ID tuple, original base and packed signs, verifies the generator's probabilities, and checks the observed gain and release/installation outcome against the native receipt. Each 64-row population or panel gain is classified as tied within \(10^{-9}\) nats of zero. [Native interface](../prototype/API.md) · [Audit code](check_controlled_edits.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_controlled_edits.py
~~~

Add `--reviews` to print one CSV row per nomination, including the two native ID tuples, three numerical gains and signs, origin and effective service, and retirement categories.

## Released controlled reviews

On the primary retire-original law at delay two, **196 of the 222 edits installed from final-phase reviews had zero population gain**. Every one of the 196 retained the correct term \(V=-CD\) and changed a half-sized nuisance term. All 24 seeds removed \(AB\) during the final phase. Only one seed later reached the exact single-term state \(\{V\}\).

The audit covers all 24 paired seeds, five laws, both clocks and 192 scored blocks per stream. There were **24,349 fresh nominations, 2,914 live installations and 31 terminal passes**. Each count triple below is in beneficial / tied / harmful order under the generating law at nomination. The terminal column gives qualifying reviews that could never serve. All 31 were population ties. The three means, in nats per 64-row block, average the full-cube, panel-conditional and observed gain over the same live installations.

| Delay | Law | Nominated | Nomination signs | Installed signs | Terminal passes | Installed mean gain, cube / panel / observed |
|---:|---|---:|---:|---:|---:|---:|
| 2 | Retire original | 1700 | 144/1106/450 | 68/206/7 | 4 | 0.873 / 0.887 / 3.748 |
| 2 | Retire newer | 1713 | 146/1092/475 | 69/183/7 | 4 | 0.953 / 0.963 / 3.840 |
| 2 | Persistent addition | 740 | 115/56/569 | 45/10/8 | 0 | 2.235 / 2.302 / 4.149 |
| 2 | Replacement | 2257 | 92/1142/1023 | 52/222/13 | 3 | 1.041 / 1.097 / 4.264 |
| 2 | Stationary | 2271 | 5/1207/1059 | 0/199/19 | 2 | -0.129 / -0.125 / 3.505 |
| 1 | Retire original | 2989 | 138/2019/832 | 72/332/11 | 5 | 0.577 / 0.579 / 3.897 |
| 1 | Retire newer | 3017 | 136/1780/1101 | 76/323/13 | 4 | 0.589 / 0.591 / 3.715 |
| 1 | Persistent addition | 1197 | 110/79/1008 | 51/11/14 | 0 | 1.777 / 1.805 / 4.171 |
| 1 | Replacement | 4178 | 101/2794/1283 | 65/456/17 | 5 | 0.526 / 0.547 / 3.924 |
| 1 | Stationary | 4287 | 13/1907/2367 | 4/338/23 | 4 | -0.077 / -0.077 / 3.554 |

Under the stationary law at delay two, the 218 installations averaged **−0.129** nats of population gain per fresh block and **+3.505** nats on the observed review. Acceptance selects a realized gain of at least \(\ln 10\). The positive observed review average describes precisely that selection.

## The primary law by phase of nomination

The stable, middle and final laws are \(U\), \(U+V\) and \(V\). Finite-panel signs show how the generating probabilities on the 64 specific inputs can favor one of two states with equal full-cube risk.

| Delay | Phase | Nominated | Nomination cube signs | Installed cube signs | Installed panel signs | Installed mean gain, cube / panel / observed |
|---:|---|---:|---:|---:|---:|---:|
| 2 | stable | 383 | 0/47/336 | 0/9/6 | 7/0/8 | -0.591 / -0.582 / 3.365 |
| 2 | middle | 221 | 111/9/101 | 43/1/0 | 44/0/0 | 3.402 / 3.493 / 4.536 |
| 2 | final | 1096 | 33/1050/13 | 25/196/1 | 112/1/109 | 0.471 / 0.470 / 3.618 |
| 1 | stable | 746 | 0/66/680 | 0/10/8 | 6/0/12 | -0.657 / -0.657 / 3.941 |
| 1 | middle | 256 | 99/13/144 | 47/1/2 | 49/0/1 | 2.938 / 2.983 / 4.365 |
| 1 | final | 1987 | 39/1940/8 | 25/321/1 | 197/0/150 | 0.301 / 0.297 / 3.827 |

Across the five laws, 12 installations at each clock crossed a genuine change of law between issue and first service. All crossed the first change. At delay two all 12 had zero population gain on both sides. At delay one, eight remained tied and four remained harmful. Every other live installation had the same law on its review and first service. Counts are pooled across paired continuations that share their early histories.

### Which term was retired?

Classify actual changes on their first service in the primary final phase. At delay two there were 24 complete removals of the old \(AB\) term across 24 seeds. In 22 seeds a prior installed final-phase edit had already weakened it. At delay one there were 28 removals across all 24 seeds, and 23 seeds weakened it before their first removal. **Every removal on both clocks replaced the old term with an entry on a different nuisance pair.** The exact state \(\{V\}\) was reached by a later deletion in just one seed per clock, at issue 164 for seed 91418 under delay two and issue 168 for seed 91410 under delay one (native zero-based issues including warm-up).

Among the 1,050 final-phase population-tied proposals at delay two, 1,045 retained \(V\) and swapped half-sized proxies on distinct pairs. Of these, 194 installed and four qualified only at the terminal flush, giving 198/1,045 (18.95%) fresh passes. The other five reversed a half-sized proxy on the same pair and two installed. At delay one the corresponding distinct-pair counts were 1,938 offered, 320 installed and five additional terminal passes (16.77% qualified), and one of two same-pair flips installed. These two categories exhaust all tied nominations and live installations at both clocks. The fresh IID reference for a prescribed distinct-pair half-offset swap is 17.19%, and for a same-pair flip it is 25.23%. [Population pass calculation](SPARE_SLOT.md)

## Risk on the actual service paths

A separate full-window calculation follows each issued state in both arms. For each seed and clock, sum its 64-row full-cube excess risk above the phase truth at every served block. The difference between the two arms is the contrast of these excesses because the phase entropies cancel. The second column of contrasts uses the 64 actual inputs and their generating probabilities on each issue, and the third uses the recorded labels. These are average totals per seed across all 12,288 scored rows. Negative values favor mutable-two.

| Delay | Mutable-two minus protected-two, cube | Same inputs, generating probabilities | Same inputs, observed labels |
|---:|---:|---:|---:|
| 2 | −397.954 | −398.212 | −395.137 |
| 1 | −406.283 | −406.519 | −409.812 |

Review gains concern one candidate against its own incumbent. The path contrast compares two changing predictors on the rows they actually served. All 48 seed-clock panel and observed path contrasts reconcile to the frozen native receipts within \(2\times10^{-10}\) nats. The checker pins the full manifest and freeze digests, verifies all five archives, and matches every nomination and recorded gain to the native review export. [Frozen protocol](../prototype/freeze.json) · [Controlled receipt and archive digests](../prototype/results/controlled.json) · [Native review export](../prototype/results/reviews.csv)
