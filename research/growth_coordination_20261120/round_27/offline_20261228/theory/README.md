# How many hourly rate errors can erase the allocator's gain?

For a fixed error cap, sort the loss reductions each hour can actually attain. The shortest prefix that covers the original modeled gain gives the minimum number of misvalued hours needed to erase it. Clipping at probability zero or one can change that order. **The first tie and the onset of a strict reversal can differ.**

[Protocol](PROTOCOL.md) · [Constructed panels](panels.json) · [Executable check](sparse_valuation.py) · [Round 27 valuation identities](../../theory/VALUATION.md)

## Sharp lower bound

Fix interior menu and allocator probabilities $m_i,a_i$ on the same $N$ intended hours. The grower's reference rates $g_i$ and candidate marginal rates $r_i$ can include 0 and 1. The criterion is summed expected menu loss minus allocator loss in nats. A positive gain favors allocation. Linearity of expectation gives

$$
G(r)=\sum_i (b_i+w_i r_i),\qquad
b_i=\log\frac{1-a_i}{1-m_i},\qquad
w_i=\log\frac{a_i}{m_i}-b_i.
$$

Allow at most $s$ coordinates to change, each by at most $\delta\in[0,1]$. Define the available distance $h_i$ to be $g_i$ when $w_i>0$, $1-g_i$ when $w_i<0$, and zero when $w_i=0$. Sort the following reductions in decreasing order, breaking ties by ascending row index.

$$
d_i(\delta)=|w_i|\min(\delta,h_i),\qquad
L_s(\delta)=G(g)-\sum_{j=1}^s d_{(j)}(\delta).
$$

**Proof.** On any allowed support, the decrease of the affine gain on row $i$ is at most $d_i$. The sum of any at most $s$ nonnegative reductions cannot exceed the top $s$ sum. Conversely take those $s$ indices and set $r_i=g_i-\operatorname{sign}(w_i)\min(\delta,h_i)$ on them. Leave all other rates fixed. This feasible witness attains $L_s$. Such marginals can always be realized by independent Bernoulli variables, though the expectation formula allows arbitrary dependence. Cross-hour constraints on the rates, such as exact bin calibration, would require a different feasible set.

Zero support returns $G(g)$. Full support subtracts every clipped coordinate reduction, recovering the [unrestricted uniform-error bound](../../checks/valuation_radius_protocol.md). Identical policies tie for every rate vector. Sorting costs $O(N\log N)$ time and $O(N)$ space per cap.

## Inverting the bound

At fixed cap, the first prefix sum at least $G(g)$ permits a tie or loss. The first sum strictly greater permits a loss. Include the empty prefix and report impossibility if none qualifies.

At fixed support budget, $L_s$ is continuous, nonincreasing and piecewise affine because the top sum is a maximum of finitely many continuous nondecreasing piecewise affine subset sums. If $G(g)\le0$, the radius to a nonpositive gain is zero. For $G(g)>0$, the following cases cover every support budget.

- If $L_s(1)>0$, no allowed error can erase the gain.
- Otherwise the first cap with $L_s(\delta)\le0$ is attained and gives equality. To find it, bisect with a positive lower endpoint and a nonpositive upper endpoint, recomputing the ranking at each step. Equivalently, split at clipping points and pairwise crossings of the reductions and solve the first affine piece that reaches zero.
- A strict loss is possible exactly when $L_s(1)<0$. In that case the infimum cap for strict loss is the **last** zero. Use a strictly negative upper endpoint for that search. Continuity excludes a loss at the last zero itself.

## A clipping plateau

Use two rows $(g,m,a)=(1/8,1/5,4/5)$ and $(1,1/8,1/2)$ with $s=1$. The center gains are $-3\log(4)/4$ and $\log(4)$. Therefore

$$
L_1(\delta)=\tfrac14\log 4-
\max\left\{2\log(4)\min(\delta,1/8),\ \delta\log 7\right\}.
$$

Moving the first rate to zero ties at $1/8$. That rate cannot decrease further. The second rate becomes the better target only after $\log(4)/(4\log(7))\approx0.17810359$. The entire closed interval between these caps gives a minimum of zero. Ranking by the absolute slope alone would keep selecting the first hour and miss the reversal.

For a different check, repeat $(3/4,1/4,3/4)$ on $N$ rows. Then $L_1=(N/2-2\min(\delta,3/4))\log 3$. Two rows permit a strict reversal above $1/2$, three permit only a tie starting at $3/4$, and four retain positive gain for the whole range.

## Reproduction

From the repository root, run

```sh
python3 -B research/growth_coordination_20261120/round_27/offline_20261228/theory/sparse_valuation.py
```

The Python 3.12 check compared the bound and its witness with exhaustive endpoint assignments for eight frozen panels and 442 combinations of panel, support budget and cap. The maximum observed absolute discrepancy was $8.88\times10^{-16}$ nats, below the $10^{-12}$ tolerance. Separate boundary checks cover the tie interval. These examples concern fixed forecasts and hypothetical marginal errors. They give no estimate of calibration in the field or of the frequency of such errors.
