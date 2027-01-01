# Reconstruction and scope

[Protocol frozen before the new runs](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/1da3382ea3f63031c4e0d82741a263924978413f) · [276 input hashes](inputs.sha256) · [Decision arithmetic](decision.txt) · [Ordered check](verify.txt)

## From two paid predictions to one local optimum

At score 86, use the [released Gate moments](../221-mechanism/policy.csv) with no first report and plus contents at both addresses. For old levels a,b, sign masses P,Q and integrated gain coordinates U,V in a folded orbit, the two old visits contribute the residual

```text
(P+Q)(a²+b²) − 2[(a+b)U + (a−b)V].
```

For that code's released new policy with conditional costs x,y given positive and negative new sign, the half-copy term is

```text
[Px + Qy + (P+Q)(.86x + .14y)] / 2.
```

Add 6.605 once and the upper allowance of 0.0000002. This gives the common feasible reference on [page 3](paper.pdf#page=3). It works regardless of the map. A common optimum may replace its old and new rules at just this score. The affine endpoint argument ensures that this local test applies to every common tie.

## Test both charges and priors under a refit

- [measure.py](measure.py) starts with the [signed knots and earlier curves](../197-mechanism/sharpen.py). It takes the smallest lower value across the four types at each knot. Since the true unrestricted value is concave, chords between these lower values remain valid even when the preferred type changes. The largest plus versus free lower-knot difference in the possible range exceeds 105 millionths.
- [columns.csv](columns.csv) has 12 rows per mesh and first choice. The counts of unresolved boxes at terminal depth and the expectation of the reference repeat on each row for that calculation. The remaining columns after the orbit number are orbit totals. Divide by the orbit size to replace **one** ordered entry. The buy branch already loses with unrestricted contents. Other columns are blank there. Left and right test the two prior hypotheses on [page 5](paper.pdf#page=5). The full-range unpriced and 4,096 columns at the finer mesh happen to match the old frozen columns. The tilted columns change. Reusing those old margins would skip a necessary check.
- [prices.csv](prices.csv) gives the auxiliary fee b, the smallest gap K in millionths, the resulting lower bound at four, the corresponding mass floor for an unpriced optimum and a minimizing orbit. Values are exact fractions on the saved decimal inputs. Because the comparison holds on each old assignment, combining the unpriced inequality and a priced inequality always uses the same query probability. The proof includes fees even when neither map changes the address.
- [The earlier replay](../298-mechanism/replay.sh) reconstructs the frozen bound, feasible average gains and average upper. The score 86 exclusion itself uses no screen of competing off maps and no minimum required average saving. The 0.04 benchmark adds the earlier average comparisons. A mixture may dilute its use of a nonempty set, so the per-draw lower bound must be multiplied by its probability of doing so.

## Complete avoidance

1. Fold the calibration labels into the signs and magnitudes of their sum and difference. In fifths, representative (a,b) is restored for signs s,t as ((s(a+b)+t(a−b))/2, (s(a+b)−t(a−b))/2). Four equally likely sign sectors map a representative to its two or four ordered members. Orbits are indexed from zero.
2. [sector.cpp](sector.cpp) uses the earlier integration primitives. In the affected sector, remove the actual forbidden entry from all 36 actions before ranking tentative prices on each rectangle. Integrate each remaining action's surplus for each chord, then take its largest integral. Allow independent choices on each sector for a lower bound. [sectors.csv](sectors.csv) contains the reference expectation and **ordered** columns in lexicographic order on the six by six grid. No orbit division applies here. The row marked −1 restores every action.
3. [witness.py](witness.py) calls the [released assignment integrator](../221-mechanism/assign.cpp). A large bias suppresses the forbidden representative, with its zero assigned mass verified. On cells of zero numerical mass use the first permitted action. Each actual missing pair requires that branch on a fraction 1/n of the sign sectors, where n is its orbit size. The other sectors keep the ordinary fit. The decoder always duplicates plus. The new encoder uses Gate's original policy for the code it actually receives, without the sector or the missing action as a message.
4. [avoid.csv](avoid.csv) gives the ordered member's ordinary mass, the number of cells for its exclusion branch, the bill with this member absent, and the probability and paid bill for a legal partial response at four. Bills here include both old visits and precede numerical allowances. The tiny nominal movement at four is illustrative. The [strict result](paper.pdf#page=7) uses the connected calibration plane.
5. [deletions.csv](deletions.csv) reports the initial and sector floors, final lower and feasible upper in millionths above the same Gate upper. Each lower is capped by the first-report alternative. The [decision](decision310.py) compares competing classes before changing the reference to the actual common optimum. [verify310.py](verify310.py) checks the 36 cases and all six pairs among the four surviving candidates. Its second feasible rule uses [unpooled boxes](../221-mechanism/grid.cpp) with separate axis arithmetic. Its upper of 54.952 above the reference is sufficient to distinguish orbit 8 independently of the tighter construction. The two checks share lower integral inputs.

## Closest comparisons

[Dwork et al., Theorem 2](https://arxiv.org/pdf/1707.06613#page=9) minimize a monotone joint loss in a decoupled class. [Joren et al., requirement R2](https://arxiv.org/pdf/2302.03874#page=3) describe a baseline for opting out. [Zhao and Ni, page 1](https://arxiv.org/pdf/2609.14299#page=1) examine stopping and acquisition order under a fixed predictor. The relevant assignment comparison in [Chou, Lookabaugh and Gray, equation 3](https://web.stanford.edu/class/ee398a/handouts/papers/Chou%20-%20EC%20VQ.pdf#page=4) puts an index price in the encoder. Here the price changes a representation that predicts twice. The new prior can change along with it. The calculation checks when even disclosing the representation to the decoder cannot help.

## Cost and limitations

A single-thread replay from a clean archive of the study and its pinned inputs took 26.31 seconds elapsed, 24.70 CPU seconds and about 247 MiB peak resident memory. It included compilation, the preceding numerical replay, the new calculations, the figure and checks of PDF text and links. It excludes exploration and regeneration of earlier continuous inputs. The [numerical allowances](paper.pdf#page=10) remain assumptions. All calculations are offline. There is no sampling, forecast or evaluation on held data.
