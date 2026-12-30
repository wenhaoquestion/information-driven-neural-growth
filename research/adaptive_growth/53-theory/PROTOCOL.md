# When audits cannot price the service population

[Issue #53](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/53) · Round 003 · theory · independent checker review

Analytic exploration precedes this freeze. No new finite scores have
been computed. Inputs are public primary work, the [released audit
and service model](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/49654c275540ce9f1ad3cbac985fd06599cb8302/research/adaptive_growth/40-theory/PROTOCOL.md)
and fresh offline mathematics. No held sample or field data. All
calculations integrate explicit laws. No panel is generated or joined.

## Target

Nature chooses p = 5/8 (L) or 7/8 (H) and q in [0,1] within a known
radius delta of p before any observations or private coins. Each of n
audits draws its own independent device copying X with probability p,
otherwise Z. It reveals both independent fair signs X,Z and the output Y
of that source flipped with probability 1/8. Retain agreements. In the
order X vote, Z vote, agreement, the two laws are (19,13,32)/64 and
(25,7,32)/64. No adaptive recruitment. Compare n = 0, finite n and
direct knowledge of p. Neither the true q nor any world is revealed.

A new independent device chooses the X source with probability q once
for 64 requests. Each request uses new signs and noise. No labels arrive
until the end. Keep one selectable input or install both before service.
Select the one source before observing either sign. Add costs 1/2 once
plus 1/32 for each of 64 second reads. Loss is total squared prediction
error plus charges. Routing, storage, computation, fitting and recruitment
are unpriced. A common audit fee cancels at fixed n. Include optional
second reads with the same installation fee as a capacity control.
Allow arbitrary prediction rules using only available signals and private
randomization. Ties favor one input, then X, except for explicit minimax
mixtures of tied actions.

Minimize the maximum expected excess bill over all allowed (p,q),
against the q-aware oracle subject to the same service menu and timing.
Charge actual fitted error even on the correct architecture. Expectations
cover the audit sample, coins and service. Changing q after the audit,
learning from service labels or giving the policy the true mix is outside
this game.

## Theory to test

Use x = 8q - 4, r = 8 delta, with x clipped to [-4,4]. The oracle's
saving against predicting zero is 9/16 times

    g(x) = max{(4+x)^2, (4-x)^2, 248/9 + 2x^2}.

At a working value u, the three tangents come from reading X and
predicting (3/32)(4+u)X, reading Z and predicting (3/32)(4-u)Z, or
reading both and summing these terms. Test the claim that only the
interval endpoints matter. For an interval use a supporting line with
slope equal to the secant slope, mixing tied actions as needed. The
proposed value is the largest gap between the chord and g. Compare the
two separate intervals for disclosure and their outer hull without data.

Predict strict improvement from even one audit below delta = 3/8,
no improvement there or above, and a strictly positive finite excess
over disclosure below that threshold. Test a change from randomizing to
always installing in the no-audit rule. Derive bounds in n, checking
the distinct zero-drift limit and the proposed change from symmetric
to asymmetric testing when the two disclosure risks separate.

A feasible rule below any lower bound, any admissible pair above an
upper guarantee, a strict gain in a predicted tie region or a failure
of the finite certificates to bracket the stated values defeats the
corresponding claim. Retain negative findings, ties and unresolved gaps.

## Exact checks

* Use CPython 3.12, one thread, no external packages. Cross n in
  {0,1,2,8,32,64} with r in {0,1/2,1,3/2,5/3,17/10,2,47/16,3,4,5}.
  Include separate disclosure, no-audit and finite bounds. No stochastic
  simulation, seed selection, early removal of settings or empirical fit.
* Optimize the game against four possible endpoint states. Seek lower
  certificates from distributions on states and upper certificates
  from mixtures of feasible rules. A rule may fit at the conditional
  mean under such a distribution and take the best architecture there.
  Use rational arithmetic or rigorous rounding bounds, aiming for a
  gap below 0.000001 in original bill units. Preserve any wider gap.
  The numerical search does not constrain the analytical lower bound.
* Independently check small cases through n = 2 from raw signs, direct
  service costs, including a boundary near the change of architecture.
  Check the certificates without trusting convergence of the optimizer.
  Distinguish exact identities from decimal approximations.
* For a public arithmetic replication at r = 1 without audits, the
  hull is [0,4]. Ask for the tangent point and mixing probability
  between X and both that implement its secant slope. Verify locally.
