# One exchange preserves the incentive to install later

[Issue #128](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/128) · [Frozen protocol](PROTOCOL.md) · [Proof and checks](PROOF.md) · [All bills](results.txt) · [Independent upper bounds](audit.txt)

**With a common source, both timing classes buy two bits.** The best fixed plan never installs. The adaptive plan installs one learner's port on about 22.96% of paths. It beats every fixed-date plan, with an expected saving of **[0.00972627955161, 0.00972627955162]** against the best one. With independent sources both classes decline communication and the corresponding gap is **[0.00639254650335, 0.00639254650336]**.

This finite synthetic calculation prices two learners over 64 requests each. The persistent index selects X with probability 9/16 and Z otherwise. Each learner gets fresh independent fair signs and an outcome copying its indexed sign with flip probability 1/8. One read per request and switching are free. Rental costs 1/16 to join and 9/32 per second read. Installation costs 1/2 once and 5/32 per use. At most one learner can rent on the first request. Each direction costs 1/16 and carries one bit after both first outcomes. The bits are simultaneous. All subsequent decisions are private.

## What each direction buys

Each row optimizes both learners' enrollment, allocation, fits, messages and continuation under the stated contract. The bill adds squared error and charges. Fixed dates still allow adaptive reads. Figures are rounded separately.

| Source | Direction | Fixed error | Fixed charges | Fixed bill | Adaptive error | Adaptive charges | Adaptive bill |
|---|---|---:|---:|---:|---:|---:|---:|
| Common | Neither | 59.037719 | 1.806928 | 60.844647673959 | 59.833687 | 1.004568 | 60.838255127456 |
| Common | A to B | 59.720161 | 0.865633 | 60.585794086568 | 59.478477 | 1.097590 | 60.576067807016 |
| Common | B to A | 59.720161 | 0.865633 | 60.585794086568 | 59.478477 | 1.097590 | 60.576067807016 |
| Common | Both | 59.719320 | 0.719605 | **60.438924888703** | 59.477636 | 0.951562 | **60.429198609152** |
| Independent | Neither | 59.037719 | 1.806928 | **60.844647673959** | 59.833687 | 1.004568 | **60.838255127456** |
| Independent | A to B | 59.037719 | 1.869428 | 60.907147673959 | 59.833687 | 1.067068 | 60.900755127456 |
| Independent | B to A | 59.037719 | 1.869428 | 60.907147673959 | 59.833687 | 1.067068 | 60.900755127456 |
| Independent | Both | 59.037719 | 1.931928 | 60.969647673959 | 59.833687 | 1.129568 | 60.963255127456 |

With a common source, the **one-way sender** joins, rents both signs on request one and reports whether they disagree and the outcome matches Z. The receiver reads X without membership. Under **two-way exchange**, let B be that renter. A also reports whether its X matched its outcome. Swapping the learners ties. With bits ordered A then B, the probabilities for 00, 01, 10, 11 are **(387, 205, 1197, 259)/2048**. The one-way probability of reporting a Z win is 29/128.

**Why timing still matters.** Suppose A matches X and B reports zero. A's posterior probability of X is 15/19. A reads X again. A second match moves its probability to 105/121 and A continues with X. A miss moves it to 15/31, close enough to even for A to install and use both signs on request three. This event has probability 1953/16384. The adaptive receiver has positive order mass on requests 3 through 39. B never installs. Even with B’s message, A can still encounter a history where buying access pays.

| Common two-way contract | Fixed | Adaptive |
|---|---:|---:|
| Expected rentals | 1.891930 | 1.891930 |
| Expected orders | 0 | 0.229603 |
| Expected installed second reads | 0 | 0.749795 |
| Entry plus two bits | 0.187500 | 0.187500 |
| Rental cost | 0.532105 | 0.532105 |
| Order cost | 0 | 0.114802 |
| Installed use cost | 0 | 0.117156 |

Conditional timing cuts error by 0.241683 and adds 0.231957 in charges. The one-way receiver has exactly the same experiment as A, since A's outgoing bit has no effect on what A learns. The renter never orders in either arrangement. Consequently both one-way directions have the same timing gain as two-way exchange. Adding the return bit to the one-way plan lowers error by only 0.000841 and cuts net charges by 0.146028 through fewer rentals.

## Controls and limits

- **Privacy.** The no-bit rows reproduce [#119](../116-synthetic/README.md). One learner rents both signs at entry. Its partner installs immediately under fixed dates and starts with X under adaptive timing. Here timing saves on charges while increasing error. Against private adaptive service the common two-way adaptive plan reduces both error (0.356051) and charges (0.053006). The published repeated common-source disclosure experiment had a timing tie. One exchange leaves later evidence private.
- **Two X matches.** The [#123 policy](../122-scheduler/README.md) has both learners read X first, report matches, then read the more probable sign. Neither enrolls or buys. Its common-source error lies strictly between 60.403312518018 and 60.403312518019. With bits its bill rounds to 60.528313. Optimization cuts error by 0.925676 at an extra cost of 0.826562, saving 0.099114. The independent control costs 61.057344 including both bits.
- **Independent indices.** Received bits carry no information about the local index. All encoders tie for a given opening. Each compulsory bit adds exactly its price to the privacy bill. There is no unresolved price comparison.
- **Scope.** The result is an expectation under this known sign law, horizon and tariff with unpriced legal filtering and memory. It establishes a value for conditioning access on experience. It gives no field estimate, general ordering for other message budgets or evidence that a growing neural network implements the policy.

## Reproduction

The [protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/1b9893039f41a40a2d69a70805418cb4b2fe70d4) preceded optimization. The [policy seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/ba786d9e73c532fa6147a87dd4a24b8b1ac8a06c) preceded forward replay. Run from this directory with Python 3.12, standard library and assertions enabled.

```sh
python -B example.py
python -B plan.py | diff -u seal.json -
python -B replay.py | diff -u results.txt -
python -B audit.py | diff -u audit.txt -
```

The separate protocol example uses an **X win** message. Raw signs and flips give (501, 987, 91, 469)/2048 and posteriors 9/13 and 27/47. The remaining commands should produce no differences. The last command checks all 16, 16 and 256 raw encoders, rebuilds all three action tables and recovers the two optimal timing brackets in units of $10^{-14}$.

In the [seal](seal.json) and [replay](results.txt), each three-character script gives initial access (N none, R member, L installed), read (X, Z, B both) and outgoing bit (dash absent, 0 constant, M match, E agreement, X or Z disagreement won by that sign). Counts of tied openings refer to the reduced menu before removing learner symmetry. See the [proof](PROOF.md) for the treatment of lotteries, binding dates, message reduction, numerical bounds and the failed equality check.
