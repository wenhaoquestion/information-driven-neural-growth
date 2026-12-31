# Can aggregate warning rates protect a purchase?

[Issue #186](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/186) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/186#issuecomment-8252773796) · Offline round 014 · Sole writer theory · Independent checker review

## Design before checks

Use public primary literature, offline mathematics and released evidence at
`ef42da8a78ba18c261ada223a4d69506d3b6943f`. Keep the [experiment](../174-theory/PROTOCOL.md),
[independent warning control](../174-theory/paper.tex), [certificate](../174-theory/certificate.csv),
[unaided decision](../101-theory/certificate.csv) and [informed value](../77-theory/README.md).
No forecasts, field inputs, service feedback or held observations. Integrate the laws.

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
For actual change probability a = Pr(C ≠ D) ≤ 1/16 require

- Pr(F = 1, C ≠ D) = 3a/4,
- Pr(F = 1, C = D) = (1−a)/8.

Allow the warning to depend on both pairs within these constraints.
They apply to each law separately, including a = 0.

Both learners see two raw current calibration triples sharing one source
(all eight recruitment units) and F before acting. Only the buyer can
then pay 0.01 once to see D. Declining keeps the bit. Neither learner
sees C, the actual change indicator, raw historical signs, parameters,
kernel or other reports. Reoptimize all randomized fitting, acquisition
and installation choices in each class.

Before service signs choose one input or install both for 1/2. Charge
1/32 per second read. Check optional and mandatory use. Count actual
squared loss over 64 requests sharing one service source. First reads,
storage, computation and fitting are free. Break single ties fairly
and decline payment, installation or extra reads on ties except for
specified lotteries.

At each r average the entire bill above the realized-source oracle
including selection, fees, coins and service before maximizing over
populations and laws. Protect this bill within ε of the separately
maximized original unaided bill at every r. Measure the reduction in
maximum regret versus the optimal flag-only learner using the same
informed late benchmark.

## Falsification and controls

Decide the value at zero and small positive ε. One feasible violation
defeats protection. A matching flag-only rule and lower bound defeat
strict value. Seek one family of joint laws that erases both flag
branches at once. Equality of separate marginals, or kernels chosen
after the flag, cannot certify it. Verify all ordered cells.

Repeat with fixed change mass 1/16, compare the released conditional
independence assumption at the same mass and check no changes.
If erasure is possible, seek its sharp change threshold, identify
whether targeting only one group suffices and quantify the amount of
warning variation needed. Distinguish an erasure threshold from a
decision threshold at positive price. Check the zero and nonzero
price implications where the proof permits. Keep nulls and ties.

Use CPython 3.12 and exact or outward-rounded checks on one thread.
Check joint laws, rates, current actions and bills using released
sign primitives, both populations, admissible q endpoints, midpoints,
fair mix, rate contacts and neighbors. Require proof beyond a grid.

## Public arithmetic check

    A vote is +1, -1 or 0. At each of two rates the ordered pair
    table is symmetric under flipping both signs. Both have mass
    1/8 in each of four cells with one zero and 1/4 at (0,0).
    In units of 1/256 the remaining two diagonal cells each have
    mass 16 at rate zero and 25 at rate one. The remaining two
    off-diagonal cells each have mass 16 at zero and 7 at one.
    Find the total variation distance and the least per-table
    probability of changing a pair to reach a common table
    while preserving both vote marginals. Exhibit a coupling
    for each rate at that minimum.
