# When should a learner probe its own device?

[Issue #77](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/77) · Round 005 · Writer theory · Independent checker review

Analytic planning precedes this freeze. No new finite outcomes have
been evaluated. Inputs are the [released #72 game](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/5c3d6a077363bfa3df57028995ca9d580d1a17aa/research/adaptive_growth/65-theory/PROTOCOL.md),
[earlier repeated audits](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/5c3d6a077363bfa3df57028995ca9d580d1a17aa/research/adaptive_growth/40-theory/README.md),
public primary research and fresh offline mathematics. Integrate
specified laws only. No field data, held data, issued predictions,
simulation or scored panel.

## Timing and costs

Fix a known retention probability rho in [0,1]. Nature fixes p in
{5/8, 7/8} and q in [0,1] with |q-p| at most 1/4 before private coins.
Choose a lottery on nonnegative integer counts (s,t,k) before any
observations. Spend s on s independent shifted devices, 4t on t
independent target devices and 4k on k probes of the same calibration
device. Require s + 4t + 4k at most eight in every realization.
The sampling budget is separate from the service bill. No sequential
sample selection, stopping or reuse of audit devices for service
except as specified below.

Observe the sampling arm and each triple of independent fair signs
X,Z and the noisy output Y. A shifted device copies X with probability
p and otherwise Z. Fresh target devices and the calibration device
use q. All probes share one draw of the calibration source. Each
triple has fresh signs and an independent flip of probability 1/8.
Retain agreements. With probability rho, independently of all draws,
the calibration source persists for service. Otherwise draw the
service source afresh from q once. The learner sees neither rates,
sources nor the retention event. No service outcomes arrive during
the 64 requests. The service source stays fixed through all of them.

After sampling, decide whether to buy a second input and fit using
only observed information. Allow arbitrary randomized responses.
Read a single input selected before the current signs or pay 1/2
to install and 1/32 per second read on all 64 requests. Total service
bill is actual squared errors plus these charges. First reads, fitting,
memory and computation have no separate charge. One common oracle
knows the realized service source before choosing and faces identical
service prices. Minimize worst expected excess over that oracle per
deployment. Average over sources, retention, audits, coins and service
before maximizing over fixed (p,q).

## Comparisons and falsifiers

1. Compare all lotteries with those excluding probes and with
   one-port policies allowed the full sampling menu and refit.
   A restricted policy attaining a common lower bound defeats the
   corresponding strict claim. A strict gap must exclude arbitrary
   lotteries in the restricted class.
2. As a control for when the port is purchased, also allow commitment
   to install or decline jointly with counts before sampling, with
   full refitting after data. Compare mandatory reads with optional
   reads at the same fees, both for early and for late installation.
   Keep the same realized-source oracle. Break purchase ties toward
   one input and optional-use ties toward skipping. On equal single
   inputs use a fair coin. Record all design ties and actual switch
   alternatives, including any needed minimax randomization.
3. Test whether q = 1/2 supports a lower bound for all designs and a
   matching symmetric rule for the entire drift set. Challenge the
   claim that every positive retention strictly favors two probes.
   Separate strict value, tied counts and changes in service actions.
   Check whether inconclusive probes preserve port value at full
   retention. Any feasible response beating a lower bound, any state
   exceeding a claimed guarantee or any missing optimal allocation
   defeats the corresponding result.

## Exact checks

Cover all rho analytically where possible, including zero, one,
interior switches and equality. Use rational bounds of width below
0.000001 for any isolated numerical switches. Report wider or
unresolved intervals. Do not infer a continuous guarantee from a
grid. Use CPython 3.12, one thread, standard library. Independently
enumerate all raw probe histories up to length two, reconstruct the
service bill and check the joint likelihood including redraw.
Exercise both p values, their interval ends and midpoints, the
admissible fair mix, rho = 0, 1/4, 1/2, 3/4, 1 and both sides of
each interior threshold. Check every affordable count triple.
Distinguish illustrations from proofs.

Public example for one isolated arithmetic replication and local verification

    A fair latent source C is X or Z. Conditional on C=X a probe
    votes +, -, 0 with probabilities (7,1,8)/16. For C=Z swap
    + and -. Two probes are independent given C. The service
    source keeps C with probability 1/2, else redraws fairly.
    What are P(++), P(C=X | ++) and P(service=X | ++)?
    Give exact fractions and compare P(++) to independent devices.
