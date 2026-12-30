# A rental option removes the timing gain at the quoted price

[Issue #92](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/92) · [Frozen protocol](PROTOCOL.md) · [Proof](PROOF.md) · [All ten bills](results.txt) · [Price certificate](bounds.txt)

**At 9/32 per rented read, both learners enroll and never install.** They tie at **30.383499897039** for 64 requests under either activation delay. Their decisions coincide at every node. Immediate installation based on history first helps when rent rises above about **0.309149**. A one-request activation delay eliminates timing value at every nonnegative rental rate.

## What the fixed learner can do

One stable source, X with prior probability 9/16 or Z otherwise, generates outcomes with a flip probability of 1/8. The signs themselves are fresh, independent and fair. One live read is included with free switching. Both learners choose inputs before seeing the signs and predict before seeing the outcome. They learn only from their own reads and outcomes.

Both can pay 1/16 before service to rent a second live read when wanted. Ordering a port costs 1/2 once. Rental lasts until activation, then each second read costs 5/32. Under delay the order request still allows rental. The fixed learner commits to a purchase date or never buying. It still adapts reads and fits. The other learner can also choose the order date from earlier evidence.

At the quote the optimal renter reads both signs on request one. On request two it rents again if the first signs agreed. If they differed it reads only the sign that matched the first outcome. Thus a fixed contract can respond to evidence even though the installation decision never changes.

## Repriced comparison at 9/32

Each row uses 64 first reads. P is the probability of ordering. U counts installed reads from activation onward, averaging zeros on paths without an order. All costs are expectations, rounded here to six decimals.

| Policy | Error | P | Rented | U | Entry | Rental fees | Order fees | Installed fees | Bill |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| No rental, never | 30.466172 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30.466172 |
| No rental, first date D0 | 29.457353 | 1 | 0 | 3.224288 | 0 | 0 | 0.500000 | 0.503795 | 30.461148 |
| No rental, adaptive D0 | 30.253321 | 0.198893 | 0 | 0.652724 | 0 | 0 | 0.099447 | 0.101988 | 30.454755 |
| No rental, first date D1 | 29.588616 | 1 | 0 | 3.521620 | 0 | 0 | 0.500000 | 0.550253 | 30.638869 |
| No rental, adaptive D1 | 30.466172 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30.466172 |
| Enroll, first date D0 | 29.457353 | 1 | 0 | 3.224288 | 0.062500 | 0 | 0.500000 | 0.503795 | 30.523648 |
| Enroll, first date D1 | 29.457353 | 1 | 1 | 2.224288 | 0.062500 | 0.281250 | 0.500000 | 0.347545 | 30.648648 |
| **Rental only, also adaptive D0 and D1** | **29.580367** | **0** | **2.633363** | **0** | **0.062500** | **0.740633** | **0** | **0** | **30.383500** |

D0 means immediate activation and D1 means one request late. The [previous rental witness](../86-scheduler/README.md) copied the first-date D0 policy at a bill of 30.426683797938. Reoptimizing saves another 0.043183900899. The new optimum undercuts the [original no-rental adaptive D0 bill](../80-synthetic/results.txt) by 0.071255333377.

**Four-use test.** A fixed renter can simulate an enrolled learner's orders without buying, reproducing every observation and prediction. It pays $(9/32-5/32)U-P/2=(U-4P)/8$ more. Conditional usage above four is necessary for a strict win by an enrolled buyer. Equality suffices for a fixed tie or better.

Here **P = 0** for every global optimum at the quote. The ratio is undefined. The enrolled first-date controls have U/P of 3.224288 for D0 and 2.224288 for D1. Neither passes. The no-rental adaptive D0 control has U/P of 3.281781. Copying that plan also requires paying the new 1/16 entry fee. Its copy costs 0.044644 more, illustrating why the enrolled test alone cannot decide the comparison. The [complete replay](results.txt) includes each copy's excess and every conditional count.

## When timing becomes valuable

Let $m(r)$ be the optimized rental-only bill including enrollment at rental price $r$. The [all-price proof](PROOF.md) shows that globally a learner can always choose either pure rental or its best no-rental policy. Combining enrollment and later installation never wins. Three crossings determine the whole comparison. Each open bracket below uses denominator **16,777,216** for both endpoints.

| Rental bill meets | Lower numerator | Upper numerator | Approximate price |
|---|---:|---:|---:|
| $\alpha$ · adaptive D0 without rental | 5,186,656 | 5,186,657 | 0.309149 |
| $\beta$ · first date D0 without rental | 5,229,034 | 5,229,035 | 0.311675 |
| $\gamma$ · one read without purchase | 5,262,363 | 5,262,364 | 0.313661 |

- **D0.** Through $\alpha$ the saving is zero. Between $\alpha$ and $\beta$ the adaptive learner declines enrollment and installs conditionally, while the best fixed learner still rents. Savings rise with $m(r)$. From $\beta$ onward the full no-rental saving of **0.006392546503** persists.
- **D1.** Both learners switch from renting to just one read at $\gamma$. Neither installs. The saving is exactly zero everywhere.
- **Ties.** At each boundary the switching class can use either contract. At $\alpha$ adaptive P can be 0 or 0.198893. At $\beta$ fixed P can be 0 or 1. At $\gamma$ both choices have P = 0. Lotteries interpolate these counts. The frozen convention declines enrollment on a tie.

The width of each certified bracket is below $6\times10^{-8}$. The roots are specified implicitly. There is no assumption of a single crossing in the timing advantage.

## Interpretation and limits

[Lotker, Patt-Shamir and Rawitz](https://arxiv.org/abs/0802.2832) study several setup and running prices under uncertain usage duration. [Kang, Park and Fan, Lemma 1](https://arxiv.org/pdf/2512.07313#page=3) give a monotonicity result for remaining rental cost with a log-concave duration prior. Here the horizon is known. A live read changes the evidence that determines later demand. The certificate compares optimized bills at a common tariff and bounds purchases at every reachable belief.

For this synthetic law, timing is valuable only once the flexible payment plan becomes sufficiently expensive. The comparison prices one information channel with exact filtering. It leaves switching, computation and memory free. It gives no general conclusion about neural parameter growth, unknown source laws or field performance.

## Reproduce

From this directory use Python 3.12.3, standard library only, with assertions enabled. The [protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/b746892f10b80776a3287aa2a08e6aac1da635c0) and [policy seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/728bb31cf1274b934982fb0eea08eea2918ebb82) were pushed before the main replay.

```bash
set -eo pipefail
python -B example.py
python -B plan.py | diff -u seal.json -
python -B replay.py | diff -u results.txt -
python -B tariffs.py | diff -u bounds.txt -
```

The two-request diagnostic forces a final second read. Local exact enumeration and one isolated public arithmetic check agreed on purchase probability 37/128 under both ordering rules. Immediate, delayed and rental-copy bills have respective numerators 3825891, 3897079 and 3612327 over 1970176. Delayed activation gives zero installed uses even on ordering paths. This diagnostic is separate from the 64-request optimization.
