# A second read can pay for what the learner discovers later

[Issue #43](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/43) · [Frozen comparison](PROTOCOL.md) · [Derivation and proof](PROOF.md) · [Full results](results.txt) · [Verification notes](CHECKS.md)

**Yes, even if every extra read costs more than it can save on the current prediction.** At a read price of 5/32, planning buys the second sign on the first request. It loses 1/64 immediately, saves 0.222742 on later requests and beats the best one-port learner by **0.065718** over 64 requests after paying 1/2 for the second port. With just two requests the local incentive survives, but the same installation fee makes one port cheaper.

The change from [#34](../28-synthetic/README.md) is what gets audited. The learner sees the outcome and only the signs it chose to read. It can learn from a single sign too. Buying both lets it tell whether the signs disagreed, which changes what it learns about their source. With shared full audits that information arrives either way and the incentive to take an immediate loss disappears.

## First strict loss at the original price

Every request starts with fresh fair independent signs X and Z. One hidden world determines whether Y copies X or Z before a flip with probability 1/8. The known prior is fair. Choose the inputs before observing them, predict the conditional mean and then receive the audit. The expected bill adds squared errors, second-read charges and any upfront installation fee.

At **c = 1/32**, both planning and myopic reading start with both signs. The immediate gain of 9/64 already covers that read. Suppose the signs disagree and Y equals Z. This event has probability 1/4 and leaves probability 1/8 that X is the source. One such history, X = +1 and Z = Y = −1, has probability 1/8. On **request two** the immediate reduction drops to 9/1024. The second read now loses 23/1024 after its fee.

| Forced read now | Current error | Current fee | Later error | Later fees | Remaining bill |
|---|---:|---:|---:|---:|---:|
| X | 0.991211 | 0 | 27.760049 | 0.096105 | 28.847364 |
| Z | 0.569336 | 0 | 27.725407 | 0.120896 | 28.415639 |
| Both | 0.560547 | 0.031250 | 27.679599 | 0.093117 | **28.364513** |

All three choices resume optimal planning from their own audits. Installation is already paid. Compared with Z, buying both saves 0.045808 in later error and 0.027779 in later read charges. Together they cover the current loss and leave **0.051126** in expected savings. The opposite disagreement gives the same result with sources exchanged.

## Would the learner install the port?

**One** optimizes the choice of X or Z on every request, including the effect on future learning. **Always** reads both. **Myopic** minimizes the current paid loss. **Plan** minimizes all remaining paid losses. The last three pay the same 1/2 upfront. Values below average over the same fixed worlds, signs and flips, with one common read per request. Operating cost includes extra reads. The installed bill includes all charges.

| Price | Policy | Error | Extra reads | Read charges | Operating cost | Installed bill |
|---|---|---:|---:|---:|---:|---:|
| Either | One | 30.545112 | 0 | 0 | 30.545112 | 30.545112 |
| 1/32 | Always | 29.195175 | 64 | 2 | 31.195175 | 31.695175 |
| 1/32 | Myopic | 29.465838 | 3.286949 | 0.102717 | 29.568555 | 30.068555 |
| 1/32 | Plan | 29.240131 | 5.979566 | 0.186861 | 29.426992 | **29.926992** |
| 5/32 | Always | 29.195175 | 64 | 10 | 39.195175 | 39.695175 |
| 5/32 | Myopic | 30.545112 | 0 | 0 | 30.545112 | 31.045112 |
| 5/32 | Plan | 29.465439 | 3.289313 | 0.513955 | 29.979394 | **30.479394** |

- At 1/32 the closest rival is Myopic. Plan saves **0.141563**. At 5/32 Myopic never buys and agrees with One at every checked state. Declining the installation eliminates Myopic's entire extra cost. Plan still wins against One under the fair prior.
- Against either installed rival, the common fee cancels. Against One, Plan's advantage is its break-even fee minus the actual fee. The thresholds are **1.118119895044** at 1/32 and **0.565718078380** at 5/32, rounded to 12 places. Choose One at equality or above. These are expected-cost decisions. In world I alone at 5/32, One costs 30.026029 and Plan costs 30.479394. One breaks a tie at equal odds by reading X.
- At two requests the exact price interval for a strict immediate loss followed by a net gain is **9/64 < c < 17703/112640**. At 5/32 the operating advantage over One is only **103/112640**. The 1/2 fee defeats installation at every nonnegative price for this horizon. [Proof and boundary cases](PROOF.md#the-smallest-example).

This is a synthetic example of selective use of a fixed second port. It establishes no advantage for growing a network during deployment. The learner knows the law, switches the first read freely and receives immediate feedback. We charge for access and use. Computation, routing, storage and audit delivery are unpriced. A planning surcharge above the reported margin over the cheapest rival would reverse the ranking if the rival's costs stayed fixed.

## Reproduce

Run from this directory with Python 3.12, standard library only, assertions enabled. No network, external inputs or random seeds are needed.

```sh
python -B audit.py
python -B policy.py | diff -u seal.json -
python -B score.py | diff -u results.txt -
```

The first command checks the small example with fractions. The second rebuilds the decision seal. The third verifies the seal again before scoring, reconstructs the observable events from raw triples, checks the world-specific masses and prices each forced choice with optimal continuation. Empty diffs indicate a match. The [protocol](PROTOCOL.md) was pushed at `7a3ba4e8697662e38735eaac804ca4597eb42238` and the [seal](seal.json) at `76c23d3b951b6376c3863f297012df45ec0d15f8` before scoring.
