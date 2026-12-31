# Two chances to install still fall short of the 0.008 fee

[Issue #140](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/140) · [Protocol](PROTOCOL.md) · [Optimality proof](PROOF.md) · [Bills](results.txt) · [Independent calculation](check.txt)

**Decline the 0.008 fee for either restricted contract.** If one learner can condition installation on its evidence just once, choose request **3**. Its gross saving is 0.005909981217 per pair. With two opportunities choose **3 and 7**. The second adds 0.000997012075, leaving a shortfall of 0.001093006708. Full discretion at the same fee would save 0.001726279552 net. The comparison is against the best fixed dates with adaptive reads and refitting throughout.

## What the pair pays

These are expectations over the same 64 requests per learner in the [#131 common-source experiment](../128-synthetic/README.md). The persistent index selects X with probability 9/16 and Z otherwise. Fresh independent fair signs drive each learner's outcome, with an independent 1/8 flip of its indexed sign. Both learners predict before seeing either outcome. Any messages are simultaneous after both first outcomes. Later histories stay private.

| Contract | Squared error | Service charges | Bill before fee | Bill including fee | Share of full gross saving |
|---|---:|---:|---:|---:|---:|
| Fixed | 59.719320 | 0.719605 | 60.438924888703 | **60.438924888703** | 0% |
| Request 3 | 59.565221 | 0.867793 | 60.433014907487 | 60.441014907487 | 60.76% |
| Requests 3 and 7 | 59.522034 | 0.909984 | 60.432017895411 | 60.440017895411 | 71.01% |
| Full | 59.477636 | 0.951562 | 60.429198609152 | **60.437198609152** | 100% |

Service charges include both messages, enrollment, rentals, purchases and installed uses. The extra fee is paid once per pair up front, even if no order follows. The fixed plan remains available without that fee. Figures are rounded separately. The two restricted rows show the best plans conditional on paying. Full timing is the released comparator, allowing both learners to decide before every request.

One date cuts error by **0.154098** against fixed and adds **0.148188** in service charges. A second cuts error by a further **0.043188** and adds **0.042191**. Neither error reduction suffices to pay all the extra charges.

| Comparison | Certified interval per pair |
|---|---:|
| Gross saving with one date | [0.00590998121662, 0.00590998121663] |
| Fee shortfall with one date | [0.00209001878337, 0.00209001878338] |
| Additional saving with two dates | [0.00099701207546, 0.00099701207547] |
| Gross saving with two dates | [0.00690699329208, 0.00690699329209] |
| Fee shortfall with two dates | [0.00109300670791, 0.00109300670792] |
| Remaining advantage of full timing over two dates | [0.00281928625952, 0.00281928625953] |

## What the learner sees

All four optima choose the same opening up to symmetry. A starts without membership, reads X and reports an X match. B pays 1/16 to join, rents both signs on the first request and reports whether they disagree and Z matches its outcome. Each bit costs 1/16. The probabilities of 00, 01, 10 and 11 are (387, 205, 1197, 259)/2048. B never installs. Its expected 1.891930 rentals at 9/32 each are unchanged across the four policies. A has the discretionary dates. With fixed dates neither installs.

The following histories account for **all** request 3 purchases under each restricted plan. The two bits are listed in A, B order. A knows its own match indicator from its record.

| Bits | A's probability of X after exchange | A's second read and result | Probability of X before request 3 | Unconditional path mass |
|---|---:|---|---:|---:|
| 10 | 15/19 | X misses | 15/31 | 1953/16384 |
| 11 | 9/37 | Z misses | 9/16 | 7/256 |

On the first path, buying immediately saves about 0.048503 compared with never buying from that point. On the second it saves only 0.004694. Their weighted contributions give the one-date saving. On both paths A pays 1/2 and can use the installed port immediately at 5/32 per second read.

Under either restricted plan A orders on request 3 with probability **2401/16384**. With the second date, the additional unconditional probability of an order on request 7 is **2812001/67108864**. The [private trajectory check](check.txt) lists all four beliefs where these later purchases occur. The second date was selected jointly with the first. The runner-up pair is (3, 10), behind by at least 0.00024423372328. The best alternative single date is 7, behind by at least 0.00473240615921.

## How to check

The [protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/79ab232ec00e9bff4b409cec99d4cf1fdef96a9a) preceded the search. The [policy seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/cf7c25f9e36d9a216fbfb4282e4a64bd8b972d60) preceded replay. Run from this directory in a checkout with the released sibling directories, Python 3.12, standard library and assertions enabled.

```sh
(cd ../128-synthetic && sha256sum -c ../140-synthetic/inputs.sha256)
python -B example.py
python -B dates.py | diff -u seal.json -
python -B score.py | diff -u results.txt -
python -B check.py | diff -u check.txt -
python -B ../128-synthetic/audit.py | diff -u ../128-synthetic/audit.txt -
```

All diffs should be empty. The protocol diagnostic gives 1953/16384 for the first path and 16384/244125 for the conditional saving required if that path alone had to cover the fee. The main replay verifies the policy digest and both released expense ledgers. The second calculation works in savings relative to never buying and checks the selected actions and rankings. The last command independently verifies the released opening and continuation calculations.

This is a finite synthetic bound under a known law, one exchange and free legal filtering and memory. At least three dates would be necessary for the designated learner to cover the fee. Whether three suffice remains open. The result gives no field estimate or claim about how a neural implementation would learn these policies.
