# Test successive bottlenecks

Use a separate account for each even origin on each positive
request. At each missing even site try charging its incoming
relay at both one and two. Each time keep two actual partitions.
The first receiver starts empty, so the same first book covers
the previous sign of the even origin too. The second word can
coarsen this partition. Price that first book on all eight
rows even though the neighboring even output calculation uses
only a four-row slice at a time.

For the next even output remove only the variance of the
lag projection lost at that relay. Disclose the other lag
there as in [the previous translation](../236-discovery/PAIR.md).
This should leave the usual innovation payment in the later
account. Test whether this translation is valid even with two
gaps in succession. In particular it must be constant on all
rows left together at the next even output. If this fails, use
only the single-gap version.

For a missing odd site also test a direct price on the sum
of lags at an empty first receiver. Compare to granting that
site the two lag predecessors for the purposes of word length.

## A gap made by a word

Check the previous two-hop odd word as well as physical
absence. If it merges the two previous fresh signs, the
relay on the next even path cannot observe the corresponding
lag before its first reception. Its adjacent first partition
must ignore that lag, and a single first book must apply across
both lags. In this case test the stronger missing-relay
calculation before deducting the incoming collision price.
If there was no such collision, attempt removing that deduction
even when a partition happens to ignore its lag. Check that the
event is constant on the necessary input slices.

The first set of integer proposals in prices.json uses rows
(t, even origin, M, A, B, c, D) in billionths for the last five
columns. The symbol c here is the reserved fraction of variance,
separate from the price of a reply. Discard every sign or
exclusion from exploratory arithmetic until the exact recheck.

## Why the two calculations can be used together

Use the notation on pages 4–6 of [the paper](relay.tex).
At a fixed public leaf fix the independent random tapes and the
strict source prefixes. For the empty even site j = i+2 at
request t the exceptional four signs, besides the two earlier
lags, are the preceding sign D₀ at i and the fresh signs X, Y,
T at i, i+1, j. Write V = b(3D₀/4 + Y). Condition out unrelated
sources, leaving all descendants of varied samples unconditioned.
Grant T and the predecessor of Y. Put μ equal to the conditional
mean of V given the disclosed context and the actual word g,
across D₀, Y and W. Allow the context also to fix the unrelated
lag U. Neither H nor g can depend on U or X.

At the next even output k = i+4 write F for its fresh
contribution and P for the actual estimate. Its discrepancy
is the square of

    F + b(X − 3D₀/4) + μ − P + (V − μ).

The inner product of the last term with the preceding four
terms is zero. In fact X cannot reach k and its innovation
is independent given D₀. For the other terms fix the unrelated
inputs. Site k is four hops from D₀ and five from W. In two
requests D₀ could arrive at k before the last request only via
a write at j. The last request could draw on j+1, but the only
word bringing D₀, Y or W there is g. Thus P depends on the
varied rows only via g. The two fresh inputs in F have different
origins from all the varied signs. This proves the orthogonality
even if g itself is subsequently forgotten.

Charge the last square at t. At t+1 replace P by P + V − μ
only when bounding this even discrepancy. The next U is X
and the next W is Y. Disclose that next W in the even calculation.
The added quantity is then constant across the remaining X
and fresh rows at t+1. Pair only over the new fresh neighbor
when taking the even minimum. Keep the original adjacent first
partition and its fees in the odd calculation. When that odd
calculation starts another such test, condition the even minimum
on the new D₀. This can select a different minimum for each
slice but it leaves the actual eight-row first book intact.
There is no change to a physical write, word or later transfer.

## Checks on the common-book test

The preceding collision concerns the word sent from i to
i+1 in the second round of request t−1. At that time U was
two sites before i. It could arrive in round two, too late
to influence that send. Varying W at the previous request
leaves the entire state at i+1 unchanged on a collision.
Only this one two-hop route could have delivered W there.
All current signs varied in the even table are independent
of W. Therefore both the collision and the preceding reserve
test are constant over all rows of the four sign variables.
The reserve event implies the collision, since on that event
the previous first word already ignored W. The charge B can
be refunded on this precise obstruction even if a more general
test would deduct it for other reasons too.

For the empty or obstructed relay test fix Y. The relay after
receiving f may send J as a function of f and the disclosed
variables, with one common book at the output. The first book
must cover both values of W because the first receiver cannot
distinguish them before f. On a merged fresh pair in J at fixed
U, W and Y, the residual conditional variance of bX is 7b²/16.
On a separated pair it is zero. If using the outgoing reserve
this is a lower bound after further disclosing Y. Maximize
the two lower bounds for the even contribution, with the same
incoming mode and H partition, before minimizing the total.
At a missing even origin or destination use the more permissive
blindness refund from the earlier paired calculation instead.
