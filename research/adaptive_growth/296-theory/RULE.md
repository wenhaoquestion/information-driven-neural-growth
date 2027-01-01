# A three-label candidate for #296

[Protocol](PROTOCOL.md) · [Plans](plans.csv) · [Service formulas in #289](../283-theory/paper.pdf#page=3)

Let m = 24/25, L = (1 − √10/6)/m, T = 3m√10 and P = 25/128.
Use the original unaided rule of #289, Sections 3–4, including its
single probability w at the strongest probes. Change it only when
the absolute vote sum is two, so the signed working variable M is ±m.
Set τ = min(ε, 0.01) and η = −0.935013666.

## Choose a plan before delivery

For the observed warning f, row h in the table has rate λ_h equal to
its positive integer weight divided by a billion. Sum the rates at
this warning to obtain κ_f. Use independent private randomness available
to both the encoder and service. Draw the row with probabilities λ_h/κ_f
before paying. With independent probability τκ_f buy the record for
0.01. Otherwise skip and use the original fits, selecting the favored
single with probability (w + τη)/(1 − τκ_f) and both otherwise.
These are explicit lotteries. At ε = 0 always skip.

## Encode after the last paid reply

On delivery use the product of its votes. For zero product, buy no
replies and send the label in the zero column. For a negative or
positive product, use the corresponding string. Split it at slashes.
The number of parts minus one gives the first batch length. Buy all
of that batch. With j ones, use part j, indexed from zero. Its length
minus one is the final batch size. Buy that entire batch. With h ones
in the final batch send digit h of the part, also indexed from zero.
A zero length gives zero ones. Charge 0.01 per reply on commitment.
There are at most 16 on any path.

For example the first negative string starts with four replies.
Two ones select `2110000222211`, committing to twelve more.
Four ones in that last batch give label 0. The first positive string
sends 2 immediately.

## Use the label

Service knows the raw probes, warning and independent row draw.
Only the digit 0, 1 or 2 carries paid history into service.
For digit j, use the corresponding shift column divided by 10000
to get d. Set y = (L + d)M. The two contributions are
3(1 + y)X/8 and 3(1 − y)Z/8.

- If d < 0 install both for 1/2, read both on every request for
  1/32 per extra read and predict their sum.
- Otherwise use only the favored contribution, X for positive M
  and Z for negative M, including when d = 0.

All 64 squared losses count. No calculation at service reads the
delivered pair, lengths, costs, true status or error rate.
