# A buyer and a decoder with independent coins

[Protocol](PROTOCOL.md) · [Service menus](menus.csv) · [Buyer trees](trees.csv) · [Baseline from #302](../296-theory/paper.pdf#page=4)

Let m = 24/25, L = (1 − √10/6)/m and T = 3m√10. For vote sum b
let M = (7ᵇ − 1)/(7ᵇ + 1), with the same two ordered calibration
probes as before. Define

```text
P = 25/128
w = (62443/6400 − 2(3321/400)L)/(P T)
τ = min(ε, 0.01)
η = −0.935366214
κ₀ = 0.973025664
κ₁ = 1.137440676
```

Both stages observe the same raw probes and warning f. A plan with
shift d uses working source mean y = (L + d)M. Its contributions
are 3(1 + y)X/8 and 3(1 − y)Z/8. Using both means installing for
1/2 and reading both on all 64 requests at 1/32 per extra read,
predicting the sum. The favored single uses just the first contribution
if M is positive and just the second if negative.

## Purchase

For |b| < 2 always skip. For |b| = 2 buy with probability τκ_f,
using the buyer's own coin. This choice precedes delivery and does not
depend on the probe sign pattern within this event. No digit is sent
on a skip.

## After buying

Pay 0.01 to see the delivered pair. Both parties independently compute
the same pattern from the **X signs of the two raw probes in order**,
mapping −1 to 0 and +1 to 1. Use the menu whose warning and pattern
match. Slashes in the pattern column separate alternatives.

Only the buyer uses [trees.csv](trees.csv). Choose a row within this
menu with probability equal to its integer weight divided by the sum
of weights for the menu. Use a fresh private coin independent of
delivery. Given eligibility and the warning, the probability of
buying and using this row, averaged over the sign patterns, is τ
times its weight divided by a billion. This already accounts for the
frequency of the menu.

Use the product of the delivered votes. On zero send the zero column
without buying replies. Otherwise take the negative or positive string,
as appropriate. Split at slashes and buy the number of parts minus one.
With j ones in this first batch take part j counting from zero. Buy
its length minus one in the second batch. With h ones in this last
batch send digit h of that part, counting from zero. A zero length
has zero ones. Pay 0.01 per reply on committing each full batch.

## Service

- If skipped at |b| < 2, use both inputs with shift 0.
- If skipped at |b| = 2, use the favored single with probability
  (w + τη)/(1 − τκ_f), otherwise use both. Use shift 0 in either case
  and a fresh service coin independent of any buyer coin.
- If bought, use only the raw probes, f and digit. Select the shift
  in that digit's column of [menus.csv](menus.csv), divided by 10000.
  Use both for a negative shift, the favored single otherwise.

All service plans are selected before service inputs. The decoder has
no access to a tree row, buyer seed, length, cost or paid observation.
The lists of available shifts are deterministic functions of common
data. Any inference about the buyer's private tree from the paid
history must come through the digit.
