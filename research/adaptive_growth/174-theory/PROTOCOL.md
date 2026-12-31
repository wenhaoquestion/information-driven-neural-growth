# Does a noisy warning make the record worth buying?

[Issue #174](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/174) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/174#issuecomment-8251013573) · Offline round 013 · Writer theory · Independent checker review

## Before the calculation

Use offline mathematics, public primary literature and released studies on
`b56d8452b8ac32de984b550d8690f193e11723b2`. Keep the [targeted experiment](../162-theory/PROTOCOL.md),
[correction](../162-theory/AMENDMENT.md) and [no-flag comparison](../162-theory/certificate.csv).
Retain the [unaided rule](../101-theory/certificate.csv),
[informed late benchmark](../77-theory/README.md) and [clean controls](../149-theory/certificate.csv).
Integrate the laws. No learning from service, field inputs, held records or forecasts.

## Timing, uncertainty and price

Before policy coins or current observations, fix hidden p in {5/8,7/8},
q in [0,1] within 1/4 of p and retention r in [0,1].
Each of two conditionally independent devices draws calibration source X
with probability q, otherwise Z. Its service source retains that draw with
probability r or redraws once from q. Each triple uses fresh independent
fair signs X,Z and copies its source sign into Y with independent flip
probability 1/8. Vote zero on X = Z, otherwise +1 for a match with X
and −1 for a match with Z.

Fix also a kernel from the historical device's clean ordered calibration
and service vote pair to a delivered pair. Preserve each vote marginal
including zero. Limit the actual probability of a different ordered pair
to 1/16 per potential record. The kernel may target the clean pair.
The historical experiment stays independent of the current device given
the parameters. On every potential record generate a free binary warning
with probability 3/4 on a change, 1/8 otherwise, independently of all
else conditional on that event.

Both classes see two ordered current calibration triples sharing one draw
(all eight recruitment units) and the warning bit before acting. The
selective learner may then pay 0.01 once to observe only the ordered
delivered votes. The comparator may never buy. Both retain the bit when
declining. Neither sees the clean pair, actual change, raw historical
orientations, parameters or other reports. Reoptimize randomized decisions
including fitting and installation in each class.

Before service signs select one input or install both for 1/2. Count
1/32 per second read and actual squared loss on 64 requests sharing one
service source. Check optional and mandatory use. First reads,
computation, storage and fitting are free. Break single ties fairly.
Decline payment, installation and extra reads on ties except for
specified lotteries.

Average the entire bill above the realized-source oracle including
selection, all fees, private coins and observations before maximizing
over populations and kernels at each rate. Protect that bill at each
rate within ε of the separately maximized original unaided bill. Use
the same informed late value to measure maximum regret for both classes.

## Decision, controls and falsifiers

Bound the difference between optimal regrets at zero and small positive
allowance. Seek matching leading bounds. Report any gap and distinguish
a derivative from an attained finite saving. A violating kernel refutes
protection. A flag-only rule reaching a lower bound on selective regret
defeats strict purchase value. Preserve nulls, ties and failed checks.

Test joint warning and delivery laws including different couplings with
identical delivered tables. Do not assume the two delivered marginals
are valid conditional on the bit. Try priors testing all purchase rules
and policies acting only on observable information. Check clean records,
the unflagged comparison, selective use by flag state and the contribution
of changing installation versus refitting where separable.

Use CPython 3.12 on one thread. Check adversarial witnesses, operational
bills at both p values, q endpoints, midpoints and the fair mixture, and
binding rates and neighbors. Require a continuous proof or certified
bounds beyond a grid. Target a slope gap below 0.000001 if tractable.

## Public arithmetic example

    A clean ordered pair of votes has table [[1,1,2],[1,1,2],[2,2,4]]
    in sixteenths in order +1,-1,0. Compare unchanged delivery with
    swapping probability mass 1/32 each way between (+1,+1) and
    (-1,-1), leaving all other mass in place. A flag fires with
    probability 3/4 on a changed pair, 1/8 otherwise. For each rule
    find the delivered table, probability of a flag and probability
    of delivered (+1,+1) conditional on a flag.
