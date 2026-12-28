# Test frozen for issue [#14](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/14)

The [mission](../../../RESEARCH_TASK_EN.md) asks which change the learner can justify from its observations. Here the learner sees all integer labels at inputs 0 through n+1. It must interpolate them, with a free integer affine skip and an arbitrary finite sum of right-facing signed ReLUs. No holdout, stochastic experiment or forecasting claim is involved.

## Class and charge

Site i denotes sample i+1. A unit at site i uses integers a,b with a nonzero and b either zero or of the same strict sign. With s the sign of a, the unit at input x computes

    s ReLU((|a| + |b|) (x − i − 1) − |b|).

Thus b=0 places the knot on the grid and otherwise the knot is in the next open gap. Sites are nonnegative, and knots past the observation horizon are allowed. Repetitions, overlaps, cancellations and refitting are allowed. Prices per unit are nonnegative integers c[i] on the grid and g[i] in the gap, with g[i] at least max(c[i], c[i+1]). Reusing a refittable grid hinge costs zero at its site. Charge no search, memory or training time. Compare incremental price at zero squared error on exactly the same samples.

## Decision and falsifiers

For each i from 0 through n−1 compute d[i] = y[i+2] − 2 y[i+1] + y[i]. Price the grid-only comparator by buying one unit at each nonzero site. The proposed rule takes a cheapest partition of these nonzeros into singletons and adjacent same-sign pairs. A singleton costs c[i] and a pair starting at i costs g[i]. Minimize over prefixes, skipping zeros and preferring the final singleton on a tie. Test whether the resulting cost is attained by an actual network and lower-bounds **every** exact network in the class. A cheaper fit, an unrealizable construction or a proof gap defeats certification. Separately test the unit-price count of one unit per two sites rounded up in each uninterrupted same-sign run, as in [Debarre et al., Theorem 4](https://arxiv.org/pdf/2003.10112v3).

## Checks

* Use the repository's Lean 4.34.1 version, core only. Check the universal result, neuron/sample bridge and dependencies of the public theorems. Reject placeholders, added axioms, native evaluation as proof, build warnings and errors. Repeat from a clean source copy.
* Enumerate all d of length 0 through 6 over {−1,0,1}, using y[0]=y[1]=0. Compare prefix costs against exhaustive partitions and evaluate the constructed ReLUs at every input. Include unit prices, free reuse at even sites (other sites and gaps cost one), heterogeneous c[i]=1+(i mod 3) with g[i]=max(c[i],c[i+1]), and g[i]=c[i]+c[i+1] with the same heterogeneous c. Check strict savings and ties against grid-only, the uniform count and the tie rule. Keep zero-length and all-zero examples.
* Outside the price premise, search for a cheaper cancelling fit using up to two gap units on three sites, each with signed magnitudes in {1,2}, grid price 3 and gap price 1. Compare exact price with the partition rule and report a witness or failure to find one.

Only public mathematics and synthetic integers enter the test. The target is a replication and a weighted extension. It makes no priority claim.
