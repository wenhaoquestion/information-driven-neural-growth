# When a validated deletion helps and when it costs a true term

Under the registered independent-sign law, a separate gate can improve the next 64 forecasts by approving removal of an obsolete interaction while rejecting a new nuisance interaction. The same gate can also discard the **exact** newly useful interaction on a block where the stricter joint test would have approved it. The direction of both effects follows from deterministic bounds over the full IID input and label law. [Protocol and gate thresholds](../BRIEF.md) · [Reproduction](check_examples.py)

## Three prescribed replacements

Condition on a legal nomination before a fresh 64-row validation block. All its rows are valid. The pure-replacement or late retirement law has logit \(h+V\), with \(h=0.4E+0.65A_0\), \(U=AB\), \(V=-CD\) in the brief's pair notation. The exogenous sign \(E\) and the warm sign \(A_0\) are independent of the pair coordinates. Let \(N\) be a third disjoint pair product. Below, offsets in braces are the signed entries added to \(h\). The population gains are in nats per 64 new rows, with positive favoring the second state.

| Proposed edit | Incumbent \(S\) | Cut \(K\) | Nominee \(T\) | \(E G(S,T)\) | \(E G(S,K)\) | \(E G(K,T)\) |
|---|---|---|---|---:|---:|---:|
| Retire to nuisance | \(\{U,V\}\) | \(\{V\}\) | \(\{V,0.5N\}\) | 4.354319 | 5.831522 | −1.477203 |
| Discover half CD | \(\{U\}\) | empty | \(\{0.5V\}\) | 11.720675 | 6.821782 | 4.898893 |
| Discover full CD | \(\{U\}\) | empty | \(\{V\}\) | 13.278861 | 6.821782 | 6.457078 |

For the first edit, the cut is the generating law. Adding the half-sized nuisance loses 1.477203 nats even though the *combined* replacement gains 4.354319. For the last two edits, discarding the obsolete edge accounts for part of the gain and introducing CD accounts for the rest. All three comparisons are legal replacements on distinct physical pairs. The calculations condition on the proposed comparison. Nomination frequency and commissioning are separate questions. [Staged risk and coefficient revisions](STAGED.md)

## What the gates choose on the same IID block

Let \(X=G(S,K),\ Y=G(K,T),\ a=\log 10,\ b=\log 20\). All three forecasts see the same features and labels. Standard joint tests \(X+Y\ge a\). Strict joint tests \(X+Y\ge b\). Separate chooses \(T\) on \(\{X+Y\ge b,Y\ge a\}\) and \(K\) on \(\{X\ge b,Y<a\}\). The latter identity follows because \(X\ge b,Y\ge a\) already implies passage of both replacement thresholds.

The following joint probabilities are Monte Carlo estimates on **1,000,000 IID fresh blocks**. Each block is drawn once and scored by all rules. A Hoeffding bound with a union bound across all 27 reported checker probabilities gives a simultaneous 99% radius of **0.002073** for each estimate before display rounding. The code draws counts of the 32 distinct oriented input/label rows from their multinomial law. Complement symmetry accounts for the other orientation.

| Proposed edit | Joint chooses \(T\) | Strict chooses \(T\) | Separate chooses \(T\) | Separate chooses \(K\) | Separate retains \(S\) | Strict passes, incremental fails |
|---|---:|---:|---:|---:|---:|---:|
| Retire to nuisance | 0.702613 | 0.637809 | 0.013311 | 0.782835 | 0.203854 | 0.624498 |
| Discover half CD | 0.988080 | 0.981614 | 0.918130 | 0.058364 | 0.023506 | 0.063484 |
| Discover full CD | 0.983424 | 0.976892 | 0.877480 | 0.097715 | 0.024805 | 0.099412 |

In the nuisance case the standard gate installed the proxy and separate chose the exact cut on the same block with probability 0.667886. For full CD the standard gate installed the truth while separate selected the empty cut with probability 0.095420 and retained obsolete \(U\) with probability 0.010524. In all three examples, the separate rule without fallback has exactly the same replacement probability as separate and retains \(S\) on every remaining outcome.

Suppose the next served block has the same law and independent fresh rows. Each branch has a known population value relative to retaining \(S\). Weighting these values by the joint branch frequencies yields the following expected gains per first effective block. For a review at original issue \(t\), service starts at \(t+L\) if it exists. A terminal qualification has zero such service. A phase change before service requires valuing the chosen states under the new phase.

| Proposed edit | Joint | Strict joint | Separate with fallback | No fallback | Separate minus joint | Paired MC SE | Deterministic enclosure of separate minus joint |
|---|---:|---:|---:|---:|---:|---:|---:|
| Retire to nuisance | 3.0594 | 2.7772 | 4.6231 | 0.0580 | +1.5637 | 0.00183 | [+1.4778, +1.6370] |
| Discover half CD | 11.5810 | 11.5052 | 11.1593 | 10.7611 | −0.4217 | 0.00168 | [−0.8900, −0.1935] |
| Discover full CD | 13.0588 | 12.9720 | 12.3185 | 11.6519 | −0.7402 | 0.00233 | [−1.6306, −0.5257] |

For half CD the proposal passes the separate replacement branch more often than full CD, although the full coefficient is the true one and has higher expected incremental gain. The larger coefficient changes the distribution of the finite-block evidence as well as its mean.

## Deterministic bounds over the fresh IID law

The exact joint probabilities have a finite multinomial expression. Let \((x_i,y_i,p_i)\) be the possible one-row gains and their probabilities. For any branch region \(D\), its probability is
\[
\sum_{\sum_i n_i=64}\frac{64!}{\prod_i n_i!}\prod_i p_i^{n_i}
\mathbf 1\!\left\{\Big(\sum_i n_ix_i,\sum_i n_iy_i\Big)\in D\right\}.
\]
The intervals in the last column use four one-dimensional projections of this law. Write \(o=\Pr(X+Y\ge a),\ z=\Pr(X+Y\ge b),\ x=\Pr(X\ge b),\ y=\Pr(Y\ge a)\). Fréchet bounds and the branch identities imply
\[
\max(0,z+y-1)\le P_T\le\min(z,y),\quad
\max(0,x-y)\le P_K\le\min(x,1-y),\quad
P_T+P_K\le1 .
\]
The probability a strict joint pass loses its nominee to the incremental test is bounded by \([\max(0,z-y),\min(z,1-y)]\). Enclosing the projections gives intervals [0.6224, 0.6386], [0.0498, 0.0694] and [0.0924, 0.1164] for the three respective proposals. The last column above bounds the expected next-service contrast \((P_T-o)E G(S,T)+P_K E G(S,K)\) using the same restrictions.

The checker enumerates 8,192 full input cells to verify all population gains. To enclose each projection, it rounds every one-row score to its nearest integer on a 4,096-unit-per-nat grid and performs 64 positive-probability convolutions. It brackets the final threshold by 64 times the largest one-row rounding error plus its numerical allowance. For the \(\log 20\) threshold it first rescales by \(a/b\). Fifty-decimal interval arithmetic checks every input score to \(10^{-14}\) and mass to \(10^{-16}\). The reused convolution allows a further \(10^{-11}\) probability error. Each step combines at most 32 nonnegative atoms, and even the smallest nonzero complete sequence probability exceeds binary64's underflow threshold. Both the Monte Carlo and the deterministic calculation integrate over random fresh features and labels. [Finite convolution implementation](../../round_13/theory/check_gate.py)

## Explicit observed-label witnesses

For each witness below, use the displayed feature values on all 64 rows and take 28 successes. The counts alone determine the three gains. With \(\psi(w)=\log(1+e^w)\), the loss at logit \(w\) is \(64\psi(w)-28w\).

| Proposed edit | Feature values | Issued logits \((S,K,T)\) | \(G(S,T)\) | \(G(S,K)\) | \(G(K,T)\) |
|---|---|---|---:|---:|---:|
| Retire to nuisance | \(h=1.05,U=1,V=N=-1\) | (1.05, 0.05, −0.45) | 12.835810 | 12.422325 | 0.413485 |
| Discover half CD | \(h=0.25,U=1,V=-1\) | (1.25, 0.25, −0.25) | 17.263338 | 15.263338 | 2.000000 |
| Discover full CD | \(h=0.25,U=1,V=-1\) | (1.25, 0.25, −0.75) | 15.363717 | 15.263338 | 0.100378 |

The checker reproduces all four decisions on each observed-label witness using the native gate. Both joint thresholds pass in each row of the table. With fallback the separate gate selects \(K\). Without fallback it retains \(S\). Conditional on these input rows, precisely 28 successes have probability 0.048672 in the first example and 0.014981 in the other two. The corresponding feature events have unconditional probabilities \((1/32)^{64}\) and \((1/16)^{64}\), respectively. Their positive mass establishes the branch disagreement, while the full IID calculation above measures its frequency.

~~~sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_15/theory/check_examples.py
~~~
