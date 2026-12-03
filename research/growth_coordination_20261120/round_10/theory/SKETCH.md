# Which pair scores survive compression?

The four-column statistic preserves each pair's own residual score with coefficient one. Its error comes entirely from *other pairs sharing one of the two endpoints*. This gives a ranking certificate that holds even after a sketch-driven change to the forecast model. Unbiasedness over random projections requires an additional independence assumption. A five-feature example below gives a nonzero mean decoded score for a truly zero residual moment after a previous nomination. [Nomination contract](../BRIEF.md) · [Implemented update and decoder](../prototype/nomination_head.py)

## Identity on the issued forecast path

Use one route's live update clock. Let $K=4$, $S\in\{-1,+1\}^{J\times K}$, $\alpha=2^{-1/256}$, $\rho=1-\alpha$, and $w_{ts}=\rho\alpha^{t-s}$. With signed inputs $z_s$ and the compressed arm's pre-label residual $r_s=y_s-p_s$, define the full symmetric matrix

$$
A_t=\sum_{s=1}^t w_{ts}r_s(z_sz_s^\top-I).
$$

Its diagonal is zero. Right multiplication of this equation by $S$ gives the registered update exactly, so $H_t=A_tS$ starting from zero. Even when only a subset of products can be nominated, the maintained sketch includes all the off-diagonal terms of $A_t$. Each arm has its own $p_s$ after model paths diverge. Comparing a sketch with an exact arm's different residuals includes both projection error and forecast-path differences. For independent fair signs, the conditional mean increment of $(i,j)$ is the degree-two coefficient of the probability residual $q_s-p_s$, where $q_s$ is the true success probability given inputs and history. [Population target and sampling bounds](RESIDUAL.md)

Write $C=SS^\top/K$, and abbreviate $A_t$ by $A$. The decoded matrix is $(AC+CA)/2$. For distinct $i,j$ its entry is

$$
\widehat A_{ij}=A_{ij}+\tfrac12\sum_{k\ne i,j}
  (A_{ik}C_{kj}+A_{jk}C_{ki}).
$$

Let $d_{ij}=\tfrac12\sum_{k\ne i,j}(|A_{ik}C_{kj}|+|A_{jk}C_{ki}|)$. For **unrounded** magnitudes, the unique exact winner $e$ also wins after decoding if $|A_e|-|A_f|>d_e+d_f$ for every eligible competitor $f$. With a uniform bound $d$, a gap strictly greater than $2d$ suffices.

The API rounds each absolute score to 12 decimal places before choosing the first maximum in lexicographic order. Ideal nearest rounding changes each magnitude by at most $\tfrac12\,10^{-12}$. Thus a sufficient **rounded-ranking** certificate is $|A_e|-|A_f|>d_e+d_f+10^{-12}$ for every competitor, or a uniform top gap strictly greater than $2d+10^{-12}$. This leaves a strict lead after rounding both decoded magnitudes and also preserves the exact winner under the same rounding. For a binary64 audit, add any certified per-score numerical errors $\epsilon_e+\epsilon_f$ to the required gap, accounting for accumulation, decoding and implementation error beyond ideal decimal rounding. Near the boundary, inspecting the actual NumPy-rounded scores gives the observed decision. Eligibility includes the resident and immediate-repeat exclusions. Computing the certificate from a full audit matrix has a separate cost. [Ranking implementation](../prototype/API.md)

A coarser certificate can replace every off-diagonal $|C_{kj}|$ by its maximum. For $K=4$ there are only eight row patterns up to sign. Whenever $J>8$, at least one pair has $|C_{kj}|=1$, so retaining the specific overlaps in $d_{ij}$ can matter. An isolated residual edge has no error in its own decoded entry, although its two endpoints can generate scores for competitors. [Registered route-matrix analysis](../checks/projection.py)

## Independent signs at a fixed time

Suppose $A$ is fixed, or condition on a random $A$ independent of a matrix of IID fair sketch signs. Put $a=(A_{ik})_{k\ne i,j}$ and $b=(A_{jk})_{k\ne i,j}$. In any sketch column, conditional on the two endpoint signs, each product of an outside sign with the $j$ endpoint is an independent fair sign $\xi_k$. Put $s=S_iS_j$ within this column. Then the column contributes $\sum_k(a_k+s b_k)\xi_k/(2K)$ to the error. Independence across columns gives

$$
\mathbb E_S[\widehat A_{ij}-A_{ij}]=0,\qquad
\operatorname{Var}_S(\widehat A_{ij}-A_{ij})
=\frac{\|a\|_2^2+\|b\|_2^2}{4K}.
$$

More precisely the moment generating function at $\theta$ is

$$
\left[\tfrac12\sum_{s=\pm1}\prod_k
  \cosh\!\left(\frac{\theta(a_k+s b_k)}{2K}\right)\right]^K.
$$

With $U_{ij}=\|a\|_2^2+\|b\|_2^2+2|a\cdot b|$, the bound $\cosh(x)\le e^{x^2/2}$ gives

$$
\Pr_S(|\widehat A_{ij}-A_{ij}|\ge x)
\le 2\exp(-2Kx^2/U_{ij}),\qquad x>0 .
$$

Zero $U_{ij}$ means exact decoding. A union bound over a prespecified pool of $P$ coordinates gives simultaneous errors at most $\sqrt{U_{ij}\log(2P/\delta)/(2K)}$ with probability at least $1-\delta$. One can union over all dictionary coordinates before restricting to an adaptively chosen subset. This deals with selection among coordinates of the *same independent matrix*; it does not establish independence of a whole trajectory generated using $S$. The randomized result concerns draws of $S$. The registered route uses one reproducible draw.

## A nomination can change the next error distribution

Consider five independent fair input signs and three available pairs, numbered $12,13,45$. Start with an ideal, sketch-independent residual moment matrix having entries $A_{12}=A_{45}=u=1/8$, $A_{13}=v=1/32$, and zero elsewhere off the diagonal. This matrix is feasible: a fixed parent at $1/2$ with true success probability $1/2+u z_1z_2+v z_1z_3+u z_4z_5$ has exactly those moments. Use absolute decoded scores and the declared lexicographic order. They are $|u+v C_{23}/2|$, $|v+u C_{23}/2|$, and $u$ respectively. Thus pair 12 wins exactly when $C_{23}\ge0$, including a tie. Otherwise 45 wins.

In the following period the conditional truth is $1/2+a z_1z_2$, with $a=1/4$, independent of the sketch draw. As an explicit feedback rule, grant the model the exact fit if 12 was chosen, and retain $1/2$ after choosing 45. Both predictions are expressible with the chosen coordinate. The later exact residual moment for 13 is zero in either case. Only the later moment for 12 can be nonzero, with value $a\,{\bf1}\{C_{23}<0\}$. The later expected decoded score for 13, averaged over sketches, is

$$
\tfrac a2\mathbb E[C_{23}{\bf1}\{C_{23}<0\}]=-3a/32=-0.0234375 .
$$

Indeed $C_{23}$ is the average of four independent fair signs. With the original pilot matrix retained in the EWMA and this parent held for $n$ fresh rows, the pilot's mean decoding error remains zero, and the new mean error is multiplied by $1-\alpha^n$. This construction uses an idealized fitting step to isolate the effect of the nomination. It refutes transferring fixed-matrix unbiasedness on the strength of independent future inputs alone. The actual learner's magnitude and sign of bias depend on its training and nominations.

## A sampling guarantee that allows feedback

Condition on the actual sketch and all previous decisions. For a new row the decoded pair observation is $r\,g_{ij}(z)$ where

$$
g_{ij}(z)=z_i z_j+\tfrac12\sum_{k\ne i,j}z_k(z_i C_{kj}+z_j C_{ki}).
$$

On the full signed cube its maximum absolute value is
$B_{ij}=1+\tfrac12\max_{s=\pm1}\sum_{k\ne i,j}|C_{kj}+s C_{ki}|$, by choosing the remaining signs to reinforce the first term. Constrained inputs can only reduce the maximum. Write $M_t=\sum_{s\le t}w_{ts}\mathbb E[r_s(z_sz_s^\top-I)\mid\mathcal F_{s-1},S]$. Since $|r_s|\le1$, conditional Hoeffding for the centered increments gives, at a fixed live index $t$ on the prospective continuation,

$$
\Pr\!\left(\left|\widehat A_{ij,t}-[(M_tC+CM_t)/2]_{ij}\right|\ge x\mid S\right)
\le 2\exp\!\left[-\frac{x^2}{2B_{ij}^2\sum_{s\le t} w_{ts}^2}\right].
$$

Here the target is the *decoded predictable residual matrix*. To compare with the uncompressed predictable matrix, add its pathwise leakage term $d_{ij}(M_t,C)$ from the first section. For a finite family of possible query times and pairs one can union over all of them before selecting a live nomination. This separates fresh sampling fluctuation from the structural projection error even when the predictor depends on $S$.

The independent checker compares every prefix of a 93-row feedback stream with direct matrix multiplication, verifies the variance and moment formula by enumerating 256 two-column matrices on a fixed dense example, and enumerates the feedback counterexample above. [Standard-library checker](check_sketch_identity.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_10/theory/check_sketch_identity.py
~~~

## Finite recovery on the route-zero sketch

Fix anchor 0 and planted edge $U=(1,2)$ before examining rankings. Use the registered route-zero sign matrix, all 66 candidate pairs and an initially zero sketch. Draw the twelve signs and the baseline $L=\pm0.4$ independently and fairly on every row. Freeze the parent at $p=\sigma(L+0.65z_0)$. Draw each label independently given its row, with success probability $p$ for 2,048 quiet rows and $q=\sigma(L+0.65z_0+1.8z_1z_2)$ thereafter. The table bounds the probability that the true pair fails to lead the full rounded dictionary at the indicated fixed time. It retains all pre-change noise. [Controlled generator](../prototype/PROTOCOL.md) · [Numerical checker](check_compressed_ranking.py)

| Changed rows | Probability of a ranking failure, at most | Smallest signed gap in standard deviations |
|---:|---:|---:|
| 256 | 0.004992 | 3.734 |
| 512 | $1.330\times10^{-7}$ | 5.576 |
| 1,024 | $8.91\times10^{-12}$ | 6.960 |

For each of the 65 other pairs $f$ and each sign $b=\pm1$, take the one-row difference $D=(Y-p)(g_U(z)+b g_f(z))$, using the fixed decoder $g$ above. If all 130 weighted differences exceed $\epsilon=10^{-10}$, then $\widehat A_U>|\widehat A_f|+\epsilon$ for every competitor. The margin exceeds the unit of 12-decimal ranking. Set $w_s=\alpha^{2048+n-s}$, omitting the common positive scale $\rho$. For any $c>0$, Markov's inequality and row independence give

$$
\Pr\!\left(\rho\sum_s w_sD_s\le\epsilon\right)
\le \exp\!\left(c\epsilon/\rho+
     \sum_s\log \mathbb E_s[e^{-cw_sD_s}]\right).
$$

The checker enumerates both labels for all 8,192 baseline/sign configurations, under the appropriate quiet or changed probabilities. For each signed comparison it sets $c=m/v$, where $m$ and $v$ are the mean and variance of $\sum_s w_s D_s$, and uses the enumerated moment in the displayed inequality. The reported probabilities sum the 130 bounds, allowing arbitrary dependence across competitors. The last column is the minimum $m/\sqrt v$ and is descriptive. The calculation uses the mathematical EWMA and ideal decimal rounding, with a larger explicit margin than rounding requires.

This result concerns one prespecified geometry on a hypothetical continuously scored path. Any eligible pool containing $U$ inherits a strict full-dictionary win on the same path. Excluding $U$, reaching capacity, adapting the forecast or changing the planted geometry affects its application. Each probability is unconditional at its fixed time. The next 64-label confirmation block has its own outcome.
