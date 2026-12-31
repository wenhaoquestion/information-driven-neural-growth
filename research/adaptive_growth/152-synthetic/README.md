# One request of delivery delay erases the value of discretion

[Issue #152](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/152) · [Frozen protocol](PROTOCOL.md) · [Proof](PROOF.md) · [Bills and histories](results.txt) · [Independent calculation](verification.txt)

**Decline the delayed option.** It saves exactly zero before the fee. Giving just one designated learner immediate service attains the full two-learner optimum and saves 0.009726279552 per pair. The same authority with a one-request delay loses that entire saving. Paying the 0.008 fee then costs exactly 0.008 more than retaining binding dates.

## Same evidence, different delivery

Two learners each serve 64 requests with the [#131 common source](../128-synthetic/README.md). A persistent index selects X with probability 9/16 and Z otherwise. Each learner draws fresh independent fair signs and an outcome copying its indexed sign with an independent 1/8 flip. A first read on each request is free. Both learners can refit and switch signs even with binding installation dates. One simultaneous exchange is available after both first outcomes, followed by private learning.

The bills below average over that same law. Service charges include messages, membership, rentals, purchases and installed use. Every discretionary row pays 0.008 once up front, including on paths without a purchase. The fixed alternative pays no discretion fee.

| Contract | Squared error | Service charges | Before fee | Including fee | Net saving vs fixed |
|---|---:|---:|---:|---:|---:|
| Both dates fixed | 59.719320 | 0.719605 | 60.438924888703 | 60.438924888703 | 0 |
| One learner, immediate at 3 or 7 | 59.522034 | 0.909984 | 60.432017895411 | 60.440017895411 | −0.001093007 |
| One learner, immediate at any request | 59.477636 | 0.951562 | 60.429198609152 | 60.437198609152 | +0.001726280 |
| Both learners, immediate at any request | 59.477636 | 0.951562 | 60.429198609152 | 60.437198609152 | +0.001726280 |
| One learner, delivery one request later | 59.719320 | 0.719605 | 60.438924888703 | 60.446924888703 | −0.008000000 |

The delivery penalty lies in **[0.00972627955161, 0.00972627955162]**. Delay increases error by 0.241683 and cuts charges by 0.231957. Even the [best two predeclared immediate opportunities](../140-synthetic/README.md) beat the delayed option by [0.00690699329208, 0.00690699329209] before or after the common fee. Figures are rounded separately.

## Who pays for access

The optimal opening survives reoptimization. A starts without membership and reports whether X matched its outcome. B joins for 1/16, rents both signs on request 1 and reports whether the signs disagree and Z matches the outcome. Each direction costs 1/16. In A, B order the bit probabilities for 00, 01, 10 and 11 are (387, 205, 1197, 259)/2048. B never buys. Its expected 1.891930 rentals at 9/32 each cost 0.532105 in every row.

Designate A in the immediate and delayed comparisons. With immediate service A pays 1/2 to install on **22.9603%** of paths. Its 0.749795 expected installed second reads cost 5/32 each. The corresponding expected purchase and use charges are 0.114802 and 0.117156. Giving B authority as well makes no further difference. With a delay, A never buys and **designating B instead also ties**. The fee-free fixed plan reproduces the actions of both delayed winners.

An order on request $t$ commits the purchase before seeing the signs. A member can still rent on $t$ and pays the rental price. A nonmember must take just one sign. The port becomes usable on $t+1$ regardless of the intervening outcome. An order on request 64 costs 1/2 and cannot deliver any benefit. There is no refund.

## Histories where the order changes

The margin is the optimized cost of waiting minus the optimized cost of ordering, before current signs. Positive values favor ordering. Each row below gives a first divergence with the same past under both policies. A receives B's bit and knows its own match result.

| Request | A's evidence through the preceding request | Probability of X | Unconditional mass | Immediate margin | Delayed margin |
|---|---|---:|---:|---:|---:|
| 3 | Bits 10, then X misses | 15/31 | 1953/16384 | +0.039511 | −0.153114 |
| 4 | Bits 00, then Z matches and Z misses | 60/109 | 981/32768 | +0.005588 | −0.171009 |
| 6 | All common histories reaching the indicated belief | 63/127 | 6223/2097152 | +0.050719 | −0.145075 |

For example, bits 10 give A odds 15/4. A reads X again and a miss multiplies those odds by 1/4. With immediate service A buys and reads both signs at once. With lag A waits and reads Z. The evidence from this single read can change the value of later access before delivery. The request 4 example starts at odds 15/28 and the Z observations multiply them by 4/7 and 4, giving 60/49. A buys immediately or waits and reads X under delay.

The request 6 row is the **closest** delayed ordering gets to paying on any reached history, with margin in [−0.14507482143007, −0.14507482143006]. The [full table](results.txt) records 208 changes from request 3 through 39. Until the first immediate order both policies take the same reads. Their first divergence has probability 0.229603129236. Each shared mass counts only histories still together, while the delayed mass includes paths that can revisit a belief after the other policy would already have installed. For instance the request 5 belief 15/31 has shared mass 1953/262144 and twice that mass under delay. Summing the delayed column would count some paths repeatedly.

## Reproduction

[Protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/a26069049a966808484cfbc9c836d7400237e69b) · [Policy seal before replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/9c3aa43e863ae8a108dd7167d306c8b87cd1a6b5)

Run from this directory with the released sibling directories present, Python 3.12, standard library and assertions enabled.

```sh
(cd .. && sha256sum -c 152-synthetic/inputs.sha256)
python -B example.py
python -B policy.py | diff -u seal.json -
python -B forward.py | diff -u results.txt -
python -B verify_raw.py | diff -u verification.txt -
python -B ../140-synthetic/check.py | diff -u ../140-synthetic/check.txt -
```

The diagnostic gives a match probability of 169/248, posteriors 105/169 and 15/79, and an extra cost of 1/2 for ordering. All diffs should be empty. The [proof](PROOF.md) explains how the two calculations bound costs and verify actions, the reference lookup correction and the treatment of symmetries. There is no unresolved fee or timing comparison.

This is a finite synthetic result for the specified common source, prices and horizon, with free legal filtering and memory. It does not establish that delayed access is worthless at other tariffs or under other observation laws.
