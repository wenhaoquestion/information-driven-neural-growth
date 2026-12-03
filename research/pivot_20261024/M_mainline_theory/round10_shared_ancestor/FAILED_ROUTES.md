# M10 methods, limitations, and the successful change of scales

The final result is the genuine counterexample in THEORY.md. This record
preserves earlier attempts without calling a failed repair a lower bound.

## 1. A shared ancestor solves coarse extension, but not fine-pair compatibility

For a 1+5 ancestor S|O with O singleton, any low-risk three-cell partition
has two whole cells inside S. Merging them gives a two-cell extension of
risk at most R(P2)+R(S3). This supplied new complete-chain positive
branches when the affordable fine pair could be retained or inserted.

It does not force the pair to lie in the three-cell partition. In the
counterexample, the pair 23 crosses the nonsingleton blocks 12 and 345.
The independent middle witness already shares both the old three-cell
layer and the two-cell ancestor; the remaining obstruction is real.

## 2. Singleton-endpoint repair has an essential hypothesis

If one endpoint of a crossing affordable pair is a singleton at the
three-cell level, cross_pair.md proves a simultaneous repair of levels
three and four at additive cost at most that pair's gap. With singleton
O this gives one full chain of price at most 3t.

The final example has neither endpoint in a singleton three-cell block.
Extending that repair to all crossing pairs with a universal risk factor
would contradict the proved full-chain lower bound. The positive lemma
is retained with its actual hypothesis.

## 3. Positive four-atom modes do not settle the five-atom mode

four_atom.md proves a complete 2t bound in the four-atom residual when
the finest pair is the outside pair 56, and covers further central-pair
cases using the independent middle witness. These remain valid. The
counterexample belongs instead to the five-atom two-pair residual, with
outside O={6} and finest pair 23. No conclusion for that residual followed
from the already solved branch.

## 4. Do not reverse the coarse near-optimality inequality

The bound R(P2)<=tU2<=tR(P2_candidate) cannot be reversed to control the
candidate partition's risk from the old one. Nor does it justify assuming
that an apparently unbalanced shared ancestor is nonoptimal.

An earlier scale intuition suggested that an extreme tail buffer would
make the proposed shared ancestor much worse than a natural alternative.
That intuition did not yield a general theorem. The successful fixed
family takes L=e^{b^5}, while its internal logarithmic mass ratios have
scales b²,b³,b⁴. Every merge involving state 6 then costs at least
wL/b³, much more than the shared ancestor's we^{b³}b². The ancestor
12345|6 is therefore the actual unique flat-two optimum, not a surrogate
accepted under an unspecified larger threshold.

## 5. Existing entropy inequalities retain their hypotheses

M9's minority-label-mass inequality requires the stated ordering and
mass comparison before its coefficient can be treated as bounded. Its
same-half triple estimate contains sqrt(H R_all), which cannot be
replaced by a constant times a target risk without a scale comparison.
The present counterexample does not violate either accepted inequality.
No such missing comparison is inferred from posterior order alone.

## 6. The successful argument is an exhaustive dichotomy

The final lower bound does not require retaining the cheapest pair or
any flat optimum. If the exact-five layer retains 23, every three-cell
ancestor pays order wb³ against U3 of order wb². If it retains any other
pair, its own risk is at least order wb against U5 of order w. The explicit
alternative chain retaining 45 achieves the matching asymptotic price.

All actual flat denominators, all three adjacent prices, and the exact
shared-ancestor threshold are proved on this same source. This converts
the former local-crossing pattern into a genuine full-chain obstruction.

No numerical scans or rejected numerical cases occurred. The family
L=e^{b^5} and the six displayed masses/posteriors were fixed analytically;
all verification used entropy expansions and finite membership arguments.
