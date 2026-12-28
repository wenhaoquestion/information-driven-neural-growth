# How much can one split buy?

[Paper (8 pages)](paper.pdf) · [LaTeX](paper.tex) · [Issue 11](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/11) · [Frozen protocol](PROTOCOL.md) · [Exact results](results.json)

A state may have other consumers. Preserving every distinction means the old
label must be decodable from the new one. What fraction of the next state's
value survives this constraint? This is a question about compatible optima,
given the full law. It can be asked before choosing a learning algorithm.

**Answer for a finite ordered scalar code with squared loss.** For every
globally optimal starting partition, the best split saves strictly more than
one fifth of what unrestricted redesign can save. The infimum is one fifth.
Theorem 1 covers ties. Section 4 gives unique optima approaching the limit,
and a continuity argument extends sharpness to equal weights. The state
charge is shared. Search and reassignment are free in the comparison.

At split gain one, every price from one up to but excluding five admits two
instances with identical centered data in every current cell and opposite
decisions about paying for redesign. Staying put wins a tie. Absolute cell
positions distinguish the instances. Strict nearest-centroid stability even
with vanishing relative suboptimality gives no positive uniform fraction for
gain from the current partition. This last comparison includes repair of the
old error. No result here licenses repeated greedy growth, neural training,
unobserved conditional means or general vector outputs.

## Reproduce from this directory

Python 3.12.3, standard library only. No downloads or data files are needed
for the checks. Use fresh output so the original receipt stays intact.

```sh
set -eu
out=$(mktemp -d)
python3 check.py --only sharp > "$out/sharp.json"
cat "$out/sharp.json"
python3 check.py > "$out/results.json"
cmp results.json "$out/results.json"
python3 figure.py > "$out/figure.tex"
cmp figure.tex "$out/figure.tex"
cp paper.tex "$out/"
(cd "$out" && SOURCE_DATE_EPOCH=1798416000 tectonic paper.tex)
```

Tectonic 0.17.0 with its LaTeX bundle builds the paper. The time constant
fixes the PDF metadata to the date of the note. Figure 1 uses the saved
fractions, with rounding only for plotting. The PDF is supplied for readers
without TeX.

* The smallest decisive command is `python3 check.py --only sharp`. The last
  case has 12,754 pairs, compatible gain 1, unrestricted gain 499/100,
  and 25,506 strict triple checks. The code uses pairwise squared distances
  and exact radical comparisons. The step from triples to every interval is
  proved in Section 4. The large examples are certificates, not exhaustive
  searches over all partitions.
* The grid covers 10,920 inputs, 599,184 interval partitions, 12,518 tied
  input and budget combinations, 79,984 optimal starts and 242,420 extra
  cuts. All 28,720 unrestricted partitions for the inputs of size at most
  five were also evaluated. The largest grid ratio is only 187/84.
* In the stable control, a dynamic program computes the optimal endpoint
  at the next budget. The ratios at 2 and 5 pairs stay below five. Those
  at 10 and 50 reach 991/100 and 124951/2500, defeating the stability
  alternative. All frozen checks passed. No stochastic inference is used.

## Prior work and mathematical audit

The question was fixed before consulting parallel solutions. We considered
zero-error communication, exact successive refinement and preservation of
marginal value. [Ray et al., Lemma 1](https://people.eecs.berkeley.edu/~alanmi/publications/2012/date12_lut.pdf#page=2)
already gives the binary interface width from column multiplicity.
[Charvin et al., Definition 5](https://doi.org/10.3390/e25091355) concerns
jointly compatible bottlenecks. The marginal question remains meaningful
when exact refinement fails.

The targeted search covered tree-structured quantization, best-leaf
growth, bisecting k-means, successive refinement, the price of hierarchy,
submodular cuts, fixed-link paths and adjacent distortion improvements,
including searches for a factor of five. Section 7 gives the primary
references inspected and the comparison. The closest ingredients are
[Nobel's splitting rule and Theorem 2](https://nobel.web.unc.edu/wp-content/uploads/sites/13591/2017/01/recptn_new.pdf#page=9),
[Bateni et al., Theorem 6](https://proceedings.mlr.press/v97/bateni19a/bateni19a.pdf#page=4)
and [Aggarwal, Schieber and Tokuyama, Lemmas 4–6 and Application V](https://doi.org/10.1007/BF02574380).
The convex cut argument gives a factor of k directly. The path exchange is
known. We found no sharp adjacent-gain comparison in these sources.
The proposed contribution is the mass constraint across successive triples,
the barrier proving the strict constant and the matching family. This is
a bounded search, with no claim of priority.

Three related repository results clarify the difference.

* [General losses](../../../manuscript/general_losses.tex) measures a
  hierarchy's excess distortion relative to each optimum. Even for the
  sharp family here the compatible distortion ratio tends to one.
* [Adjacent-deficit localization](../../pivot_20261024/M_mainline_theory/GENERAL_LOCALIZATION_PROOF.md)
  preserves two flat values on a subset of size at most twice the deficit.
  In the sharp family that size is the whole input. The question here
  fixes **any** starting optimum and compares gains.
* [The fixed-current chord construction](../../pivot_20261024/R_paid_structural_recourse/round20_uniform_full_quarter_power/THEORY.md)
  uses compatible path geometry and allows paid movement. The split here
  keeps every old distinction. The path reduction and diminishing cut
  gains are prior ingredients in this repository as well.

The author-side mathematical challenge examined tied optima, the direction
of the prefix and suffix exchanges, crossing signs, and whether triple
checks suffice. Independent derivations within discovery included a second
barrier using cubic mass fractions. The paper uses the simpler linear proof.
The equal-weight limit, price ambiguity and padding argument are analytic
extensions beyond the frozen computations. No separate numerical confirmation
is claimed for them. A useful independent check is to derive (3) without
assuming uniqueness, then reconstruct (8) for three consecutive sites using
the variance formula. The designated project checker is **review**.
