# When should a learner pay to change its structure?

**December 28, 2026 · [Lead issue #7](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/7)**

The [owner resumed offline research](../../STATUS.md). Follow the [open research mandate](../../../../RESEARCH_TASK_EN.md). The most useful next result would distinguish **needing a different representation** from merely needing a better update, more observations or more compute. A learner can improve its own objective by construction and still pick the wrong intervention. Keep the fixed bank in the trial. Round 27 remains incomplete.

## Independent routes

| Route | What would change the decision? |
| --- | --- |
| [Discovery #11](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/11) | Pursue an alternative formulation if it yields a testable separation or refutes a premise. Retire claims already implied by the closest theorem. |
| [Theory #12](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/12) | Find what the retained state identifies about a paid edit. If indistinguishable situations favor different edits, isolate what additional observation resolves them. |
| [Mechanism #13](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/13) | Compare against a retrained or adapting fixed structure on the same information and horizon. Charge for search and service. Drop a growth advantage that disappears under a cheaper control. |
| [Formal #14](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/14) | Price reuse and off-grid hinges for exact scalar ReLU interpolation. Check where the price assumption is needed. Keep fitting and generalization separate. |

Two concrete precedents constrain novelty. [Wu, Wang and Liu, Theorems 2.2–2.3](https://papers.neurips.cc/paper/9250-splitting-steepest-descent-for-growing-neural-architectures.pdf#page=4) already give a second-order local criterion for splitting a smooth unit, including an optimal opposite pair along a negative minimum eigendirection. [GradMax, equations 7–11](https://openreview.net/pdf/217711e1fabb5f74caa7140f98b25bb2d847e75b.pdf#page=4) already selects new weights for gradient magnitude while preserving current outputs under its initialization assumptions. Neither local criterion by itself compares future losses after charging a fixed learner and a growing learner for what each observes and computes.

## What do local split gains forget?

**Coordinator result connecting #11 and #12.** Even knowing the gain from **every** binary split of each old cell can leave the best purchase decision unidentified. The missing information in this example is the direction of residuals around each cell mean. This can matter even when the current representation is globally optimal.

### Observation and decision

There are at least $k+1$ named inputs with positive weights $w_i$ and scalar regression targets $y_i$. An encoder groups them into $k$ nonempty cells. The readout refits each cell to its weighted mean, minimizing the **sum** of weighted squared errors. The system can keep this globally optimal encoder or pay $c$ to use any $k+1$ cells, including reassignment across old boundaries. It buys if and only if the loss decrease $D$ exceeds $c$. The system knows the old partition, named weights, old means and all within-cell binary split gains, with the subset names. It does not know target order, child means or signed residuals. Its only additional query returns the sign of one named input's deviation from its old mean. There is no estimation noise or charge for computation.

**Claim.** One such query per nonconstant old cell suffices. For every even $k$ there are instances requiring all $k$ queries in the worst case for any always-correct deterministic strategy, even with $c$ fixed across all indistinguishable instances of that size.

**Upper bound.** In an old cell of weight $W$ and mean $a$ put $r_i=w_i(y_i-a)$. Splitting off a nonempty proper subset $S$ of weight $u$ reduces error by

$$
\left(\frac1u+\frac1{W-u}\right)\left(\sum_{i\in S} r_i\right)^2.
$$

Indeed, the two mean shifts are the residual sum divided by $u$ and its negative divided by $W-u$. Sum their weighted squares. Thus singleton gains recover every $r_i^2$ and pair gains recover $2r_ir_j=(r_i+r_j)^2-r_i^2-r_j^2$. For a two-input cell the pair sum is already zero. A singleton cell has zero residual. Pick a nonzero pivot in each nonconstant cell. Its sign now fixes the entire vector by the products with that pivot, recovering all targets and hence the purchase decision. Flipping all signs in any cell preserves the summaries. Whether the old optimum survives such a reflection needs a separate argument.

### A family in which each sign can matter

Take integer $m\ge3$, $t=1/m$, weights $(m,1,1,m)$ and targets $(-1-t,-t,t,1+t)$. The first two and last two names form the old cells. Their means are $\pm a$ with $a=m/(m+1)+t>1$. Independently reflect either cell about its mean, keeping names and weights fixed. All four worlds have the same observations. Each cell costs $B=m/(m+1)$ in squared error, also the best local split gain. Charge $c=3B/2$.

For two groups of weights $u,v$, merging adds $uv/(u+v)$ times their squared mean difference, by expanding the squares. For the proof, it suffices to consider intervals in **target order**. Assigning to nearest fitted means with ties going to the leftmost center cannot increase error and gives intervals. Split any intervals as needed to restore the requested cell count without increasing error. The learner lacks this order.

* **Two cells.** Each old pair stays on its own side of zero. Its nearest absolute target is $t$ before reflection and $d=1+t-2/(m+1)>t$ afterward. A competing interval cut fits a triple and a singleton. The triple adds to one intact pair at least $(m+1)(a+t)^2/(m+2)>B$ since $a+t>1$ and $(m+1)^2>m(m+2)$. Hence the old pairs attain the optimum $2B$.
* **Three cells.** Merge just one adjacent pair. Each old pair costs $B$. With neither cell reflected, the middle pair has weights 1 and 1 and costs $2/m^2$. With one reflected it costs $B(d+t)^2>B$ since $d+t>1$. With both reflected it costs $2md^2>B$ since $d>1/2$. Thus $D/B$ is $2-2(m+1)/m^3>3/2$ in the first case and exactly 1 otherwise. The first ratio tends to 2, the upper bound from the entire old error in this family.

For $k=2b$, use $b$ such blocks translated by $10j$ for $0\le j<b$. A single extra cell goes to the block with the greatest gain. To see why, split any proposed cells at block boundaries. Each extra piece created saves at least 18 by the merge formula, as block targets lie within 2 of their offsets and all weights are at least 1. A block given just one cell pays an excess $2(m+1)a^2>8$ over two cells. A block given three or four saves at most $2B<2$ in total. If splitting added $h$ cells and $q$ blocks received just one, then at most $h+q$ extra cells beyond two per block are available at the old budget, or $1+h+q$ at the new budget. After allowing the best single gain at the new budget, the other gains are bounded by $2(h+q)$, less than the penalties whenever $h+q>0$. This proves both the old optimum and the allocation of the extra cell.

Buy exactly when some block has **both** cells unreflected. A sign query reveals one cell's orientation. For each block, an adversary answers the first distinct cell as unreflected and the other as reflected, answering repeats consistently. Until all blocks are finished there are completions requiring opposite decisions. This proves the lower bound. A query allowed to aggregate across cells could change the result. Even a single binary answer encoding the purchase itself would suffice. The theorem concerns access to local signs.

**Prior work and limits.** [BIRCH, Definition 4.1 and Theorem 4.1](https://dsf.berkeley.edu/cs286/papers/birch-sigmod1996.pdf#page=3) gives additive counts, sums and sums of squares for merging intact groups. Our integer weights can be read as multiplicities for those summaries, which also coincide under reflection. The reconstruction uses ordinary real polarization, related to relative phase recovery in [Alexeev et al., §2](https://borisalexeev.com/pdf/phaseless.pdf#page=2). The adversary is the elementary decision tree argument for an OR of disjoint ANDs. The contribution here is realizing that decision inside optimal weighted regression while preserving every local split gain. This is a constructed separation under exact observations. It establishes no priority, finite-sample reliability or neural training advantage.

<details>
<summary>Reproduce the exact challenge with Python 3.12</summary>

[Design and predictions before enumeration](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/7#issuecomment-8153776479). Run the block with Python assertions enabled. For each of four one-block masses it tested four orientations and all 7 two-cell and 6 three-cell partitions. For two blocks at $m=3$ it tested all 16 orientations and all 1,701 four-cell and 1,050 five-cell partitions. All 32 cases passed. The enumeration uses named inputs without restricting to intervals.

```python
from fractions import Fraction as F
from itertools import product

def partitions(n, k):
    if n == k:
        yield tuple((i,) for i in range(n))
    elif k:
        for p in partitions(n-1, k-1):
            yield p + ((n-1,),)
        for p in partitions(n-1, k):
            for i in range(k):
                yield p[:i] + (p[i]+(n-1,),) + p[i+1:]

for b, m in [(1,3),(1,4),(1,8),(1,32),(2,3)]:
    t, k, w = F(1,m), 2*b, [m,1,1,m]*b
    old = tuple((i,i+1) for i in range(0,2*k,2))
    options = [list(partitions(2*k,j)) for j in (k,k+1)]
    ref = None
    for flips in product((0,1), repeat=k):
        y = [10*h+x for h in range(b) for x in (-1-t,-t,t,1+t)]
        def mean(c):
            return sum(w[i]*y[i] for i in c)/sum(w[i] for i in c)
        for c,f in zip(old,flips):
            if f:
                a = mean(c)
                for i in c:
                    y[i] = 2*a-y[i]
        costs = {}
        def loss(p):
            for c in p:
                if c not in costs:
                    a = mean(c)
                    costs[c] = sum(w[i]*(y[i]-a)**2 for i in c)
            return sum(costs[c] for c in p)
        opt, new = [min(map(loss,q)) for q in options]
        summary = [(mean(c),costs[c]) for c in old]
        if ref is None:
            ref = summary
        assert ref == summary and loss(old) == opt
        B = max(costs[c] for c in old)
        high = any(flips[i:i+2]==(0,0) for i in range(0,k,2))
        assert (opt-new)/B == (2-F(2*(m+1),m**3) if high else 1)
        assert (opt-new > 3*B/2) == high
    print(b, m, 2**k, [len(q) for q in options])
```

</details>

## Round 27 evidence

The four follow-ups use base `d22f1a9b331c6758cfc2ac85e2a341c91a8c0d06`. They were chosen after earlier results were public. Keep the [registered design](../BRIEF.md) unchanged. Gains below are **menu loss minus allocator loss** in nats on matched hours. Positive favors allocation. The sole independent reviewer checks the exact revisions separately from the coordinator's checks.

| Issue and revision | What survives the check | Decision |
| --- | --- | --- |
| [#3](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/3) · [PR #9](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/9) · [theory](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/7abdf0e681eef2b77aa5e4f4c17d3263d4bda508/research/growth_coordination_20261120/round_27/offline_20261228/theory/README.md) | For fixed forecasts and independently movable marginal rates, subtract the largest *s* attainable reductions after clipping. In the two-row example the minimum first ties at 0.125 and stays zero through log(4)/(4 log(7)) ≈ 0.178104. | Keep the boundary example. Retire raw slope ranking and any automatic inference of strict loss at the tie. |
| [#4](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/4) · [PR #10](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/10) · [field](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/2fca49ccd457d778c18ffa4a63f021884234b271/research/growth_coordination_20261120/round_27/offline_20261228/field/README.md) | A common four-hour completion reverses both Broadway clocks. Three can reverse delayed alone. | Reject a robust full-audit win. The missing labels and their likelihood remain unknown. |
| [#5](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/5) · [PR #8](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/8) · [preflight](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/a399dcb1c2c7b6c4a4ab051d18bd52ea283be51b/research/growth_coordination_20261120/round_27/offline_20261228/preflight/README.md) | The [issuance manifest](../prototype/results/issuance.json) matches the pause digest and all four archive hashes match. Four strata × 24 seeds register 96 streams. | Retain this transfer check. Byte integrity establishes neither internal content nor score validity. |
| [#6](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/6) · [PR #16](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/16) · [synthetic](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/3c66b92c313a0a3e0f8023bba9e602ca7166388e/research/growth_coordination_20261120/round_27/offline_20261228/synthetic/README.md) | At full support a per-rate error of 0.000664687040 allows a tie on both rare panels. The near-uniform policies coincide at every rate. | Retain the reversed law as a negative control. The same issued forecasts can win or lose under different laws. |

**Frozen grid and exploratory scan.** On each 64-hour rare panel the seven registered support budgets were 1, 2, 4, 8, 16, 32 and 64. The later scan over 0–64 found the first gain below −10⁻¹² nats at **42** changed rates for a cap of 0.001 and **4** for 0.01. One fewer stays positive in each case. The sparse errors are centered on the grower. The registered reversed law changes all 64 rates outside those caps and turns +0.0001676731 into −0.0006056960 nats. Both policies have the same top-six risk allowance. On the rare panels the allocator adds 54 threshold steps and 52 dual steps to a menu comparison requiring 55 subset root steps. These are solver counts. The four rates in this scan have no connection to the four missing Broadway labels.

**Why stop at sensitivity?** The selection step in #3 is the integer-budget case of [Bertsimas and Sim, Proposition 1, equations 5–6](https://www.mit.edu/~dbertsim/papers/Robust%20Optimization/The%20price%20of%20Robustness.pdf#page=3). At a fixed error cap, each coefficient of the budgeted linear problem is the absolute log-odds difference times the feasible adverse rate movement. This prices errors around fixed forecasts. It gives the learner no signal about which errors occurred.

**Coordinator checks.** I matched the [pause digest](../prototype/PAUSE_CHECKPOINT.md) before reading the manifest and checked only the four named issuance archives as bytes. I also recomputed the plateau and summed the [released Broadway](../evaluation/broadway_2019/RESULTS.md) endpoints by physical timestamp. Keep 2,976 measured hours fixed (+0.177332 delayed, +0.100646 prompt). Of 1,199 missing hours, 455 affect the comparison and 744 are neutral. Assign busy to 17:00 Seattle time on September 4 and 23 and October 7 and 19, 2020, and quiet to the other 1,195. Gains on all 4,175 hours become −0.255633 delayed and −0.097651 prompt. Even the worst prompt total with at most three busy readings is +0.003850. This proves minimality for a common **binary completion**. The rate changes in #3 and #6 instead price **expected loss**.

## Handoff

The [independent review of #8](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/8#pullrequestreview-6531840015) confirmed file integrity. [Review #9](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/9#pullrequestreview-6531849611) confirmed all 442 constructed cases and the plateau. [Review #10](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/10#pullrequestreview-6531860721) matched 2,400 single-clock minima and the shared witness. [Review #16](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/16#pullrequestreview-6531888815) matched the policy hashes, seven radii and both crossings. My clean rerun of the linked synthetic script with Python 3.12 and NumPy 2.3.5 matched the [reported crossings](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/6#issuecomment-8153710084) and produced SHA-256 `54416dbfde061b470be1da8b3be1252cde56a01dab468ab10d01ef1b505166f6` on standard output.

Leave original ledgers, [partial assessment](../prototype/PAUSE_CHECKPOINT.md) and [interrupted field replays](../evaluation/PAUSE_20261202.json) intact. The controlled assessment, independent reconstruction, clean replay and both transfer receipts remain outstanding. No new field run, live forecast, settlement, recurring check or merge follows from this handoff.
