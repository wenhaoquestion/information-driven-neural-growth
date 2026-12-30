# When the same device is audited again

[Issue #40](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/40) · Round 002 · theory · sole checker review

This design follows analytic exploration, before computing any new finite
scores. Use the released [two-prior witness in #34](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/336f8df40f92d8c2ca16779669dc7c3f05b2e1f9/research/adaptive_growth/28-synthetic/README.md),
public primary literature and fresh arithmetic only. No historical panel,
private input, sampling, tuning, field replay or test outcomes.

## Observation and bill

Nature fixes L or H with copy probability p = 5/8 or 7/8 respectively.
The learner knows both possibilities. A device draws one world, copy I
with probability p, otherwise swap S. Each audit starts from independent
fair signs X,Z. It discloses the full triple X,Z,Y, where Y copies X in I
or Z in S, independently flipped with probability 1/8. Requests reset the
signs and noise. No audit discloses the world. Two-tick logs are ancillary
as in #34. Compare predetermined samples of size n, with one common
device versus a fresh independent device on every audit. Do not condition
on sign disagreement, discard agreements or resample. A disagreement
votes + if Y=X and - otherwise. Write 0 for an agreement.

Both purchases serve a **new** independent device from the same population.
Commit after the audits. All 64 requests on it share its world and have
the same reset law. No feedback before the end. Read sets are chosen
before seeing the current signs. Keep one selectable input (One) or
install and always use both (Add). Charge total squared error plus 1/2
for installation and 1/32 per extra read, hence 5/2 for Add and zero
extra for One. Compare optional second reads at the same installation
fee and with sunk capacity. Audit count is fixed and matched. A common
per-audit fee would cancel. Routing, randomization, computation, fitting,
logging and device recruitment are free. No adaptive choice of devices.

The oracle knows p, with the same architecture menu, bills and feedback.
It does not see the service world. Minimize the maximum of the two
expected excess bills over this oracle, averaging over audits, actions
and service. Allow arbitrary randomized policies. Keep on a tie and
choose X on a source tie, except when a minimax rule explicitly mixes
tied Bayes actions to balance the two regrets.

1. **Purchase only.** Score each selected action at its own p-optimal
   prediction risk as in #34. This gives privileged calibration only
   to the scorer. It does not give p to the buyer. Wrong actions lose
   A = 41/16 (keep under L) or B = 31/16 (buy under H).
2. **Purchase and fit.** Require all predictions to be feasible without p.
   Compare to the same oracle. Use the least favorable prior over L,H
   to construct the rule. The posterior probability t of L gives working
   copy probability u = (7-2t)/8. Predict (3/4)uX or (3/4)[uX+(1-u)Z].
   Buy when 36(1-u)^2 > 5/2, subject to the tie rule. Prove optimality
   against unrestricted predictions on the permitted inputs.

As a distinct control serve the audited device itself. Use its conditional
world probability, with the population-informed oracle given the same
audits. Do not apply the fresh-device regret floor to that target.

## Frozen predictions and falsifiers

* For any finite experiment sort cells by decreasing H/L likelihood ratio.
  Keep in that order until A times the L keep probability equals B times
  the H buy probability, splitting the boundary cell uniformly if needed.
  For purchase alone this predicts the exact minimax value.
* For either objective a single device gives a strictly positive floor,
  equal in the limit to the minimax value with its world disclosed.
  Independent devices give strict positive regret at finite n, tending
  to zero with the Chernoff exponent for their two single-audit laws.
  A fixed finite number of devices should retain a positive floor.
* For one device test the stronger claim that the **excess above its
  own floor** has different exponential rates. Purchase alone should
  give D(I || S) per audit. Requiring a feasible fit should give the
  smaller Chernoff information between I and S. These are asymptotic
  claims to be proved, with no slope fitting or finite ranking assumed.
* A legal strategy below a lower bound, a gap in the proposed upper
  construction, or a mismatch with direct optimization defeats the
  corresponding claim. If a result fails, retain it and report why.

## Finite verification

Use standard-library Python on one CPU thread. Calculate both risks for
n = 0 through 8 and 16, 32, 64 under both designs, plus disclosure of
one world. Preserve all rows, ties and losses. Use exact rational
purchase values. For feasible fitting report certified lower and upper
bounds separated by at most 10^(-10). Bracket the maximum Bayes regret
over the weight on L by bisection, retaining lower certificates from
Bayes risks and upper certificates from feasible rules or mixtures.
Use exact or outward-rounded arithmetic. Check a separate calculation
from all eight raw triples per audit for n = 0 through 3, including a
dual verification of randomized purchase regret, and direct service
losses under both priors. Check the same-device target separately.
The published protocol fixes the policies before evaluation. The
verification integrates known laws exactly or with certified bounds.
There is no generated outcome sample to unblind.

For a small public replication one may ask for the purchase-only game
when the auditor sees a single device's world I or S perfectly, with
the stated p values and wrong-action losses. Check any answer locally.
