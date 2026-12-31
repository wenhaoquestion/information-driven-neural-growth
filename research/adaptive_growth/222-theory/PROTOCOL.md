# How reliable must a paid change indicator be?

[Issue #222](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/222) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/222#issuecomment-8258760505) · Offline round 017 · Sole writer theory · Independent checker review

## Design before checks

Use public primary literature, offline mathematics and released evidence at
`3ed1fd231d4ec75392cd4d97bf3aa6dd30370ff7`. Preserve the [advance experiment](../210-theory/PROTOCOL.md),
[truthful audit result](../210-theory/certificate.csv),
[mandatory and selective controls](../198-theory/certificate.csv),
[unavailable control](../186-theory/paper.tex), [unaided decision](../101-theory/certificate.csv)
and [informed value](../77-theory/README.md). No forecasts, field observations,
service feedback or held data. Integrate the laws.

## Timing and prices

Nature fixes p in {5/8,7/8}, q in [0,1] within 1/4 of p and retention
r in [0,1] before probes and policy coins. On each of two conditionally
independent devices draw calibration source X with probability q and Z
otherwise. The service source retains that draw with probability r or
redraws once from q. A triple uses independent fresh fair signs X,Z and
copies the selected sign to Y with independent flip probability 1/8.
Vote zero when X = Z. Otherwise vote +1 for an X match and −1 for a Z match.

At each parameter setting fix a joint law on the historical device's
clean ordered calibration and service votes C, delivered ordered votes D,
and free binary warning F. Keep the prescribed clean law, both delivered
vote marginals including zero and independence from the current device.
For actual change probability a = Pr(C ≠ D) = 1/16 require

- Pr(F = 1, C ≠ D) = 3a/4,
- Pr(F = 1, C = D) = (1−a)/8.

Allow the warning to depend on both pairs within these constraints.
They apply to each law separately, with this fixed change frequency.

Everyone sees two raw current calibration triples sharing one source
(all eight recruitment units) and F before acting. Randomize by these
observations among skipping, buying D for f = 0.01 and buying D with
a noisy verification bit for f + c = 0.02. The bit is A = 1{C ≠ D}
flipped with known probability e in [0,1/2], independently of
everything else. There is no other status signal. Commit before
either vote is visible. No late upgrade. Nature cannot condition on the
coin. The flag-only learner cannot buy. Reoptimize all decisions in
each class. No learner sees C, raw historical signs, p, q, r,
the kernel or other reports. Charge both fees whenever incurred.

Before service signs choose one input or install both for 1/2. Charge
1/32 per second read. Check optional and mandatory use. Count actual
squared loss over 64 requests sharing one service source. First reads,
storage, computation and fitting are free. Break single ties fairly
and decline payment, installation or extra reads on ties except for
specified lotteries.

At each r average the entire bill above the realized-source oracle
including selection, fees, coins, noise and service before maximizing over
populations and laws. Protect this bill within ε of the separately
maximized original unaided bill at every r. Measure the reduction in
maximum regret versus the optimal flag-only learner using the same
informed late benchmark.

## Decision and falsifier

Find or bound the supremum error permitting strict gain for every
positive ε. Resolve equality, zero allowance, truthful verification,
never verifying and a fair coin audit. Keep the same advance timing
and paid options in the following controls.

- Fix each predictor at the unaided working retention, but permit
  installation and its probability to respond to observations.
- Fix the original installation lottery and input choices on every
  history, require both installed inputs to be read, and refit freely.

Check if a gain requires the warning. Compare error rates by
simulation of the less informative channel, accounting for the
price of any required random observations. The buyer can always
generate private coins before purchase.

One feasible violation defeats protection. A protected strict gain
defeats a null. A matching flag-only decision and regret lower bound
for all advance lotteries defeats a gain. Require one common law
per parameter setting across all purchase options. Separate adverse
tests on the two modes cannot settle the question.

Use CPython 3.12 with exact or outward-rounded checks. Independently
price the adverse experiments and service losses from ordered sign
histories. Check probe decisions, bit states, both populations,
endpoints, interior rates and switch neighbors. Prove beyond a grid.
Report any open interval, failed check or numerical search limitation.

## Public arithmetic check

    Two states have equal prior probability. The five cell masses
    in units of 1/256, ordered as intact positive, intact negative,
    changed positive, changed negative, intact zero, are
    (32,16,8,8,192) at state zero and (34,14,7,9,192) at state one.
    A buyer observes the product sign (positive, negative or zero)
    and a status bit (changed or intact) flipped independently with
    probability e between 0 and 1/2. What is the exact best probability
    of guessing the state as a function of e? When does the status bit
    cease to improve that probability over seeing only the product?
