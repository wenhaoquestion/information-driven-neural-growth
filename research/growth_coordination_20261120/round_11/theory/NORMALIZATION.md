# What dimension normalization preserves after one label

The registered seed $c=1/\sqrt{J-1}$ gives a newborn factor the same per-example logit-gradient norm as one explicit edge. After AdaGrad trains them on one common label, the two additions differ even on that same input. At width 45 and residual $-0.5$, the explicit edge lowers that input’s logit by **0.044721**. The newborn factor raises it by **0.003588**. These numbers isolate the addition. All parameters shared with the parent receive the same update on this first label. [Birth contract](../prototype/API.md) · [Executable check](check_normalization.py)

## One step as a function of the query

Let $m=J-1$, let $k$ denote the seed coordinate, and let $x$ be the training signs with pre-label residual $r=y-p$. Write $\alpha=0.1$ and $\lambda=10^{-4}$. Every initial factor gradient lies inside the clip. After the simultaneous update, the seed coefficient is $a$ and the coefficient on each other coordinate $j$ is $b x_k x_j$, where

$$
a=c\left(1-\frac{\alpha\lambda}{\sqrt{1+\lambda^2/m}}\right),
\qquad b=\frac{\alpha r}{\sqrt{m+r^2}}.
$$

Thus each of the $m$ incident pair coefficients has magnitude $|ab|$ and each of the $\binom m2$ pairs between other coordinates has magnitude $b^2$. The latter are individually $O(1/m)$ at fixed $r$, just as the former are, but there are quadratically many. The explicit coefficient on its one confirmed pair $(i,j)$ becomes $e x_i x_j$ with $e=\alpha r/\sqrt{1+r^2}$. Its ridge gradient starts at zero. For a prespecified incident edge and $r\ne0$, the factor’s share of the dedicated coefficient update is

$$
\frac{|ab|}{|e|}=\frac{\sqrt{1+r^2}}{m\sqrt{1+r^2/m}}
\left(1-\frac{\alpha\lambda}{\sqrt{1+\lambda^2/m}}\right).
$$

For any query $z$, put $V_i=x_i z_i$ and $S=\sum_{j\ne k}V_j$. The exact added logit and the explicit counterpart are

$$
Q(z)=ab\,V_k S+\tfrac12 b^2(S^2-m),\qquad Q_{\rm edge}(z)=eV_i V_j.
$$

The first-order gradient inner product between the training and query rows at birth is $V_kS/m$ for the factor and $V_iV_j$ for the explicit edge. Each equals one at $z=x$, which explains the tangent normalization. Coordinate AdaGrad gives a factor-parameter step of length $\sqrt{(a-c)^2+mb^2}$ and an explicit step of length $|e|$. The rates, preconditioners and fitted pair coefficients all enter the finite change. [Round-ten birth derivation](../../round_10/checks/factor_birth.md)

## Worst case and independent-query magnitude

Condition on the entire training observation, including $r$. If the new query has independent fair signs, orthogonality of its distinct pair products gives $E[Q]=0$ and

$$
\operatorname{RMS}(Q)=\sqrt{m(ab)^2+\binom m2 b^4}.
$$

On the full signed cube the exact maximum of $|Q|$ is $m|ab|+\binom m2 b^2$. Align all leaves to attain $S=\pm m$, then pick the anchor sign to make the incident term positive. The explicit edge has $|Q_{\rm edge}|=|e|$ at every query. A restricted or correlated route can have a different mean and RMS. The cube maximum still bounds its possible values.

At fixed nonzero $r$ and increasing $J$, the incident RMS decays as $1/\sqrt m$. The leaf-pair RMS tends to $\alpha^2r^2/\sqrt2$. The worst case grows as $m\alpha^2r^2/2$. This last term also appears when reissuing the **same** training input, since all the leaf-pair products then have positive contribution even for a negative residual. The table uses $r=-0.5$ and the exact ridge and AdaGrad constants.

| Width | Incident pairs | Other pairs | Absolute incident coefficient | Absolute other coefficient | Same-input change | Max absolute change | Independent-query RMS |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 12 | 11 | 55 | 0.004495 | 0.000222 | −0.037219 | 0.061663 | 0.014998 |
| 45 | 44 | 946 | 0.001133 | 0.0000565 | +0.003588 | 0.103304 | 0.007715 |

The checker enumerates every training input, query, seed coordinate and five residuals at widths 2 and 5, comparing the explicit polynomial with the query formula. It also sums the exact binomial multiplicities of all query alignments at widths 12 and 45. [Executable check](check_normalization.py)

## Per-route work

Write $D=J(J-1)/2$ for the full pair universe and $P\le D$ for the eligible dictionary. The independent synthetic cube has $J=12,D=P=66$. Seattle has $J=45,D=990$ with $P$ determined separately for each route by screening the feasible input grid. Eligibility limits which pair can be confirmed and which coordinates are available as seeds. The newborn factor then learns a full $J$-vector. Its induced products can include pairs outside the eligible list. [Seattle eligibility](../evaluation/PROTOCOL.md) · [Numerical interface](../prototype/API.md)

* **Before a qualifying review.** The three matched arms fit rank one on warm rows. Per live deployment row they evaluate one candidate product, five offset forecasts, five mixture terms and five log-ratio increments. They also form $P$ signed products and update $P$ exact residual scores on every such label, including the closing one. A 64-row test thus uses 4,224 exact products at width 12 and 63,360 at width 45 if the dictionary is full, plus 64 candidate products in either case. The opening candidate is the first eligible ID. A rejection scans the $P$-entry mask and ranks $P-1$ scores if $P>1$, or one score if $P=1$. Each terminal review evaluates a five-term mixture and a four-term diagnostic.
* **Endpoint choice.** The selected arm preassigns $D$ RNG bits in full lexicographic order, retains one byte per bit, and uses the confirmed pair’s full-universe index at birth. This allocation occurs even on an empty eligible route. Blind and cut instead read $2P$ indices to construct a set of distinct eligible endpoints, sort that set and draw one coordinate if it is nonempty. Explicit needs neither draw. Cut discards the pair table after commissioning and starts rank two immediately on nonempty routes. The search arms retain the table, scores and mask even after their first qualifying review.
* **Following birth.** The gate drops its five evidence scalars and stops computing scores, probes and rankings. A new factor adds $J$ coefficients and $J$ coordinate accumulators. Its first forecast takes a single signed projection product. Every later trained-factor forecast adds $J$ projection terms and $J$ norm terms, and every subsequent label, starting with the first, adds $J$ ridge, clip, accumulator and parameter updates. The explicit alternative adds one coefficient, one accumulator, one pair product per forecast and one scalar ridge, clip and update per label. Fixed dense rank two pays for its second factor from the first warm row, including $J$ extra dense initialization draws. All arms also pay their applicable main-predictor and input-read costs. [Native kernels and counters](../prototype/birth_head.py)

The table gives actual persistent numerical array bytes on one 64-bit route with **all pairs eligible**. An arrow connects commissioning to the first qualifying review. The width-45 column illustrates the full-dictionary case. To obtain a particular filtered route, start with rank-one storage $R=8(3J+2)$ and add $25P$ for the retained dictionary (two 8-byte indices per pair), exact scores (8 bytes per pair) and unserved mask (one byte per pair). Add another $D$ for selected endpoint bits. An active probe adds 40 bytes. After birth replace those 40 bytes with $16J$ for a factor or 16 for an explicit edge. An empty route has no probe or birth.

| Head | $J=12$, $P=66$ | $J=45$, $P=990$ |
|---|---:|---:|
| Selected factor birth | 2,060 → 2,212 | 26,876 → 27,556 |
| Blind same-time birth | 1,994 → 2,146 | 25,886 → 26,566 |
| Explicit same-time birth | 1,994 → 1,970 | 25,886 → 25,862 |
| Fixed dense rank two or blind singleton at cut | 496 | 1,816 |
| Rank one | 304 | 1,096 |
| Fixed main effects | 112 | 376 |
| Fixed normalized exhaustive quadratic | 1,696 | 24,136 |

The normalized exhaustive head stores two indices and a weight per pair, evaluates all $D$ products per forecast and updates their weights with one shared accumulator. Its multiplier $0.2\sqrt{(J+1)/(J+1+D)}$ equalizes its per-row parameter-step norm to the main-only head for the same residual and accumulator. The inherited exact explicit grower starts on main effects alone with its own $P$-entry scores. Its first active probe occupies 1,802 bytes at width 12 and 25,166 at width 45 on the full dictionaries. It can subsequently retain up to four explicit products (24 bytes each, shared main accumulator), continuing search after the first admission whenever eligible capacity remains. [Normalized exhaustive control](../../round_08/checks/scale_protocol.md) · [Inherited exact head](../../round_10/prototype/nomination_head.py)

Transient arrays matter most before birth. The inherited ticket-byte counter covers $J$ signed input bytes. Inspecting an active gate ticket shows another 40 bytes for five float64 alternative logits. The factor gradient workspace is $O(J)$, and the native statistic-update workspace bound is $10P$ bytes. On the first rejection with a full dictionary, the reported rank-workspace bound was $24(P-1)$ bytes, or 1,560 and 23,736 bytes at the two widths. These quantities cover individual numerical operations. The public eligibility-screening work, temporary table construction, Python sets used to deduplicate endpoints and object overhead sit outside the persistent byte totals. Cut constructs and scans its dictionary even though it retains no table for its forecasts. [Native accounting](../prototype/birth_head.py) · [Timing scope](../prototype/timing.py)

The independent check replays the matched arms to a real gate at both widths, verifies the first subsequent update against every effective pair coefficient, exercises an empty route and a filtered dictionary with a deliberately different raw versus filtered RNG index, and checks a rejected gate’s ranking costs. The largest coefficient discrepancy was $1.0\times10^{-17}$. The tested birth, nomination and factor sources matched the registered hashes. [Model lock](../prototype/model_lock.json)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_normalization.py --prototype
~~~
