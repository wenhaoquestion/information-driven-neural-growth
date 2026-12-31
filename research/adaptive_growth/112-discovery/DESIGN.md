# Pricing the same message twice would be a mistake

The unit of analysis is a wire, its two endpoints and the next output.
For an even site i write f for the first word and J for its successor's
second word. Write h for the first word arriving at i and g for the
second word leaving i. Use the same h at the next even site in two ways.

* To price the odd output give the decoder the previous even input
  from two sites back. Charge h and g here. Charge a lost distinction
  in the fresh even sign in f by transferring M to the even calculation.
* To price the even output use the same arriving first word as an
  observation alongside J. Charge f and J here. Where two histories
  have the same first word, require one book for J. In particular if
  the first word misses only the older sign on a rare fresh flip at
  t = 1, f must work unchanged on the frequent branch. Combine their
  costs in proportion 1 to 7.
* When the first word hides a fresh sign, J must cover two sources.
  Assign a fraction c of the next even error to the remaining uncertainty
  of their sum, allowing J to encode that sum. Discount the next local
  calculation accordingly. This preserves noninjective relays.

[prices.txt](prices.txt) is a list of test values in billionths.
Rows use the least mask under rotations by two, time from one through
three, and the even site. A and B price lost routes, D offsets the
discount. The last five columns transfer a cost for indistinguishable
histories back to the first word of the neighboring odd calculation.
Values came from exploratory floating linear inequalities with
constraint generation. They serve only as proposed multipliers.
They require no optimality claim. Recompute all intercepts from scratch
with exact finite tables. Reject negative prices and fractions above one.
No prediction or candidate service program is added.

## Normalization check

The first exact run stopped at the t = 1 mass assertion. There are
two equally weighted older signs for each fresh sign. The weights
1, 1, 7, 7 sum to 16. The exploratory price search for the rare
branch had used 8 in two ratios. That overstated the screen for
five registers. We replaced the proposed prices after correcting the
search. The verifier uses the sum of the weights, explicitly checks
16 and recomputes the minima. It neither assumes nor tests optimality
of these multipliers. No separation is certified for mask 47 here.

## Follow-up on mask 47

The previous paragraph concerns the first joint certificate only.
The surviving partial orbit has a receiver with no register at site 4.
At t = 2 split on the size of its first incoming book. A binary book
restricts h. A larger book has at most one short word. After that word
the receiver must still distinguish three possible old sums. Reserve
7/20 of this output's discrepancy and its second incoming bit fee for
that separate test. [missing.txt](missing.txt) holds separate prices
for the two cases. Both must pass. This additional argument concerns
the same frozen experiment and uses no new outcomes.

## Correction during proof audit

When a fresh collision meets an absent even register, disclosing the
lost sign in the following request can invalidate a charge for pairing
its two values. The verifier now deducts the following old-sign credit
from that branch even if the credit is unused. See Section 4 of the
paper. We recomputed the prices and all intercepts. The old and new
SHA-256 digests of lower.json are respectively
62f72cb509be796fb76ad143bcc66baa7f4a7081347a1b136e41d89fdac3a662
and ce4b330dcd8c0f802dd235a6bb8344e821df7a907b280fc4974ecfca298a542a.
Both decisive endpoints and both schedule audits are unchanged.
