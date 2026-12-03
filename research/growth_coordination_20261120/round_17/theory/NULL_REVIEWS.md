# False approvals on stationary controlled streams

With two-block release, fitted H=8 approved a false nominee in **21 of 431 reviews (4.87%)** opened while its incumbent was exactly correct. Across complete streams, **21 of 24 seeds (87.5%)** experienced such an approval. All 21 entered service. The corresponding named-tuple gate approved on 5 of 509 eligible reviews, affecting 5 of 24 seeds. The data-generating law had no triple throughout. [Stationary design and ledger fields](../prototype/STUDY_API.md) · [Independent archive check](check_null_reviews.py)

## Decisions when the incumbent was true

All 24 seeds commissioned the correct unit pair on both clocks. For each review, we compare the signed coefficients of the frozen incumbent with the known generating logit on the full feature cube. This makes a review eligible exactly when the incumbent was the true function throughout that review. A tiny nonzero coefficient still represents a different function. The checker also verifies each eligible incumbent's issued probability against the true probability on every archived shadow row. Every eligible review proposed a genuinely different function.

“Opened” includes reviews from incorrect incumbents. “Eligible” restricts the counts to reviews from the true incumbent. Upper and lower identify the first boundary reached as successive panels are released. Horizon denotes using all H panels without a crossing. Censored denotes terminal settlement before H panels without a crossing. Terminal crossings would count at their respective boundaries. All 24 seeds in every row opened at least one eligible review.

| Lag | Search | H | Opened | Eligible | Upper | Lower | Horizon | Censored | Seeds ever approving / 24 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | Coarse triples | 1 | 2,277 | 1,244 | 18 | 382 | 844 | 0 | 18/24 |
| 2 | Coarse triples | 8 | 1,323 | 516 | 23 | 491 | 2 | 0 | 23/24 |
| 2 | Fitted triples | 1 | 2,304 | 1,265 | 18 | 254 | 993 | 0 | 18/24 |
| 2 | Fitted triples | 8 | 1,174 | 431 | 21 | 400 | 7 | 3 | 21/24 |
| 2 | Named triple | 1 | 2,304 | 2,275 | 1 | 11 | 2,263 | 0 | 1/24 |
| 2 | Named triple | 8 | 571 | 509 | 5 | 106 | 386 | 12 | 5/24 |
| 2 | Fine triples | 8 | 1,234 | 514 | 20 | 475 | 16 | 3 | 20/24 |
| 2 | Fitted pairs | 8 | 1,033 | 469 | 20 | 420 | 27 | 2 | 20/24 |
| 1 | Coarse triples | 1 | 4,276 | 1,553 | 24 | 478 | 1,051 | 0 | 24/24 |
| 1 | Coarse triples | 8 | 1,728 | 427 | 23 | 399 | 5 | 0 | 23/24 |
| 1 | Fitted triples | 1 | 4,608 | 1,780 | 24 | 373 | 1,383 | 0 | 24/24 |
| 1 | Fitted triples | 8 | 1,424 | 430 | 22 | 397 | 10 | 1 | 22/24 |
| 1 | Named triple | 1 | 4,608 | 4,549 | 1 | 30 | 4,518 | 0 | 1/24 |
| 1 | Named triple | 8 | 634 | 571 | 3 | 100 | 449 | 19 | 3/24 |
| 1 | Fine triples | 8 | 1,624 | 381 | 24 | 344 | 13 | 0 | 24/24 |
| 1 | Fitted pairs | 8 | 1,237 | 365 | 23 | 316 | 25 | 1 | 23/24 |

## Evidence used and false forecasts served

Every eligible upper crossing was nonterminal and installed its nominee. No affected path recovered exact truth before its last issue. Consequently the number of upper crossings equals the number of seeds ever affected within each policy and clock. “Direct” counts panels actually served by an approved false nominee up to its next replacement or the end. “All false” also counts subsequent nonexact states. The latter includes predictions after further refits or swaps. It measures occupancy, with no counterfactual assignment of later losses to the first approval.

| Search | H | Lag 2 shadows used / discarded | Lag 2 direct / all false service panels | Lag 1 shadows used / discarded | Lag 1 direct / all false service panels |
|---|---:|---:|---:|---:|---:|
| Coarse triples | 1 | 1,244 / 0 | 222 / 2,120 | 1,553 / 0 | 192 / 3,055 |
| Coarse triples | 8 | 1,153 / 513 | 231 / 2,939 | 1,033 / 0 | 177 / 3,575 |
| Fitted triples | 1 | 1,265 / 0 | 246 / 2,078 | 1,780 / 0 | 250 / 2,828 |
| Fitted triples | 8 | 1,219 / 416 | 235 / 2,961 | 1,240 / 0 | 229 / 3,368 |
| Named triple | 1 | 2,275 / 0 | 58 / 58 | 4,549 / 0 | 13 / 59 |
| Named triple | 8 | 3,647 / 96 | 134 / 468 | 4,162 / 0 | 221 / 446 |
| Fine triples | 8 | 1,322 / 489 | 181 / 2,775 | 1,063 / 0 | 196 / 3,545 |
| Fitted pairs | 8 | 1,625 / 417 | 369 / 2,517 | 1,311 / 0 | 401 / 3,297 |

Each panel has 64 valid outcomes. Total scored service per policy and clock was 4,608 panels, or 294,912 cases. For delayed fitted H=8, initial false nominees directly served 15,040 cases, and all nonexact states together served 189,504 cases (64.26%). The checker reconstructs the stopping decision from the two original probability arrays, ignores later discarded shadows in the gain, and follows the installed tuple and coefficient through the first service and subsequent changes. It verifies the NPZ and event archive against the registered manifest and checks each of the 24 seed IDs. [Controlled archive manifest](../prototype/results/controlled.json)

## Why repeated reviews can approve on most seeds

At the opening of an eligible review, condition on the known stationary law, past arrivals and selected correction functions. Under that law the incumbent gives the correct conditional Bernoulli probabilities and the fresh rows are conditionally independent. The product of the nominee-to-incumbent realized-label likelihood ratios is a mean-one nonnegative martingale up to an authoritative release. Stopping at either boundary, at H or at terminal settlement gives a probability at most \(1/10\) of ever crossing the upper boundary **within this review**. Fixing a previously selected coefficient and using fresh outcomes are essential. An overlapping shadow released after the stopping decision adds no evidence. [Per-review theorem and release conditions](SEQUENTIAL.md)

A later eligible opening starts a new test at odds one. Summing the conditional bounds over possible openings gives \(E[N_{\rm upper}]\le 0.1\,E[N_{\rm eligible}]\), which permits a much larger probability of at least one false approval over 192 issues. The displayed denominators are adaptive. A qualifying review changes the state and removes the path from the exact-incumbent risk set until any recovery. The seed fractions report the observed frequency of at least one approval in these 24 stationary streams. Arms and clocks share those streams, and the pooled review fractions carry no independent-trials interpretation.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_17/theory/check_null_reviews.py
~~~
