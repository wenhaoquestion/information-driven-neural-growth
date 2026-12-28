# What is a repeat observation worth before opening a route?

Round 001, [issue #25](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/25).
This protocol follows algebraic exploration. No numerical examples have
been run. All inputs below are synthetic laws. There is no held sample,
field replay, cost fitting, random seed or dependence on earlier experiments.

## Observation and decision contract

The buyer knows the following two alternatives, each with prior 1/2.
Under H0 the signs Z are independent and fair. Under H1, each history starts
with an independent fair sign S. It flips at each transition with probability
(1-r)/2. Z equals S times independent sign noise of mean d. The same world
generates every history. Nothing reveals the hidden signs or the world.
Independent fair signs X give Y = XZ. A probe buys the next (X,Y) on one
chosen archival history. It reveals Z and an irrelevant coin. Interleave
prefixes adaptively or start fresh. Each history permits at most m probes.
There is no skipping or calendar delay. Each purchased pair costs lambda.

After stopping, commit to keep or open a route for a fresh two-example
task. Both can use the whole record and the first fresh pair for arbitrary
updating. Only the paid route can read the second X. Predict the second
Y under squared error on signs. Pay c = a²/2 for the route where a = d²r.
This price is fixed from the public pair of laws. Keep at equality.
Opening the route never reveals the world. Also compare to granting the
second X to an equally adaptive fixed learner for free.

The main population quantity is the supremum price per probe giving
strict improvement over the best no-probe policy under the prior. Also
assess the separate sample requirement to attain both testing errors at
most epsilon, 0 < epsilon <= 1/4. Outside the finite checks allow any
randomized policy of finite expected length in both worlds.

## Predictions and falsifiers

For 0 < d <= 1/2 and 0 < r <= 1 set

    H = min(m-1, 1/(1-r²), 1/d²),   I = d^4 r² H,

with an infinite middle term at r=1. Predict no information for m=1,
and orders log(1/epsilon)/I for testing and a² I for the critical price
when m>=2. An admissible policy with lower sample order, null-to-alternative
transcript KL exceeding 4 I times expected null probes, or a strict
improvement at lambda >= 4 a² I refutes the respective necessity claim.
Failure of the proposed independent-block rule to attain the stated order
challenges sufficiency. No route can beat the same evidence and predictor
with free access. At r=0 the two laws and service values coincide.

For finite horizon n, predict that the largest likelihood ratio comes
from packing as many full histories as possible plus a remainder, all
signs aligned within histories. At positive a some price is profitable
iff this maximum R satisfies R² > 2R+1. A distinct larger likelihood ratio,
a mismatch with exact optimization, or a strict gain from singletons
defeats these predictions.

## Exact check before interpretation

Use Python 3.12 standard library, one CPU thread and rational arithmetic.

* Cross d in {1/4,1/2}, r in {0,1/2,1}, m in {1,2,3,8} and n = 0,...,8.
  n is a total cap. Compare no probes, the best unconditional edit,
  singletons, the best deterministic nonadaptive schedule over all
  integer partitions of at most n with parts <= m, and optimal adaptive
  interleaving and stopping. Each schedule uses posterior-optimal prediction.
  Randomization cannot improve a prior mean over deterministic policies.
  Include the free-route control for the same evidence. Use lambda/a²
  in {0,1/1024,1/64,1,4 I} when a>0. At r=0 check the degenerate tie at
  zero price and no purchase at positive price. Prefer fewer expected
  probes on equal net value, then any deterministic maximizer.
* Report exact critical prices for both schedule classes, zero if no
  strict gain is possible. Check stopping at equality and strict gain at
  half each positive threshold. Report all grid results including nulls
  and ties, expected purchases, and where adaptive allocation helps.
* Independently sum over hidden paths for every binary observation string
  through length eight and compare to recursive filtering. Enumerate
  nonadaptive allocations using these laws. Check the maximum likelihood
  ratio against packing and the initial stopping value against that
  likelihood criterion. Test the one-step potential bound at all reachable
  local prefixes. For L=1+floor(H) through length eight check the block
  statistic sum of pair products against its lag formula, its mean lower
  bound d²rL²/8 and its raw second moment bound 5 L², for m>=2.
* Disagreements are failures to preserve. The finite checks do not certify
  rates outside the grid. Verify by regenerating into fresh scratch storage.
  Use full-precision outputs for decisions and round only for display.

## Prior comparisons fixed for this question

Inspect the primary analyses of [controlled change detection, Theorem 2](https://arxiv.org/pdf/2603.28563),
[hidden Markov parameters, Propositions 1 and 2](https://arxiv.org/pdf/2106.12936v3),
[Markov detection, sections II and III](https://mural.maynoothuniversity.ie/id/eprint/12722/1/SD_error.pdf)
and [adaptive coin sampling, Theorem 1.3 and Lemma 5.2](https://www.cs.purdue.edu/homes/pvaliant/cleaning.pdf).
Compare to the [previous fixed-channel result](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/19).
The proposed claim concerns paid evidence for a subsequent decision with a
known pair of laws and a new task. It does not estimate a change date.
