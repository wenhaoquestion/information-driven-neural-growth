# Which calendar pairs can reach a four-leaf review?

**Exactly 69 of the 325 calendar pairs met the eight-observation rule at every one of the 22 field review openings.** They were the 23 hour thresholds crossed with each of the three day predicates. All 26 one-feature stumps were admissible at every opening. The remaining 256 pairs each have a physically impossible cell. No structurally feasible pair was lost to insufficient released A observations. The smallest count in a feasible cell was 11 at Fremont and 12 at Thomas. [Counts for every pair, feature and opening](calendar_support.json) · [Registered search and support rule](../BRIEF.md)

| Feature pair | Pairs | Cell that cannot occur | Eligible at every opening |
|---|---:|---|---:|
| Two distinct hour thresholds, ordered lower then higher | 253 | 01 | 0 |
| Two distinct day types, drawn from weekday, Saturday and Sunday | 3 | 11 | 0 |
| An hour threshold and a day type | 69 | All four occur | 69 |

At a global residual, the staged learner can consider 26 expanding topologies. The direct learner can also consider 69 four-leaf pairs, giving 95 expanding topologies in total. A fixed search restricted to one feature has 26 candidate stumps. Conditional on a previously admitted hour threshold, only three containing pairs can expand it. Conditional on an admitted day predicate, 23 can. These counts describe admissible topologies before using any outcomes for fitting or confirmation. They do not count offset combinations, refits or distinct deployed forecasts. [Model grammar](../prototype/PROTOCOL.md) · [Canonical pair list and extension counts](calendar_support.json)

## Exact review openings

The fit at scored issue *s* sees the four released origins from *s − d − 3* through *s − d*, inclusive, with delay *d*. The next review opens at *s + 3 + d*. Absolute issue 24 is January 2015 at Fremont and January 2024 at Thomas. Rows list the opening issues, available A counts in the four-block windows and the smallest of the 276 feasible pair-cell counts at each opening, all in chronological order.

| Site and delay | Opening issues | Available A per window | Smallest feasible cell |
|---|---|---|---|
| Fremont, 2 | 24, 29, 34, 39, 44 | 2,927 · 2,156 · 2,136 · 2,016 · 2,112 | 18 · 11 · 13 · 13 · 14 |
| Fremont, 1 | 24, 28, 32, 36, 40, 44 | 2,927 · 2,156 · 2,184 · 2,136 · 2,183 · 2,016 | 17 · 11 · 12 · 13 · 13 · 12 |
| Thomas, 2 | 24, 29, 34, 39, 44 | 2,927 · 2,232 · 2,280 · 2,112 · 2,352 | 17 · 13 · 12 · 12 · 14 |
| Thomas, 1 | 24, 28, 32, 36, 40, 44 | 2,927 · 2,232 · 2,304 · 2,184 · 2,207 · 2,304 | 18 · 13 · 12 · 13 · 13 · 14 |

The issue-44 openings are included on both clocks. After their fourth confirmation panel settles, no scored issue remains for a selected state to enter service. The other four delayed and five prompt openings per site can affect future issues. The JSON identifies the minimum-attaining pairs, both stump counts for every feature and all four observed cell counts for each pair. [Opening-by-opening numerical ledger](calendar_support.json)

## Three hour bands excluded by the four-cell rule

Let X mark hours at or after hour *a* and Z mark hours at or after hour *b*, with 1 ≤ *a* < *b* ≤ 23. At hours below *a* the pair is 00. From *a* through *b − 1* it is 10. From *b* onward it is 11. An hour with state 01 would have to fall below *a* while reaching or exceeding *b*. Every threshold pair therefore partitions the physical hours into **three nonempty contiguous bands**, even though a fully crossed fit can never see eight cases in the fourth cell.

For example, thresholds 08:00 and 17:00 can select residual offsets −1, +1 and −0.5 on hours 00–07, 08–16 and 17–23. All three offsets lie on the registered grid. Setting the unused 01 offset to any other allowable value leaves the 24 physical predictions unchanged. A single hour stump supplies at most two residual levels, so it cannot express these three distinct corrections exactly. A tree that split at 08:00 and then split only its upper child at 17:00 could express all three. The registered expansion grammar tests the fully crossed four-cell topology and excludes this pair regardless of sample size. This is a statement about residual corrections on top of the issued bank. It supplies no estimate of their forecast value. [Executable three-band example and geometry check](calendar_support.py)

The checker opened only timestamps, issue boundaries and features from the pinned issue archives and advanced the feedback tape at its original first-due times. Both A outcome values supplied the same unit of support. It verified original feature and release hashes, reconstructed the predicates from local calendar time, and compared all 7,150 four-cell tables with direct row binning. No bank probabilities, assessment labels, fitted states or forecast losses entered the calculation. [Pinned input contract](../evaluation/source/PROTOCOL.md) · [Reproducible checker and fixtures](calendar_support.py)
