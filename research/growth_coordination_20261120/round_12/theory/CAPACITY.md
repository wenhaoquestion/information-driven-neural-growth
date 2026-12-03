# The cost of one slot when both interactions persist

On the registered additive change, an oracle that knows both identities but must choose one dictionary entry before each fresh block loses at least **0.0879451 nat per row** relative to serving both corrections together. That is **900.56 expected nats** across the 160 shifted blocks of 64 rows. Choosing the correct one-slot entry from the first shifted block still incurs the full gap. This is a representation limit even with immediate knowledge of the new law. Delay and errors in search can add to it. [Registered change and dictionary](../BRIEF.md)

## All 265 entries

Let $U=z_Az_B$, $V=z_Cz_D$, $h=L+0.65z_{\rm anchor}$ with $L=\pm0.4$, and $p_*=\sigma(h+U-V)$. The four values of $h$ are equiprobable, independently of the fair signs $U,V$. Write $B(s)=\log(1+e^s)$. The expected conditional Bernoulli loss at logit $t$ is $B(t)-p_*t$. The two-edge oracle has risk **0.503176478677**, the expected entropy of the label. The supplied base has risk **0.663593863757**. All risks below are in nats per row.

| Offset | Pair $AB$ | Pair $CD$ | Any of the other 64 pairs |
|---:|---:|---:|---:|
| −1 | 0.949247 | **0.591122** | 0.770184 |
| −0.5 | 0.780321 | 0.601258 | 0.690790 |
| +0.5 | 0.601258 | 0.780321 | 0.690790 |
| +1 | **0.591122** | 0.949247 | 0.770184 |

For a candidate product $W$, put $C_d=E[(B(h+d)+B(h-d))/2-B(h)]$. The excess loss relative to empty is $C_d-dE[p_*W]$. The moment is $+0.179062630201$ for $AB$, its negative for $CD$, and zero for every other pair. Condition on the anchor and the two true products. For any other pair, even one that shares an endpoint with a planted edge, a sign flip can reverse its product while preserving those three quantities. Equivalently, its sign character lies outside the span over $\mathbf F_2$ of the anchor, $AB$ and $CD$. It remains fair and independent of $h,U,V$. The checker enumerates the two supplied offsets and all $2^{12}$ sign vectors for every candidate, including pairs containing the anchor. [Finite enumeration](check_capacity.py)

If the incumbent depends on all released history and independent policy randomness, condition on that choice at block opening. Each shifted row has the fresh law above, so its expected loss is at least the least entry risk, **0.591121580478**. Averaging over choices, alternating or repeatedly replacing entries, and either release clock preserves the bound. The same two entries individually minimize risk at each of the four values of $h$, so seeing the next row’s base before choosing an entry does not improve this optimum. These are expectations over fresh inputs and labels. A realized finite stream can reverse a loss comparison.

## What current input or a bank buys

| Forecast class under the fixed supplied base | Best risk | Excess over two-edge truth in 10,240 rows |
|---|---:|---:|
| One entry chosen from history | 0.591121581 | 900.56 |
| Probability bank with the registered 5% minimum share of the initial prior | 0.543111226 | 408.93 |
| Probability bank with unrestricted fixed weights | 0.538969236 | 366.52 |
| Entry chosen separately after seeing every current input | 0.537826407 | 354.82 |
| Two known additive corrections | 0.503176479 | 0 |

For the strongest input-dependent one-slot selector, the attainable probabilities lie between $\sigma(h-1)$ and $\sigma(h+1)$ on every row. With $U=V$ the truth is the base, attained by empty. With $U\ne V$ the true shift is $\pm2$, and the closest attainable probability is at the same-sign endpoint, attained by the matching unit correction. This yields the sharp oracle $\sigma(h+\operatorname{clip}(U-V,-1,1))$. Even choosing weights for each row after inspecting the entire issue panel cannot improve this envelope for mixtures of registered single-entry forecasts. An arbitrary change to the base as a function of all features would change the class: a base that already includes $U$ needs only the $-V$ correction.

For a history-dependent bank, condition on its current weights. Over the ordinary convex hull of the 265 forecasts, the equal mixture $m=[\sigma(h+U)+\sigma(h-V)]/2$ is optimal. Write $b_0$ for the prior-weighted forecast. Half the prior is on empty and the four offsets occur equally for each pair, hence $b_0=\sigma(h)/2+\sum_d\sigma(h+d)/8$. The 5% share after each update imposes $w=0.05\pi_0+0.95u$ for some probability vector $u$. The initial prior also has this form and a missing release preserves the previous weights. The optimum subject to this floor is $f=0.05b_0+0.95m$. It is a lower bound on the actual bank’s risk at each shifted issue. Its delayed mean-loss updates may produce different weights. [Bank update](../BRIEF.md)

The finite optimality certificate uses convexity of cross-entropy in forecast probability. For share $s\in\{0,0.05\}$ and $f=sb_0+(1-s)m$, the derivative toward putting the free mass on expert $a$ is

$$
(1-s)E\!\left[\frac{(f-p_*)(p_a-m)}{f(1-f)}\right].
$$

The derivatives for the two active unit corrections are zero by exchange symmetry. The smallest derivative among all other vertices is **0.038413** at zero share and **0.038408** at 5% share. All remain positive within each $h$ stratum. These inequalities certify global optimality, including for a bank that sees the supplied base alone before choosing its weights. Row-wise mixtures are scored by the sum of the losses on their issued marginal probabilities. A mixture of whole-panel likelihoods gives a different score. [Finite derivative check](check_capacity.py) · [Panel scoring identity](../../round_05/theory/MARGINALS.md)

## What the richer comparator costs

The two-edge oracle uses two signed pair products and one sigmoid per row, with no search, score table or pending review. The oracle receives the two identities and signs for free. It sets a target for the loss of misspecified forecasts and does not establish a learned two-slot policy’s acquisition cost. Conversely, paying to score or serve every single-entry expert cannot compose their logits. Here even the best feasible bank with the registered prior share incurs **408.93 expected excess nats** on shifted rows. There is no general inference from the number of loss evaluations to the quality or capacity of the forecast.

An opposite example occurs on the first issue with a correct constant base of 0.75 and the specified bank prior. For any signs, the prior bank issues **0.736570555072** and incurs **0.000469969800** extra expected nats per row over empty. The more expensive forecast can lose even when the cheaper expert is a bank member. [Finite enumeration](check_capacity.py)

### Native work and delayed storage

Write $P$ for the number of eligible feature pairs, $K=1+4P$ for dictionary entries, $J$ for feature width and $n$ for rows in a panel. Synthetic panels have $J=12,P=66,K=265$. Seattle uses $J=37,P=355,K=1{,}421$, with separate IDs for algebraically duplicate entries. The following costs apply to the shared numerical head. Common calendar counts, acquisition, Python objects, transient kernel arrays, immutable panels retained by the caller and research logs have separate costs. [Native implementation](../prototype/panel_head.py) · [Seattle dictionary](../evaluation/PROTOCOL.md)

| Policy | Per issued row | Work on a valid release | Numeric arrays retained for delay |
|---|---|---|---|
| Base | Supplied probability | Validate outcomes | Row count only |
| Warm fixed | Empty in warm, then one frozen entry | Score all entries until the cut | Base and signed features for live scoring |
| Immediate | Highest-scoring single entry | Keep scoring all entries | Base and signed features |
| Permanent / replaceable | One incumbent and, at a fresh opening only, one shadow | Compare both stored logit trajectories on review rows. Permanent stops the score table at first installation. Replaceable keeps updating it | Base and signed features for live scoring, plus both logit vectors for the one pending review |
| Bank | $K$ expert terms in the marginal mixture | Aggregate losses, apply the per-valid-row mean to $K$ weights, normalize, then apply fixed share | All signed pair products, baseline logit and four positive-product offset logits |

The native score kernel uses the symmetry between $d$ and $-d$. Per valid row it computes $P$ signed products, four offset losses and one base loss, then accumulates $2P$ signed projection terms for the $K$ expert totals. It decays $K$ scores per live release and rounds/scans $K$ entries on each eligible ranking. Bank issuance needs $P$ products, four distinct nonempty probabilities per row and $8P$ grouped weight terms. At valid release it needs four offset losses, one base loss and $2P$ projection terms per row, plus $K$ normalization/share entries per block. A zero-valid release only decays live search scores and leaves bank weights alone. Original inputs or logits remain in the queue until the scheduled release. Only one block can carry a fresh review. [Numerical API](../prototype/API.md)

On a 64-bit platform, the pair-index array and score array occupy $16P+8K$ bytes for every score-based arm, including after fixed or permanent stops updating. Bank indices, prior and current weights occupy $16P+16K$. Each live score panel stores $n(J+8)$ bytes for signs and original base, plus $16n$ more if that panel has a review. The bank stores $n(P+40)$ bytes, as one int8 product per pair and five float64 logits per row reconstruct all original expert forecasts. With two equal-size panels outstanding, the following constructed fixtures admit the first challenger. The Seattle-width fixture uses 744 synthetic rows per panel.

| Numeric array payload | 12 signs, 64 rows per panel | 37 signs, 744 rows per panel |
|---|---:|---:|
| Single-entry score arm, static | 3,176 B | 17,048 B |
| Single-entry score arm, peak with one reviewed panel pending | 6,760 B | 95,912 B |
| Bank, static | 5,296 B | 28,416 B |
| Bank, peak with two panels pending | 18,864 B | 616,176 B |

With prompt release and equally sized panels, only one panel’s pending payload is live. The persistent score and weight arrays have the same size under both clocks. Timing depends on the implementation and hardware. [Cost checker](check_capacity.py) · [Native timing fixture](../prototype/timing.py)

Commissioning also validates $P$ pairs and builds a Python catalog of $K$ entries for **every** policy, including base. The native metadata counter measured another **25,728 B** per synthetic-width head and **137,404 B** per Seattle-width head on the checked interpreter. Each non-base head writes $2P$ numeric indices. A search head initializes $K$ scores and a bank initializes $2K$ prior/weight entries. The catalog byte sizes are separate from the numeric table and depend on Python’s object representation. [Accounting scope](../prototype/API.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_capacity.py --prototype
~~~
