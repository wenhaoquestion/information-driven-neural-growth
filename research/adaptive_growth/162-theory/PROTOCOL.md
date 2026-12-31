# When both vote marginals look right

[Issue #162](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/162) · Round 012 · Sole writer theory · Independent checker review

Analytic design precedes new tests. Use public primary literature,
offline mathematics and the released [experiment](../149-theory/PROTOCOL.md),
[drift analysis](../149-theory/paper.tex), [shared-rate comparisons](../149-theory/certificate.csv),
[protected actions](../113-theory/paper.tex), [unaided coefficients](../101-theory/certificate.csv)
and [informed benchmark](../77-theory/README.md) at
`e2f95ad81ee720642aea334b8b6bbd50d3b070d3`. Integrate the laws. No field inputs,
service feedback, predictions, simulations or held data.

## Timing and cost

Nature fixes hidden p in {5/8,7/8}, q in [0,1] within 1/4 of p and
a common retention r in [0,1] before policy coins. Clean devices
are independent given the parameters. Each draws calibration source X
with probability q and Z otherwise. Its service source retains that
draw with probability r or redraws once independently from q. A triple
has fresh independent fair signs X,Z and copies the selected sign
with independent flip probability 1/8. Vote zero on agreement between
signs, otherwise +1 when Y matches X and −1 when it matches Z.

The two ordered current triples share one calibration draw and exhaust
all eight recruitment units. Offer a record once, either before those
probes or just after seeing both. Pay 0.01 to see only the ordered
calibration and service **votes** from another device, as delivered
below. No raw historical signs, indicator of replacement, clean copy,
other records or parameter reports. No observation from that device
when declining. Both classes use all purchased information before
fitting and installation. Randomized decisions are allowed.

Before service signs, choose one input or install both for 1/2.
Charge 1/32 per second read. Check both mandatory and optional use.
Pay actual squared loss on 64 requests sharing the current service
draw. First reads, fitting, computation and storage are free.
Resolve single ties fairly and decline payment, installation or extra
reads on ties except for specified lotteries.

## Two replacement mechanisms

The adversary fixes the mechanism at each population and r before
the current data, selection or coins. A delivered pair is independent
of the current device conditional on those parameters. Each delivered
vote must have its own clean marginal on {−1,0,+1}. The known bound
η in [0,1] is a probability per potential record, before purchase.

* **Targeted replacement** is primary. A kernel may depend on the
  clean ordered vote pair. It can change the pair with unconditional
  probability at most η. Equivalently require a coupling of clean
  and delivered laws with disagreement probability at most η.
* **Independent mixture** uses a replacement coin of probability
  at most η independent of the original pair, with the new pair
  drawn independently of the original. The two new coordinates may
  depend on each other. The replacement law must have the clean
  marginals whenever its weight is positive.

At each r average excess cost above the realized-source oracle over
all evidence, fees, selection, coins and service before maximizing
over p,q and the allowed law. Protect the resulting worst bill within
ε of the separately maximized #107 unaided bill at every rate.
Measure reduction in maximum regret relative to that baseline with
the same #81 informed late V. Take ε down to zero at fixed η.

## Comparisons and falsifiers

Reoptimize selective and advance purchase under both mechanisms.
Freeze predictors at the unaided working retention for each choice
while leaving installation free. Conversely refit with the same #107
installation rule on both branches. Also check the #107 unpaid and
#117 symmetric paid installation rules together. The installation
controls fix single choices and always use both installed inputs.

Recover η = 0, ε = 0 and an unrestricted adversary. Include positive
fractions 1/64, 1/32 and 1/16. Seek certified critical fractions and
slope bounds, targeting gaps below 0.000001 and reporting remaining
gaps. A legal law breaking protection defeats a policy. Any positive
feasible gain above a proposed cutoff refutes it. Compare identical
vote marginals with different bills and installation choices.
Distinguish what a marginal check alone can guarantee from protection
using a known bound. Keep nulls and ties.

Try joint rate and record laws as tests of all policies, including
raw probe selection. Bound adverse changes in joint vote probabilities,
allowing displacement involving zeros. Verify action responses, continuous
extrema, both p values, feasible q endpoints, midpoints and the fair mix.
Exercise binding rates and neighbors, actual service costs, opposite
sides of cutoff brackets and a failed protection test. Use CPython 3.12
and standard library on one thread. Grids alone cannot certify a slope.

## Public arithmetic example for independent checking

    Two votes have joint probabilities in units of 1/16, with rows
    and columns in order +1, -1, 0. Start with [[1,1,2],[1,1,2],[2,2,4]]
    and deliver [[0,2,2],[2,0,2],[2,2,4]]. Find both marginals,
    the smallest possible probability of a changed pair under a coupling,
    and the smallest independent mixture weight needed to deliver this law
    using a replacement draw independent of the original pair.
