# Same-pair changes on the released controlled paths

Of **99,903 reviews opened** by the four mutable-two gates, **7,545** proposed changing the coefficient on the same physical pair. The audit covers all five laws, all 24 seeds and both clocks. Every one of the 454 unit-to-half proposals that passed the stricter joint threshold failed the incremental threshold. Every one of the 534 half-to-unit proposals that passed the stricter joint threshold also passed the incremental threshold. [Same-sign proof](STAGED.md) · [Independent reconstruction](check_coefficient_reviews.py)

## Which threshold decided the proposal?

Let \(g=L(S)-L(T)\) be the observed gain for the nominated replacement, and \(a=L(K)-L(T)\) the gain from adding it after removing the old coefficient. For each actual nomination, all three forecasts were issued on the original 64 rows. The final column reapplies the same two thresholds to every proposal, including those on joint-only paths.

| Move on the same pair | Reviews | \(g<\ln10\) | \(\ln10\le g<\ln20\) | \(g\ge\ln20\) | Both \(g\ge\ln20\) and \(a\ge\ln10\) |
|---|---:|---:|---:|---:|---:|
| Same sign, unit to half | 4,745 | 4,205 | 86 | 454 | 0 |
| Same sign, half to unit | 2,663 | 1,781 | 348 | 534 | 534 |
| Opposite sign, any size | 137 | 91 | 5 | 41 | 3 |

**Shrinking.** Across the two separate policies, none of 2,391 same-sign shrink proposals could qualify for the half coefficient and 252 cleared the stricter joint threshold alone. The fallback policy installed 103 cuts. Of those, 102 passed the stricter joint threshold and one qualified for deletion on its removal gain despite falling below that joint threshold. The two joint-only policies installed 222 half coefficients and recorded one further terminal qualification.

**Strengthening.** Of the 882 proposals that cleared \(\ln10\), 348 fell below \(\ln20\). On the paths of the three policies that actually required \(\ln20\), raising this threshold excluded 278 of 718 otherwise standard-qualified strengthenings. Of those 278, 183 occurred on the two separate policies’ paths. Their incremental test excluded zero additional strengthenings. All 604 actual strengthening approvals entered service.

**Sign reversal.** Across all four policies, 38 of the 41 stricter-joint passes failed the incremental threshold. On actual no-fallback paths, this veto occurred in 10 of 11 stricter-joint passes under delay two and 19 of 21 under delay one. All three remaining passes installed. Joint-only policies installed the other nine stricter-joint passes with insufficient incremental gain. The fallback policy nominated zero sign reversals on either clock. All 137 proposals concerned a pair absent from that issue’s generating law. The separate fixed-design example in which a *true* sign correction is vetoed therefore describes a possibility that these reviews did not exercise. [Sign-reversal identity and example](SIGN_FLIPS.md)

## What entered service?

Each row counts policy-path reviews, including cases where several policies saw the same inputs, labels or proposal. Nonterminal columns give the number that installed the challenger \(T\), installed the cut \(K\), or retained the incumbent \(S\). Terminal settlements are listed separately because they had no later service. Of the 52 terminal reviews, one qualified the challenger and the other 51 retained the incumbent.

| Delay | Gate | All opened | Unit to half | Half to unit | Flip | Nonterminal T | Nonterminal K | Nonterminal S | Terminal T | Terminal S |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | Standard joint | 8,642 | 471 | 202 | 7 | 125 | 0 | 551 | 0 | 4 |
| 2 | Stricter joint | 8,743 | 468 | 318 | 12 | 107 | 0 | 686 | 0 | 5 |
| 2 | Separate, no fallback | 8,784 | 482 | 280 | 35 | 55 | 0 | 738 | 0 | 4 |
| 2 | Separate, fallback | 8,817 | 487 | 336 | 0 | 59 | 46 | 714 | 0 | 4 |
| 1 | Standard joint | 15,531 | 709 | 256 | 6 | 162 | 0 | 801 | 1 | 7 |
| 1 | Stricter joint | 16,041 | 706 | 418 | 10 | 149 | 0 | 975 | 0 | 10 |
| 1 | Separate, no fallback | 16,680 | 700 | 383 | 67 | 87 | 0 | 1,054 | 0 | 9 |
| 1 | Separate, fallback | 16,665 | 722 | 470 | 0 | 94 | 57 | 1,033 | 0 | 8 |
| **All** | | **99,903** | **4,745** | **2,663** | **137** | **838** | **103** | **6,552** | **1** | **51** |

By law the same-pair counts were 1,757 for retirement of the original interaction, 1,772 for retirement of the newer interaction, 2,898 for persistent coexistence, 974 for immediate replacement and 144 for stationarity. The paths share seed prefixes and rerank after prior decisions. The counts describe observed selections and threshold applications. Comparisons among arms on their respective nominations include differences in which reviews they opened.

## Reproduction

The checker matches the five NPZ hashes to the registered output, the referenced study freeze to its model lock, and the full native JSON and NPZ hashes to the independent ledger-verification receipt. Using only original bases, feature bits, signed IDs and released labels, it reconstructs all three logits for each same-pair review. It checks each numerical branch against its native receipt and the state on the first eligible nonterminal service issue. It evaluates the curvature identities from the labels and logits independently of the branch code. [Registered protocol](../prototype/PROTOCOL.md) · [Archive hash receipt](../prototype/ledger_verification.json) · [Checker](check_coefficient_reviews.py)

The maximum absolute discrepancy with an issued probability was \(1.12\times10^{-16}\) after rounding upward. Each reconstructed loss and gain matched its recorded float, and every additive gain residual was zero. The largest absolute curvature-identity residuals were \(2.94\times10^{-14}\) nats for shrinking, \(2.85\times10^{-14}\) for strengthening and \(3.20\times10^{-14}\) for a sign flip, rounded upward.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_15/theory/check_coefficient_reviews.py
~~~
