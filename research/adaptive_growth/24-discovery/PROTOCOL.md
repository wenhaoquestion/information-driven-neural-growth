# Can a paid change of recurrent wiring beat free retraining? · #24

Discovery, round 001. Sole independent checker **review**. New offline
mathematical construction based on d22f1a9b331c6758cfc2ac85e2a341c91a8c0d06.
The question and conjecture precede the computations. No datasets, previous
experiments, held outcomes, tuning samples or stochastic tests.

## Timing and costs

* Arrange n = bh named processors in b >= 3 blocks of h >= 2 sites numbered
  from zero. Two target cycles G0 and G1 follow increasing position in each
  block and jump at its end to the first site of the next or previous block
  respectively (modulo b). A fair bit S selects the target cycle once.
* Before observing S or any evidence, choose any permutation of the n directed
  connections, one input and one output per site. Self-loops and short cycles
  are allowed. No free relabeling of sensors, destinations or fresh values.
* Both designs see K independent noisy measurements of the same calibration
  response. At the first site of block zero, feed all +1 in the block preceding
  it under G1, all -1 in the block preceding it under G0 and zero elsewhere.
  The target average is a sign. Each measurement independently flips with
  probability q. The shared log costs K/16 in total for each design. No
  measurements are selected in response to outcomes. Compute p = P(S=1 | log).
* Once after calibration, before fresh inputs, the editable design may
  replace its permutation by ANY permutation, paying c per changed incoming
  connection including removal. No reversion. The fixed design keeps its
  physical connections. Both may freely rewrite all local message functions,
  memory, weights and decoders using the log. Both know the entire law.
* For each of H independent requests, every site starts with its own fresh
  independent fair sign. In h synchronous rounds a fresh message can traverse
  one directed link per round. Allow arbitrary precision, local memory,
  randomized computation and previous requests' inputs subject to locality.
  No fresh remote access, global bus, free port switch or feedback about S.
  Targets are the means of the preceding h signs on G_S, excluding self.
  No service labels before the horizon ends. Sum squared error over all
  sites and requests, plus the measurement and connection costs. Computation
  and message contents are unpriced. Stay put at an edit tie. Prefer fewer
  measurements at a tie when comparing measurement counts.
* Extra control U buys both sets of block jumps permanently (b additional
  directed links) for u per extra link for the entire horizon. It can mix
  both streams. This explicitly relaxes the port budget. No edit charge.
  Its performance with free spare links is a falsifier of any unconditional
  claim for rewiring.

## Claim to attack

A clever static layout might emulate the paid action at no cost. Optimize
the fixed layout before averaging service performance, with a single initial
choice shared across all calibration logs. Allow an independently optimized
initial layout for the editable class too. Let A = h(h+1)/2. Prediction for
the reduction in minimum expected total bill at the same K is

    fixed - editable = b E[max(0, H A (2p-1) / h^2 - c)].

Starting with G0 should attain both minima, switching to G1 exactly when
the term inside the positive part is strictly positive for the editable
design. A feasible cheaper competitor defeats optimality. A single strict
benefit at or beyond the proposed no-edit price defeats that boundary.
A difference in observation timing or physical budget voids the comparison.

## Frozen deterministic checks

1. Use b=3, h=2, H=4. Primary case K=3, q=1/4, c=2. Predict a strict
   improvement. Also test every combination of K in {0,1,2,3}, q in
   {0,1/4,1/2} and c in {0,1,3/2,2,39/14,3,4}. Include posterior and
   edit ties, and omit only logs of zero probability. Publish all cases.
   Compare minima over K as a separate check against a cheap fixed learner
   that can decline evidence. K must be chosen before calibration.
2. Compute exact reachability by propagation, conditional projection risks
   and bills for every one of the 6! initial layouts and every one of the
   6! possible final layouts. Minimize over final layout inside the log
   average, over initial layout outside. Factoring repeated prices or
   posterior values is allowed. Check the claimed costs and gains exactly.
   Count newly reachable nonself pairs for every ordered layout pair.
   Require at most A per changed input in aggregate and equality for G0 to G1.
3. Independently average squared errors over all 64 fresh sign patterns and
   both possible targets for G0, G1, identity, one short-cycle permutation
   and U at every positive-mass posterior. Verify scalar forwarding on both
   cycles and U against the conditional prediction. Require the union to
   attain the full-input Bayes risk. Compare spare prices u in {0,1,3}
   and the exact break-even against edited risk for every case. A lower
   bill for U closes a claim of advantage at that expanded budget.
4. No tolerances. Any discrepancy between predicted and enumerated optimum,
   reachability inequality, or actual scalar output and prediction blocks
   the corresponding statement. Keep ties and negative outcomes. Distinguish
   finite checks from the general proof. Use one CPU thread.

## Scope of prior comparison

Compare node-variant graph filters (Segarra, Marques and Ribeiro,
[Propositions 2 and 5](https://arxiv.org/pdf/1510.03947)), bounded-degree
demand-aware networks (Avin, Mondal and Schmid,
[Theorem 2](https://schmiste.github.io/disc17.pdf)), priced matching changes
(Bienkowski et al., [Theorem 2.4](https://eprints.cs.univie.ac.at/6460/1/44-perf20bmatch.pdf))
and GNN rewiring (Barbero et al., [Eq. 5](https://arxiv.org/pdf/2310.01668)).
The intended contribution is exact joint initial and final topology pricing
for a finite propagation deadline. No claim about optimizing real hardware,
end-to-end training, general topologies, or universal priority.
