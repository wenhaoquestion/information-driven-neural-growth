# Can fresh audits replace disclosure for every decision?

The registered calculations at eeb52bbfca7d5a60d806768be64d751211320896
give strict improvements over one perfectly disclosed world with two
or four independent audits, depending on refitting. This supplemental
check was motivated by those results. The original protocol stays fixed.

Use the same public laws, costs and observations. First compare the
two-audit experiments for a weighted purchase decision. Relative to
always keeping, divide Bayes savings by the weight on L times A. Test
relative wrong-action weights H to L of 1 and 3/2. Algebra suggests
opposite rankings. A common weak ranking refutes this prediction.

More generally ask for a randomized function of n independent audits
that emits I with probabilities 5/8 under L and 7/8 under H. If it
exists, every policy using one device can be simulated by generating
its audits conditional on that emitted world. For n = 0 through 64
in increasing order, maximize H acceptance at L acceptance 5/8 by
sorting H/L ratios, randomizing uniformly within the cutoff. Stop at
the first maximum at least 7/8. Equality suffices. If no crossing
occurs report the lower bound. Verify the boundary and its predecessor
independently by a dual inequality and check the mixing probabilities.
No target count assumed. This is an exact calculation about the
observation channel. It uses no further outcomes or external computation.
