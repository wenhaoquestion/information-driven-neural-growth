# Can one lower-order residual mimic a calendar triple?

**None of the 276 signed triples equals a signed pair or zero on the complete 144-cell grid.** There are 95 physical cross-axis pairs and 69 physical triples. With coefficients −1, −0.5, +0.5 and +1, the 380 pairs, 276 triples and zero yield **657 distinct logit corrections**. With the same interior base probability and fixed anchor, the logistic function preserves these distinctions at every cell. The nearest distinct pair functions disagree on six cells, as do the nearest distinct triple functions. These are counts of distinct inputs, with no assumption about their frequency or predictive importance. [Registered model families](../BRIEF.md) · [Calendar encoder](../../round_15/evaluation/calendar_base.py) · [Exact masks and nearest alternatives](public_identifiability.json)

## Full-grid distances

Write $H_h$ for the sign of hour ≥ $h$, $D_j$ for the one-versus-rest sign of day type $j$, and $R$ for the northbound sign. A triple is $cH_hD_jR$. If a candidate pair has a different coefficient magnitude, it disagrees on all 144 cells, as does the zero function. With equal magnitudes, choose the better coefficient sign. Let $m=\min(h,24-h)$ and $g=|h-s|$.

| Lower-order residual | Minimum Hamming distance over its coefficient sign |
|---|---:|
| $H_sD_i$ | 72 |
| $H_sR$ | $48+2\min(g,24-g)$ |
| $D_jR$ | $6m$ |
| $D_iR$, $i\ne j$ | $48+2m$ |

For example, omitting direction gives one unavoidable disagreement for each of the 72 hour–day cells. With $H_sR$, the sign ratio is $H_hH_sD_j$. The two cuts disagree on $g$ hours, and $D_j$ has one positive and two negative day types. Counting both directions gives the second row. For $D_iR$, the ratio is $H_hD_jD_i$, which reduces to $H_h$ for $i=j$. These ratios also identify exactly where disagreements occur.

The best unrestricted pair-or-zero distance is **$\min(6m,48)$**. For $h=1$ or $23$ it is 6 cells. It rises by 6 for each step toward the middle until $h=8$, remains at 48 through $h=16$, then falls symmetrically. Each distance from 6 to 42 occurs for 24 signed triples. Distance 48 occurs for the remaining 108. The JSON lists the closest signed pair identities for every physical triple and the complete positive-sign masks. Coefficient sign reversal complements the mask, and magnitude chooses 0.5 or 1. [Enumeration](public_identifiability.py) · [Per-triple catalog](public_identifiability.json)

The registered pair control excludes its commissioned anchor's physical pair. If $m<8$ and the excluded pair is $D_jR$, the minimum rises from $6m$ to 48. If $m>8$ and the excluded pair is $H_hR$, it rises from 48 to 50. At $m=8$ two different physical pairs attain 48. Every other single exclusion preserves the full-library minimum. All 26,220 signed-triple/anchor-pair cases were checked. [Exact exclusion counts](public_identifiability.json)

## What missing support can conceal

On a nonempty observed subset $O$, a triple and a single pair agree exactly if their coefficient magnitudes match and their sign-product ratio is constant on $O$ with the required relative coefficient sign. For $H_sD_i$, the ratio is $H_hH_sD_jD_iR$. The other pair ratios are given above. Thus restricting to one direction reduces the triple to a signed hour–day pair. A constant $H_h$ reduces it to a signed day–direction pair, and a constant $D_j$ reduces it to a signed hour–direction pair. Distinct magnitudes and zero remain distinguishable on any nonempty support.

Variation of each factor separately does not suffice. For example, retain weekday hours outside 08:00–15:59 and weekend hours inside that band, in both directions. The resulting 64 cells satisfy $D_{\rm weekday}=H_8H_{16}$. All three factors of $H_8D_{\rm weekday}R$ vary, yet the triple equals $H_{16}R$ on every retained cell. Thresholds can also coincide when their separating hours are absent. Two different day indicators become sign opposites if the third day type never appears.

For a triple at full-grid minimum distance $d$, omitting fewer than $d$ distinct cells cannot create a pair alias. Omitting exactly the disagreement cells of a nearest pair can. Conversely, **four well-chosen cells suffice to distinguish a specified triple from every single pair**. Take a reference cell and three neighbors, each changing only the hour-cut sign, the target day-type sign, or the direction. Every admissible pair omits one of those axes and cannot reproduce the opposite triple signs on its corresponding two cells. The code checked all 276 such certificates. Repeated observations of a cell add no new support. [Reproducible finite check](public_identifiability.py)

Reproduce with `python3 -B public_identifiability.py` in this directory. The calculation constructs the grid from the feature definitions, compares all 105,156 signed triple versus pair-or-zero combinations, and uses only standard-library integer arithmetic for the sign masks. It reads no source counts, validity masks, issued probabilities or model outcomes.
