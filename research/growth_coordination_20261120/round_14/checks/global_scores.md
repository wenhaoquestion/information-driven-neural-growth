# Exhaustive scoring of a four-block search window

The shared solver ranks every legal state with zero, one or two distinct signed pairs. It computes one historical objective per state from the original bases and the four released blocks. With 66 physical pairs, the controlled dictionary has 34,585 states. With 355 physical pairs, the public dictionary has 1,006,781 states. The global winner minimizes cumulative historical loss rounded to ten decimals, then the number of entries, then the sorted tuple of original entry IDs. [Supplementary registration](global_search.md) · [Matched policies and dictionary](../BRIEF.md) · [Implementation](global_scores.py)

## Calling the solver

```python
from global_scores import Dictionary

d = Dictionary(pairs)                        # Registered pair order and zero-based feature indices.
b = d.rows(q, z, y, valid=None)             # Interior probabilities and primitive signs in {-1,+1}.
b = d.grouped(q, z, negative, positive)     # Alternative for groups with identical q and signs.
w = d.window([b0, b1, b2, b3])              # Four most recent released blocks, including empty ones.
global_min = w.best()
local_min = w.best(incumbent=S)             # Includes the current canonical state S.
global_immediate_state = global_min.state
local_immediate_state = (local_min.state if local_min.rounded_loss < w.rounded_loss(S) else S)
```

Supply the original q for each row. The caller owns the release clock and any prospective gate. Grouped input supplies nonnegative integer outcome counts. One q and feature pattern can represent many rows, including rows with opposite labels. An empty block can be made with an all-false validity mask or zero counts. All four positions remain in the window. States are tuples of nonempty full IDs, with `()` for empty. For physical pair number $j$ starting at zero, the four IDs $4j+1$ through $4j+4$ represent offsets −1, −0.5, +0.5, +1. Unordered physical pairs use feature indices $i<j$ and retain the caller's original dictionary order. Distinct IDs with identical effects remain candidates.
 
A winner exposes `.state`, `.loss` (direct stable binary64 sum), `.rounded_loss`, `.contenders` (states in the numerical recheck band), `.ties` (states attaining the winning rounded loss), `.decimal_rechecks` and `.refinement_changed` (canonical winner changed after rechecking). For a particular state, use `w.fast_loss(S)` for its four-corner score, `w.loss(S)` for its direct score, and `w.rounded_loss(S)` for its adjudicated ranking value. The dictionary provides `encode` and `decode` for the packed array `w.scores`. Equal rounded minima can give the registered local arm and the supplemental global arm different service decisions, as the example shows.

## Exact objective and numerical checks

For original logit $h$ and an offset $u$, a group contributes $L(u)=n_0\log(1+e^{h+u})+n_1\log(1+e^{-h-u})$. The solver evaluates both stable softplus terms at each of nine half-step offsets from −2 to +2. For the two-term model, let $X$ and $Z$ be the two physical pair-product signs. The four values $L(a x+b z)$ at $x,z=\pm1$ determine the constant, first-sign, second-sign, and sign-product coefficients. Each coefficient is one quarter of the signed sum of the four corner values. Summing the constant over groups, projecting each linear term onto the pair signs, and computing the sign matrix's weighted Gram matrix gives the summed loss of every pair-pair combination. The three unordered positive amplitude combinations are $(0.5,0.5)$, $(0.5,1)$ and $(1,1)$. Swapping the two linear projections handles reversed amplitudes. Flipping a term's sign also flips its interaction coefficient. Singles use two corners. Combining block summaries preserves the total over every valid row, including multiple observations of the same grouped cell. [Registered four-corner identity](global_search.md)

The implementation directly rescores every candidate within one ranking quantum plus twice a conservative binary64 error allowance of the lowest expanded score. For a block with $R$ counted groups and $M=\sum(n_0+n_1)(3+|h|)$, the allowance is $64\epsilon(R+8)(M+1)$, using binary64 machine epsilon. Near a decimal half-step it recomputes the Bernoulli sum using the exact supplied binary64 q values and 60-digit decimal arithmetic, then rounds half-even. The direct binary64 loss is reported alongside the adjudicated ranking value. The band is a numerical safeguard for these finite dictionaries and counts. The code supplies no interval-arithmetic certificate for every platform's logarithm or BLAS implementation. A change in selected identity after direct refinement is exposed to the calling analysis.

The finite check uses a separate 65-digit calculation of Bernoulli probabilities from odds, an independent state enumeration and set-difference edit distances. It checked every score and all 273 local neighborhoods across five dictionaries/windows in both raw and grouped form. The largest absolute discrepancies were $3.56\times10^{-15}$ nats for expanded scores and $1.78\times10^{-15}$ for direct sums. All rounded scores, winners and counts of ties agreed. A three-way alias tie selected IDs (4, 8). On four empty blocks all 25 states tied and the global choice was empty. Another fixture gave a nonempty state slightly lower unrounded loss while the rounded tie selected empty. A constructed decimal half-step exercised the high-precision path. These checks use small fixtures only. Run the repository virtual environment's Python on `global_scores_fixture.py` to reproduce them. [Fixture code](global_scores_fixture.py) · [Numerical output](global_scores_fixture.json)

## Resources charged to this method

Let $P$ be the number of physical pairs, $T=P(P-1)/2$, and $R$ the number of positive-count groups in one released block.

| Stage | Logical work and numeric storage |
|---|---|
| Release block | $RP$ physical sign products, $18R$ scalar softplus values, $8RP$ linear projection terms, and three full weighted $P\times P$ products with $3RP^2$ dot-product terms. Grouping a raw panel before this call requires a separate pass. |
| Keep one released block | Numeric arrays occupy $R(P+96)+80P+24T$ bytes on this binary64/int64 implementation. They retain original q, counts, pair signs and shifted losses for direct checks as well as corner summaries. |
| Construct a four-block window | Sum each retained projection across four blocks. Calculate $16T$ two-term candidate values plus $4P+1$ single and empty values. The packed binary64 score array occupies $8(1+4P+16T)$ bytes. |
| Rank and refine | Global selection scans $1+4P+16T$ scores. A local search sees $1+4P$, $8P-3$, or $8P-7$ states for incumbents of size zero, one, or two respectively. Each direct candidate recheck visits all counted groups in the four blocks. Large tie sets can make the direct pass expensive. Four empty blocks admit an immediate exact tie decision. |
| Other allocations | The dictionary owns its integer indices. The block calculation uses a floating-point sign matrix, a weighted copy and a full Gram result. Window construction needs summed projections and intermediate vectors. Ranking needs a mask and contender indices. Decimal caches, local-neighborhood arrays, object overhead, caller history, input grouping, prediction, and forecast receipts require separate accounting. |

The packed window score arrays occupy **276,680 bytes** for the controlled dictionary and **8,054,248 bytes** for the public dictionary. A strict rolling implementation needs four released block summaries and can reuse each until it leaves the window. Caching every historical block or every scored window has a larger retained cost. Sharing an identical window between global and local retrospective diagnostics avoids duplicate arithmetic in the audit. An operational comparison charges each method for the computations it needs when run on its own. `d.cost`, `b.cost` and `w.cost` expose logical work counts and selected array payloads. Window counters accumulate across queries. Peak process memory, interval timings and complete live policy costs require measurement by the deployment adapter. [Implementation](global_scores.py)
