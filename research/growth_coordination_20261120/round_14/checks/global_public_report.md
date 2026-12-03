# Does exhaustive search improve the next Spokane panel?

Searching all 1,006,781 states found a lower loss on the released history than any one-edit neighbor at **6 of 6** eligible delayed reviews and **10 of 12** prompt reviews. Serving the exhaustive winner immediately then **cost 226.550 nats under delayed release and 167.614 under prompt release** against the registered local-immediate policy over the full 2025 archive. Both comparisons use 8,061 settled hours, including 1,292 with at least 50 recorded passages. Both continued issuing forecasts for the 697 hours without an accepted outcome. [Preregistered endpoint](global_public_protocol.md) · [Sealed primary ledgers](../evaluation/execution_receipt.json) · [Monthly rankings, denominators and loss receipts](global_public_results.json)

| Publication clock | Global immediate loss | Local immediate loss | Global minus local, per 1,000 settled hours | Months better / tied / worse | Settled forecasts differing by more than 10⁻¹² |
| --- | ---: | ---: | ---: | ---: | ---: |
| Through two months before issue | 3,618.398 | 3,391.848 | +28.10 | 5 / 2 / 5 | 3,821 |
| Through preceding month | 2,891.368 | 2,723.755 | +20.79 | 4 / 3 / 5 | 3,560 |

Both immediate policies used the four most recently released months, the seasonal probabilities originally issued on those months and the same calendar dictionary. Global immediate could change both entries at once. Local immediate started at the registered warm anchor and could take one strictly improving edit from its previous state at each issue. The historical neighborhood comparison uses the separate **gated mutable-two incumbent**, which may have been waiting for a review or serving a different state. Of the 18 eligible reviews, all 16 strictly positive rounded historical gaps required two edits to reach the canonical global winner. On the two prompt issues with zero gap, a global optimum was reachable in one edit. The overlapping historical windows have no additive interpretation as future loss. [Ranking contract](global_search.md) · [Issued global and local forecasts](global_public_forecasts.csv.gz)

| 2025 month | Settled hours | Delayed historical gap | Delayed next-panel Δ | Prompt historical gap | Prompt next-panel Δ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Jan | 744 | 13.448 | +176.135 | 10.773 | +147.118 |
| Feb | 672 | — | −1.030 | 2.907 | +3.985 |
| Mar | 743 | 2.888 | −15.885 | 0.000281 | −0.000014 |
| Apr | 720 | — | −3.509 | 0.000080 | +0.000004 |
| May | 638 | 0.526 | −21.653 | 16.707 | +209.639 |
| Jun | 720 | — | +16.252 | 102.528 | −102.909 |
| Jul | 153 | 102.690 | −33.355 | 46.395 | −11.590 |
| Aug | 744 | — | +11.048 | 0 | +0.428 |
| Sep | 720 | 56.163 | +1.419 | 28.508 | −79.057 |
| Oct | 744 | — | +97.129 | 0 | 0 |
| Nov | 719 | 103.269 | 0 | 19.818 | 0 |
| Dec | 744 | — | 0 | 51.264 | 0 |

Historical gap is the best neighbor's past loss minus the global winner's past loss. The dash marks a gated review still pending. Next-panel Δ is global immediate minus local immediate on accepted outcomes. The largest delayed gap occurred at the November issue, yet the two immediate policies issued the same forecast for every settled November hour. On the prompt clock, exhaustive search saved 102.909 nats in June after losing 209.639 in May. Each clock examines the same 12 target months from a different assumed publication schedule. Actual historical publication timestamps and outcomes for the excluded hours are unavailable. [Every eligible history and winner](global_public_results.json) · [Source and clock registration](../evaluation/PROTOCOL.md)

**Cost.** Each clock ranked 12,081,372 states over 12 issues, versus 34,000 candidate ranks for registered local immediate. The global implementation compressed each released month into its 72 calendar cells and cached the four-block sufficient statistics. It prepared 15 distinct releases per clock, including 9,155 valid historical hours delayed and 9,130 prompt. Across the 12 ranking windows, valid exposures summed to 28,393 and 29,507. Each clock incurred 398,112,975 multiply-add terms to form weighted pair-product matrices. The largest combined catalog, score vector and four retained block-array footprint was 15,340,936 bytes, excluding temporary workspaces and Python objects. The local implementation recorded peak numeric state of 218,720 bytes delayed and 185,240 prompt under its native accounting. [Global work counters](global_public_results.json) · [Local resource counters](../evaluation/work.json)

On one ARM64 macOS run with single-thread matrix-library settings, global preparation, window scoring, ranking and issuing summed to 0.479 seconds delayed and 0.475 prompt. Reading and grouping both sealed ledgers and their neighborhood audit data took another 3.078 seconds, excluded from those totals. The original native local head spent 0.186 and 0.192 seconds on first and later scored issues plus scored and terminal releases, using its three-pass operation medians. Its warm commissioning was measured separately. The two implementations have different data structures and timing boundaries. [Machine settings and measured stages](global_public_results.json) · [Original timing passes](../evaluation/timing.json)

All 24 local-immediate served states and all 18 eligible gated proposals matched their published IDs. Comparing every archived immediate or eligible gated neighbor score with the independent expansion gave a maximum error below 1.4 × 10⁻¹¹ nat. Five months per clock had multiple equal rounded global minima. The shared solver rechecked 47 contenders per clock, including high-precision rounding checks, and none changed the provisional winner. An independent odds-based reconstruction matched all 17,516 issued global probabilities within 2.3 × 10⁻¹⁶ and both cumulative differences within 8.6 × 10⁻¹⁴ nat. This control isolates the observed paths taken by unrestricted and local immediate selection. It supplies no estimate of what a separately gated global search would have achieved. [Solver](global_scores.py) · [Public adapter](global_public.py) · [Independent check](global_public_verify.py) · [Verification receipt](global_public_verification.json) · [Deterministic fixture](global_public_fixture.json)
