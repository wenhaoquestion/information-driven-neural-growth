# Limiting adaptive forecast loss at the Thomas Street Overpass

On delayed release, protected warm-start growth saved 2.283 nats against the fixed warm fitted reference.

On prompt release, protected warm-start growth saved 3.480 nats against the fixed warm fitted reference.

Both release clocks gave the protected and reference policies exactly the same 581 observation shifts. The unrestricted proposal saved 3.745 nats over the fixed reference on delayed release. The quarter-smoothed calendar had the lowest observed total on each clock.

Each month from January through August 2026, every policy issued a probability of at least 25 pedestrian passages during each intended Seattle hour in each direction. This yielded 11,662 forecast direction-hours per policy, of which 11,662 settled, 5,484 were busy and 0 lacked a usable outcome. All model paths used the pinned January 2022–December 2025 warm edition and the same holdout. The clocks release each month’s observations after two or one month-starts. [Study registration](PROTOCOL.md) · [Source availability](source/README.md) · [Original panels](panels.csv.gz)

All eight target months settled completely. Every missing-label interval therefore reduces to the measured contrast. Published counts from a later City edition support this retrospective comparison. Original month-by-month publication vintages are unavailable.

## Forecast loss against the fixed reference

| Policy | Delayed nats | Per 1,000 valid | Policy − reference | Prompt nats | Per 1,000 valid | Policy − reference |
| --- | --- | --- | --- | --- | --- | --- |
| Protected, B=74.40 | 3,451.767 | 295.984 | -2.283 | 3,440.742 | 295.039 | -3.480 |
| Fixed warm fitted reference | 3,454.050 | 296.180 | +0.000 | 3,444.222 | 295.337 | +0.000 |
| Unrestricted warm-start proposal | 3,450.306 | 295.859 | -3.745 | 3,438.035 | 294.807 | -6.187 |
| Fixed 50:50 mixture | 3,450.926 | 295.912 | -3.124 | 3,439.420 | 294.925 | -4.802 |
| H=8 growth initialized empty | 3,465.373 | 297.151 | +11.322 | 3,447.602 | 295.627 | +3.380 |
| Seasonal calendar | 3,443.206 | 295.250 | -10.845 | 3,433.593 | 294.426 | -10.629 |
| Frozen warm pair | 3,443.206 | 295.250 | -10.845 | 3,433.593 | 294.426 | -10.629 |
| Structural bank | 3,443.027 | 295.235 | -11.024 | 3,431.003 | 294.204 | -13.219 |
| Quarter calendar | 3,430.662 | 294.174 | -23.388 | 3,411.989 | 292.573 | -32.232 |
| Pooled 144-cell calendar | 4,243.826 | 363.902 | +789.776 | 4,196.777 | 359.868 | +752.555 |
| Protected, B=14.88 | 3,453.495 | 296.132 | -0.555 | 3,443.386 | 295.265 | -0.836 |
| Protected, B=297.60 | 3,450.306 | 295.859 | -3.745 | 3,438.035 | 294.807 | -6.187 |
| B=74.40, no reinvestment | 3,451.767 | 295.984 | -2.283 | 3,440.769 | 295.041 | -3.453 |
| Bayesian lane mixture | 3,450.926 | 295.912 | -3.124 | 3,439.418 | 294.925 | -4.804 |

| Period | Direction | Issued | Valid | Missing | ≥25 | Delayed Δ | Lower | Upper | Prompt Δ | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026 | both | 11662 | 11662 | 0 | 5484 | -2.28 | -2.28 | -2.28 | -3.48 | -3.48 | -3.48 |
| 2026-01 | both | 1488 | 1488 | 0 | 428 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-02 | both | 1344 | 1344 | 0 | 443 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-03 | both | 1486 | 1486 | 0 | 502 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-04 | both | 1440 | 1440 | 0 | 699 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-05 | both | 1488 | 1488 | 0 | 823 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-06 | both | 1440 | 1440 | 0 | 868 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-07 | both | 1488 | 1488 | 0 | 952 | +0.00 | +0.00 | +0.00 | -1.21 | -1.21 | -1.21 |
| 2026-08 | both | 1488 | 1488 | 0 | 769 | -2.28 | -2.28 | -2.28 | -2.27 | -2.27 | -2.27 |
| 2026 | northbound | 5831 | 5831 | 0 | 2492 | +2.78 | +2.78 | +2.78 | +2.13 | +2.13 | +2.13 |
| 2026 | southbound | 5831 | 5831 | 0 | 2992 | -5.06 | -5.06 | -5.06 | -5.61 | -5.61 | -5.61 |
| 2026-01 | northbound | 744 | 744 | 0 | 175 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-01 | southbound | 744 | 744 | 0 | 253 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-02 | northbound | 672 | 672 | 0 | 192 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-02 | southbound | 672 | 672 | 0 | 251 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-03 | northbound | 743 | 743 | 0 | 217 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-03 | southbound | 743 | 743 | 0 | 285 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-04 | northbound | 720 | 720 | 0 | 323 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-04 | southbound | 720 | 720 | 0 | 376 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-05 | northbound | 744 | 744 | 0 | 377 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-05 | southbound | 744 | 744 | 0 | 446 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-06 | northbound | 720 | 720 | 0 | 404 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-06 | southbound | 720 | 720 | 0 | 464 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2026-07 | northbound | 744 | 744 | 0 | 451 | +0.00 | +0.00 | +0.00 | -0.70 | -0.70 | -0.70 |
| 2026-07 | southbound | 744 | 744 | 0 | 501 | +0.00 | +0.00 | +0.00 | -0.50 | -0.50 | -0.50 |
| 2026-08 | northbound | 744 | 744 | 0 | 353 | +2.78 | +2.78 | +2.78 | +2.84 | +2.84 | +2.84 |
| 2026-08 | southbound | 744 | 744 | 0 | 416 | -5.06 | -5.06 | -5.06 | -5.11 | -5.11 | -5.11 |

The delayed protected-minus-reference difference was +2.780 nats northbound and -5.063 southbound. Summing both directions gives the registered primary total.

The prompt protected-minus-reference difference was +2.132 nats northbound and -5.612 southbound. Summing both directions gives the registered primary total.

Known-case loss uses only settled indicators. The full interval substitutes the more or less favorable common binary label for both models on each missing direction-hour, with the original issue paths fixed. Unknown labels enter the protection ledger at their maximum possible loss, a distinct quantity. The two directions share a counter and release schedule. [Every policy by direction and month](scores.csv) · [All 91 contrasts and their sharp bounds](contrasts.csv) · [Primary bounds](bounds.csv) · [Attaining labels](bounds_witness.csv.gz)

## Distribution over all issued cases

| Clock | Policy vs reference | Valid | Lower row loss | Equal | Higher | Min Δ | 5% | Median | 95% | Max Δ | Material p changes issued | Δ on material valid | Δ on remaining valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | protect05 | 11662 | 809 | 10174 | 679 | -0.10079 | -0.00013 | +0.00000 | +0.00001 | +0.08175 | 1488 | -2.283 | +0.000 |
| delayed | proposal | 11662 | 809 | 10174 | 679 | -0.28726 | -0.00041 | +0.00000 | +0.00003 | +0.28282 | 1488 | -3.745 | +0.000 |
| delayed | half | 11662 | 809 | 10174 | 679 | -0.15391 | -0.00020 | +0.00000 | +0.00002 | +0.13144 | 1488 | -3.124 | +0.000 |
| delayed | empty8 | 11662 | 5799 | 0 | 5863 | -0.24616 | -0.06125 | +0.00000 | +0.05872 | +0.24227 | 11662 | +11.322 | +0.000 |
| delayed | bank | 11662 | 5873 | 0 | 5789 | -0.18853 | -0.04954 | +0.00000 | +0.05702 | +0.18080 | 11662 | -11.024 | +0.000 |
| delayed | protect01 | 11662 | 809 | 10174 | 679 | -0.02158 | -0.00003 | +0.00000 | +0.00000 | +0.01628 | 1488 | -0.555 | +0.000 |
| delayed | protect20 | 11662 | 809 | 10174 | 679 | -0.28726 | -0.00041 | +0.00000 | +0.00003 | +0.28282 | 1488 | -3.745 | +0.000 |
| delayed | no_reinvest | 11662 | 809 | 10174 | 679 | -0.10079 | -0.00013 | +0.00000 | +0.00001 | +0.08175 | 1488 | -2.283 | +0.000 |
| delayed | bayes | 11662 | 809 | 10174 | 679 | -0.15391 | -0.00020 | +0.00000 | +0.00002 | +0.13144 | 1488 | -3.124 | +0.000 |
| prompt | protect05 | 11662 | 1611 | 8686 | 1365 | -0.10176 | -0.00055 | +0.00000 | +0.00100 | +0.08236 | 2976 | -3.480 | +0.000 |
| prompt | proposal | 11662 | 1611 | 8686 | 1365 | -0.28557 | -0.00171 | +0.00000 | +0.00311 | +0.27964 | 2976 | -6.187 | +0.000 |
| prompt | half | 11662 | 1611 | 8686 | 1365 | -0.15295 | -0.00086 | +0.00000 | +0.00155 | +0.13008 | 2976 | -4.802 | +0.000 |
| prompt | empty8 | 11662 | 5933 | 0 | 5729 | -0.24420 | -0.05142 | +0.00000 | +0.04966 | +0.23903 | 11662 | +3.380 | +0.000 |
| prompt | bank | 11662 | 5763 | 0 | 5899 | -0.19988 | -0.05233 | +0.00000 | +0.05066 | +0.16686 | 11662 | -13.219 | +0.000 |
| prompt | protect01 | 11662 | 1611 | 8686 | 1365 | -0.02185 | -0.00011 | +0.00000 | +0.00021 | +0.01644 | 2976 | -0.836 | +0.000 |
| prompt | protect20 | 11662 | 1611 | 8686 | 1365 | -0.28557 | -0.00171 | +0.00000 | +0.00311 | +0.27964 | 2976 | -6.187 | +0.000 |
| prompt | no_reinvest | 11662 | 1611 | 8686 | 1365 | -0.10027 | -0.00054 | +0.00000 | +0.00099 | +0.08104 | 2976 | -3.453 | +0.000 |
| prompt | bayes | 11662 | 1611 | 8686 | 1365 | -0.15307 | -0.00086 | +0.00000 | +0.00156 | +0.13020 | 2976 | -4.804 | +0.000 |

Under delayed feedback, 809 settled cases contributed -9.154 nats, 679 contributed +6.870 and 10,174 had exactly equal losses. This preserves the full mass at zero.

Under prompt feedback, 1,611 settled cases contributed -14.671 nats, 1,365 contributed +11.191 and 8,686 had exactly equal losses. This preserves the full mass at zero.

The distribution includes exact ties. A material probability change exceeds 10⁻¹² in absolute value. Percentiles linearly interpolate adjacent sorted observations, and do not assign a loss to missing targets. The exports retain complete probability, probability-difference and observed loss distributions across registered strata and policy pairs. [Full spectra](spectra.csv) · [All disagreement contributions](disagreement_contributions.csv)

## Forecast gains, shift coverage and cost

On delayed release the protected-minus-reference difference was -0.196 nats per 1,000 settled cases. The unrestricted proposal saved 3.745 nats against reference; protection changed the proposal’s observed loss by +1.461 nats. At the same budget it changed covered busy shifts by +0 versus reference. Protected and reference probabilities differed materially on 1,488 of 11,662 intended rows. The lowest observed total among registered policies was quarter calendar at 3,430.662 nats.

On prompt release the protected-minus-reference difference was -0.298 nats per 1,000 settled cases. The unrestricted proposal saved 6.187 nats against reference; protection changed the proposal’s observed loss by +2.707 nats. At the same budget it changed covered busy shifts by +0 versus reference. Protected and reference probabilities differed materially on 2,976 of 11,662 intended rows. The lowest observed total among registered policies was quarter calendar at 3,411.989 nats.

| Clock | Policy | Mean exposure, intended | Observed Δ vs reference | Full lower | Full upper | Known shift-hit Δ | Lower | Upper | Issue µs/direction-hour |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | protect01 | 0.88077 | -0.555 | -0.555 | -0.555 | 0 | 0 | 0 | 74.248 |
| delayed | protect05 | 0.91307 | -2.283 | -2.283 | -2.283 | 0 | 0 | 0 | 81.527 |
| delayed | protect20 | 1.00000 | -3.745 | -3.745 | -3.745 | 0 | 0 | 0 | 143.600 |
| delayed | no_reinvest | 0.91307 | -2.283 | -2.283 | -2.283 | 0 | 0 | 0 | 126.611 |
| delayed | half | 0.50000 | -3.124 | -3.124 | -3.124 | 0 | 0 | 0 | 108.967 |
| delayed | bayes | 0.50000 | -3.124 | -3.124 | -3.124 | 0 | 0 | 0 | 138.272 |
| delayed | proposal | 1.00000 | -3.745 | -3.745 | -3.745 | 0 | 0 | 0 | 37.501 |
| delayed | empty8 | — | +11.322 | +11.322 | +11.322 | -6 | -6 | -6 | 9.319 |
| delayed | bank | — | -11.024 | -11.024 | -11.024 | 0 | 0 | 0 | 4.294 |
| delayed | base | — | -10.845 | -10.845 | -10.845 | -4 | -4 | -4 | 0.036 |
| delayed | quarter | — | -23.388 | -23.388 | -23.388 | 1 | 1 | 1 | 0.007 |
| delayed | cell144 | — | +789.776 | +789.776 | +789.776 | 12 | 12 | 12 | 0.005 |
| prompt | protect01 | 0.76163 | -0.836 | -0.836 | -0.836 | 0 | 0 | 0 | 112.239 |
| prompt | protect05 | 0.82649 | -3.480 | -3.480 | -3.480 | 0 | 0 | 0 | 85.743 |
| prompt | protect20 | 1.00000 | -6.187 | -6.187 | -6.187 | 0 | 0 | 0 | 118.142 |
| prompt | no_reinvest | 0.82586 | -3.453 | -3.453 | -3.453 | 0 | 0 | 0 | 101.712 |
| prompt | half | 0.50000 | -4.802 | -4.802 | -4.802 | 0 | 0 | 0 | 70.870 |
| prompt | bayes | 0.50005 | -4.804 | -4.804 | -4.804 | 0 | 0 | 0 | 85.171 |
| prompt | proposal | 1.00000 | -6.187 | -6.187 | -6.187 | 0 | 0 | 0 | 45.735 |
| prompt | empty8 | — | +3.380 | +3.380 | +3.380 | -2 | -2 | -2 | 11.538 |
| prompt | bank | — | -13.219 | -13.219 | -13.219 | -1 | -1 | -1 | 3.296 |
| prompt | base | — | -10.629 | -10.629 | -10.629 | -2 | -2 | -2 | 0.039 |
| prompt | quarter | — | -32.232 | -32.232 | -32.232 | 3 | 3 | 3 | 0.007 |
| prompt | cell144 | — | +752.555 | +752.555 | +752.555 | 9 | 9 | 9 | 0.005 |

## Loss allowance and exposure to the proposal

The warm-selected reference keeps its correction fixed while the calendar base updates. The adaptive proposal begins at the same tuple and coefficient, then tests unblended future evidence for up to eight released panels before changing. Each protected monthly issue blends the two already-issued forecast vectors at one exposure λ. The primary allowance is 74.40 nats, or 0.05 × 1,488 intended rows per possible panel. At most half the free capital can be reserved at each issue.

| Clock | Policy | B nats | Min λ | Mean λ, intended | Mean λ, material endpoint gaps | Max λ | Issues λ≈1 | Issues λ≈0 | Max outstanding nats | Min free nats | Final realized gain | Pessimistic gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | protect01 | 14.88 | 0.06555 | 0.88077 | 0.06555 | 1.00000 | 7 | 0 | 7.440 | 7.440 | +0.555 | +0.555 |
| delayed | protect05 | 74.40 | 0.31867 | 0.91307 | 0.31867 | 1.00000 | 7 | 0 | 37.200 | 37.200 | +2.283 | +2.283 |
| delayed | protect20 | 297.60 | 1.00000 | 1.00000 | 1.00000 | 1.00000 | 8 | 0 | 127.035 | 170.565 | +3.745 | +3.745 |
| delayed | no_reinvest | 74.40 | 0.31867 | 0.91307 | 0.31867 | 1.00000 | 7 | 0 | 37.200 | 37.200 | +2.283 | +2.283 |
| delayed | half | — | 0.50000 | 0.50000 | 0.50000 | 0.50000 | 0 | 0 | — | — | +3.124 | — |
| delayed | bayes | — | 0.50000 | 0.50000 | 0.50000 | 0.50000 | 0 | 0 | — | — | +3.124 | — |
| prompt | protect01 | 14.88 | 0.06496 | 0.76163 | 0.06590 | 1.00000 | 6 | 0 | 7.580 | 7.440 | +0.836 | +0.836 |
| prompt | protect05 | 74.40 | 0.31608 | 0.82649 | 0.32008 | 1.00000 | 6 | 0 | 37.803 | 37.200 | +3.480 | +3.480 |
| prompt | protect20 | 297.60 | 1.00000 | 1.00000 | 1.00000 | 1.00000 | 8 | 0 | 127.799 | 169.801 | +6.187 | +6.187 |
| prompt | no_reinvest | 74.40 | 0.31608 | 0.82586 | 0.31758 | 1.00000 | 6 | 0 | 37.200 | 37.200 | +3.453 | +3.453 |
| prompt | half | — | 0.50000 | 0.50000 | 0.50000 | 0.50000 | 0 | 0 | — | — | +4.802 | — |
| prompt | bayes | — | 0.50000 | 0.50005 | 0.50021 | 0.50042 | 0 | 0 | — | — | +4.804 | — |

| Clock | Issue | Material endpoint gaps | λ | B | Free before issue | Capacity | Charge at full λ | Reserved | Settled gain | Missing charge | Capital after release |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 2026-01 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| delayed | 2026-02 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| delayed | 2026-03 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| delayed | 2026-04 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| delayed | 2026-05 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| delayed | 2026-06 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| delayed | 2026-07 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| delayed | 2026-08 | 1488 | 0.31867 | 74.40 | 74.400 | 37.200 | 127.035 | 37.200 | +2.283 | 0.000 | 76.683 |
| prompt | 2026-01 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| prompt | 2026-02 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| prompt | 2026-03 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| prompt | 2026-04 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| prompt | 2026-05 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| prompt | 2026-06 | 0 | 1.00000 | 74.40 | 74.400 | 37.200 | 0.000 | 0.000 | +0.000 | 0.000 | 74.400 |
| prompt | 2026-07 | 1488 | 0.31608 | 74.40 | 74.400 | 37.200 | 127.799 | 37.200 | +1.206 | 0.000 | 75.606 |
| prompt | 2026-08 | 1488 | 0.32408 | 74.40 | 75.606 | 37.803 | 126.763 | 37.803 | +2.273 | 0.000 | 77.880 |

On delayed release, first material disagreement between reference and proposal occurred in 2026-08. The first λ materially below one was 2026-08, and the first materially above zero was 2026-01. An equal-endpoint issue can have λ=1 and zero charge.

On prompt release, first material disagreement between reference and proposal occurred in 2026-07. The first λ materially below one was 2026-07, and the first materially above zero was 2026-01. An equal-endpoint issue can have λ=1 and zero charge.

On delayed feedback the largest allowance incurred -0.0000 nats relative to the unrestricted proposal. Reinvestment changed primary guarded loss by +0.0000 nats relative to the same allowance with positive credits discarded.

On prompt feedback the largest allowance incurred -0.0000 nats relative to the unrestricted proposal. Reinvestment changed primary guarded loss by -0.0270 nats relative to the same allowance with positive credits discarded.

At settlement, known targets contribute the original protected gain over reference. Permanently missing targets spend their quoted row-level maximum. Unsettled issues remain reserved. The registered guard limits loss above the fixed reference on every prefix for any completion of missing labels. The no-reinvestment control caps each pessimistic gain at zero before crediting capital. Bayes uses separate delay lanes and valid summed log likelihood divided by M per update. For delay d, its observed cumulative loss divided by M is at most the sum of the best fixed endpoint’s normalized loss in each lane plus d × ln 2. The guard instead limits loss relative to a single prespecified reference across every binary completion. [Monthly original issue and settlement receipts](wrapper_months.csv) · [Row-level reservations](row_liabilities.csv.gz) · [Chronology](issues.jsonl.gz)

| Clock | Policy | Signed anchor | Initial residual | Coefficient | Final residual | Coefficient | Holdout issues | Reviews | Upper crossings | Installed | Terminal passed | Censored | First changed service |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | reference | 0 | 157 | -0.13698 | 157 | -0.13698 | 8 | 0 | 0 | 0 | 0 | 0 | Never |
| delayed | proposal | 0 | 157 | -0.13698 | 124 | +0.15031 | 8 | 3 | 1 | 1 | 0 | 1 | 2026-08 |
| delayed | empty8 | 0 | 0 | +0.00000 | 124 | +0.10920 | 8 | 4 | 3 | 3 | 0 | 1 | 2026-03 |
| prompt | reference | 0 | 157 | -0.13562 | 157 | -0.13562 | 8 | 0 | 0 | 0 | 0 | 0 | Never |
| prompt | proposal | 0 | 157 | -0.13562 | 124 | +0.14999 | 8 | 3 | 1 | 1 | 0 | 1 | 2026-07 |
| prompt | empty8 | 0 | 0 | +0.00000 | 124 | +0.10861 | 8 | 4 | 3 | 3 | 0 | 1 | 2026-02 |

On delayed release, 6 of 8 target panel releases could alter a subsequent holdout issue. The proposal closed 3 reviews, with 1 upper crossings, 1 lower crossings and 1 terminal censors. Its actually served changes began in 2026-08 (fresh gain +3.801 nats).

On prompt release, 7 of 8 target panel releases could alter a subsequent holdout issue. The proposal closed 3 reviews, with 1 upper crossings, 1 lower crossings and 1 terminal censors. Its actually served changes began in 2026-07 (fresh gain +4.089 nats).

Comparisons and shadow evidence for the proposal used its original unblended forecasts. Each structural installation has a fresh evidence trajectory separate from the protected forecast’s capital. A terminal crossing cannot alter an earlier service decision. This counter does not reveal a true interaction or its optimal strength. [Served states](service.csv) · [Opened reviews and outcomes](reviews.csv)

## Where the observation shifts go

At monthly issue, each path chose the direction with higher unrounded probability for each hour and ranked those candidates for floor(H/10) one-hour shifts. H is the full intended hour count. At most one direction of an hour can be selected. The same fixed hash breaks ties on every path. A hit is a selected direction-hour with at least 25 measured passages.

| Policy | Delayed shifts | Known hits | Unknown shifts | Possible hits | Σ issued p | Prompt shifts | Known hits | Unknown shifts | Possible hits | Σ issued p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Protected, B=74.40 | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |
| Fixed warm fitted reference | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |
| Unrestricted warm-start proposal | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |
| Fixed 50:50 mixture | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |
| H=8 growth initialized empty | 581 | 544 | 0 | 544–544 | 521.0 | 581 | 547 | 0 | 547–547 | 521.1 |
| Seasonal calendar | 581 | 546 | 0 | 546–546 | 515.4 | 581 | 547 | 0 | 547–547 | 515.6 |
| Frozen warm pair | 581 | 546 | 0 | 546–546 | 515.4 | 581 | 547 | 0 | 547–547 | 515.6 |
| Structural bank | 581 | 550 | 0 | 550–550 | 520.0 | 581 | 548 | 0 | 548–548 | 518.4 |
| Quarter calendar | 581 | 551 | 0 | 551–551 | 513.2 | 581 | 552 | 0 | 552–552 | 515.1 |
| Pooled 144-cell calendar | 581 | 562 | 0 | 562–562 | 504.8 | 581 | 558 | 0 | 558–558 | 505.6 |
| Protected, B=14.88 | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |
| Protected, B=297.60 | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |
| B=74.40, no reinvestment | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |
| Bayesian lane mixture | 581 | 550 | 0 | 550–550 | 519.7 | 581 | 549 | 0 | 549–549 | 519.9 |

| Clock | Policy vs reference | Shared shifts | Shared unknown | First only | Reference only | Known hit Δ | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | protect05 | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | proposal | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | half | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | empty8 | 537 | 0 | 44 | 44 | -6 | -6 | -6 |
| delayed | base | 517 | 0 | 64 | 64 | -4 | -4 | -4 |
| delayed | bank | 535 | 0 | 46 | 46 | 0 | 0 | 0 |
| delayed | protect01 | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | protect20 | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | no_reinvest | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | bayes | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | quarter | 424 | 0 | 157 | 157 | 1 | 1 | 1 |
| delayed | cell144 | 381 | 0 | 200 | 200 | 12 | 12 | 12 |
| prompt | protect05 | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | proposal | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | half | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | empty8 | 561 | 0 | 20 | 20 | -2 | -2 | -2 |
| prompt | base | 523 | 0 | 58 | 58 | -2 | -2 | -2 |
| prompt | bank | 536 | 0 | 45 | 45 | -1 | -1 | -1 |
| prompt | protect01 | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | protect20 | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | no_reinvest | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | bayes | 581 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | quarter | 430 | 0 | 151 | 151 | 3 | 3 | 3 |
| prompt | cell144 | 388 | 0 | 193 | 193 | 9 | 9 | 9 |

A uniform feasible schedule under the same resource constraint has 581 expected shifts and between 273.23 and 273.23 expected busy shifts. Positive hit differences favor the first plan. Shared unknown selections cancel exactly, so only one-sided missing slots widen the paired interval. Staffing effects and monetary costs were unobserved. [Complete selected slots](schedule.csv.gz) · [Policy schedules by direction and month](allocations_by_policy.csv) · [All overlap bounds](allocation_contrasts.csv) · [Uniform plan](uniform_allocation.csv)

| Clock | Threshold | Protected alerts | Known alerts | Unknown | False alarms | Misses | Flips vs reference | On, y=0/1 | Off, y=0/1 | Unknown on/off | Known cost Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 0.20 | 7009 | 7009 | 0 | 1597 | 72 | 26 | 16/10 | 0/0 | 0/0 | -4.80 |
| delayed | 0.50 | 5837 | 5837 | 0 | 857 | 504 | 0 | 0/0 | 0/0 | 0/0 | +0.00 |
| delayed | 0.80 | 2859 | 2859 | 0 | 284 | 2909 | 0 | 0/0 | 0/0 | 0/0 | +0.00 |
| prompt | 0.20 | 6979 | 6979 | 0 | 1567 | 72 | 26 | 16/10 | 0/0 | 0/0 | -4.80 |
| prompt | 0.50 | 5832 | 5832 | 0 | 852 | 504 | 4 | 0/0 | 0/4 | 0/0 | +2.00 |
| prompt | 0.80 | 2868 | 2868 | 0 | 283 | 2899 | 0 | 0/0 | 0/0 | 0/0 | +0.00 |

On delayed release, all 581 protected shifts matched reference, including 550 known busy shifts. Unconstrained alerts changed 26, 0 and 0 times at the three thresholds. A probability change can alter an alert while leaving the top-ranked departure times and directions unchanged.

On prompt release, all 581 protected shifts matched reference, including 549 known busy shifts. Unconstrained alerts changed 26, 4 and 0 times at the three thresholds. A probability change can alter an alert while leaving the top-ranked departure times and directions unchanged.

These alerts have no monthly capacity limit. The illustrative cost weights false alarms by t and misses by 1−t on settled targets. [All threshold decisions](decisions.csv) · [All paired alert switches](action_switches.csv)

## What each deployable path costs

| Clock | Policy | Native components plus one calendar | Warm seconds | First scored native issue s | Issue µs/direction-hour | Release µs/direction-hour | Peak retained numeric bound B | All shift ranking ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | protect05 | reference+proposal+protect05 | 0.365 | 0.8266 | 81.527 | 0.381 | 5,157,376 | 3.89 |
| delayed | reference | reference | 0.173 | 0.4430 | 38.054 | 0.117 | 2,561,696 | 4.60 |
| delayed | proposal | proposal | 0.125 | 0.3685 | 37.501 | 0.163 | 2,561,696 | 5.29 |
| delayed | half | reference+proposal+half | 0.506 | 1.1932 | 108.967 | 0.339 | 5,133,968 | 4.87 |
| delayed | empty8 | empty8 | 0.140 | 0.0250 | 9.319 | 0.163 | 401,672 | 4.16 |
| delayed | base | calendar | 0.013 | 0.0000 | 0.036 | 0.115 | 34,448 | 4.05 |
| delayed | anchor | anchor | 0.189 | 0.0003 | 0.072 | 0.118 | 141,656 | 5.20 |
| delayed | bank | bank | 0.256 | 0.0172 | 4.294 | 2.358 | 352,520 | 4.68 |
| delayed | quarter | calendar | 0.007 | 0.0000 | 0.007 | 0.095 | 14,496 | 5.58 |
| delayed | cell144 | calendar | 0.004 | 0.0000 | 0.005 | 0.051 | 5,280 | 8.76 |
| delayed | protect01 | reference+proposal+protect01 | 0.346 | 0.7917 | 74.248 | 0.387 | 5,157,376 | 5.50 |
| delayed | protect20 | reference+proposal+protect20 | 0.270 | 1.5217 | 143.600 | 0.715 | 5,157,376 | 6.02 |
| delayed | no_reinvest | reference+proposal+no_reinvest | 0.640 | 1.4008 | 126.611 | 0.389 | 5,157,376 | 5.41 |
| delayed | bayes | reference+proposal+bayes | 0.595 | 1.5454 | 138.272 | 1.129 | 5,157,392 | 4.01 |
| prompt | protect05 | reference+proposal+protect05 | 0.302 | 0.9281 | 85.743 | 0.378 | 5,124,352 | 3.28 |
| prompt | reference | reference | 0.129 | 0.3933 | 33.786 | 0.118 | 2,561,696 | 4.25 |
| prompt | proposal | proposal | 0.154 | 0.4696 | 45.735 | 0.168 | 2,561,696 | 3.86 |
| prompt | half | reference+proposal+half | 0.231 | 0.7722 | 70.870 | 0.307 | 5,112,448 | 3.44 |
| prompt | empty8 | empty8 | 0.134 | 0.0368 | 11.538 | 0.214 | 324,368 | 4.60 |
| prompt | base | calendar | 0.012 | 0.0000 | 0.039 | 0.117 | 32,960 | 4.16 |
| prompt | anchor | anchor | 0.144 | 0.0007 | 0.151 | 0.125 | 88,088 | 4.37 |
| prompt | bank | bank | 0.134 | 0.0139 | 3.296 | 1.688 | 298,952 | 4.39 |
| prompt | quarter | calendar | 0.007 | 0.0000 | 0.007 | 0.095 | 13,008 | 3.53 |
| prompt | cell144 | calendar | 0.004 | 0.0000 | 0.005 | 0.053 | 3,792 | 3.29 |
| prompt | protect01 | reference+proposal+protect01 | 0.364 | 1.2135 | 112.239 | 0.382 | 5,124,352 | 3.88 |
| prompt | protect20 | reference+proposal+protect20 | 0.364 | 1.3143 | 118.142 | 0.346 | 5,124,352 | 3.13 |
| prompt | no_reinvest | reference+proposal+no_reinvest | 0.367 | 1.0945 | 101.712 | 0.481 | 5,124,352 | 3.51 |
| prompt | bayes | reference+proposal+bayes | 0.333 | 0.9333 | 85.171 | 0.453 | 5,124,360 | 4.91 |

The primary standalone protected issue cost was 81.527 µs per intended direction-hour on delayed release, using the fully assembled native policy and one calendar. Pricing the co-executed pair and wrapper as separate components gives 72.075 µs. Adding separate endpoint, wrapper and calendar medians gives 72.052 µs. After the first scored commissioning call, the primary standalone head alone needed 12.197 µs per remaining direction-hour. The actual pair’s own high-water mark was 5,055,880 retained numeric bytes.

The primary standalone protected issue cost was 85.743 µs per intended direction-hour on prompt release, using the fully assembled native policy and one calendar. Pricing the co-executed pair and wrapper as separate components gives 74.518 µs. Adding separate endpoint, wrapper and calendar medians gives 74.489 µs. After the first scored commissioning call, the primary standalone head alone needed 7.048 µs per remaining direction-hour. The actual pair’s own high-water mark was 5,058,856 retained numeric bytes.

| Clock | Wrapper | Endpoint reads | Rows priced | Price calls | Grouped price evaluations | Dense equivalent rows | Dense cross-check rows | Bisections | Nontrivial blended rows | Pending bytes written | Own retained peak B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | protect05 | 23324 | 11662 | 65 | 7215 | 96720 | 4464 | 62 | 1488 | 279888 | 71424 |
| delayed | half | 23324 | 11662 | 0 | 0 | 0 | 0 | 0 | 11662 | 186592 | 47616 |
| delayed | protect01 | 23324 | 11662 | 65 | 7215 | 96720 | 4464 | 62 | 1488 | 279888 | 71424 |
| delayed | protect20 | 23324 | 11662 | 1 | 111 | 1488 | 1488 | 0 | 0 | 279888 | 71424 |
| delayed | no_reinvest | 23324 | 11662 | 65 | 7215 | 96720 | 4464 | 62 | 1488 | 279888 | 71424 |
| delayed | bayes | 23324 | 11662 | 0 | 0 | 0 | 0 | 0 | 11662 | 279888 | 71440 |
| prompt | protect05 | 23324 | 11662 | 194 | 21470 | 288672 | 104160 | 186 | 2976 | 279888 | 35712 |
| prompt | half | 23324 | 11662 | 0 | 0 | 0 | 0 | 0 | 11662 | 186592 | 23808 |
| prompt | protect01 | 23324 | 11662 | 130 | 14430 | 193440 | 8928 | 124 | 2976 | 279888 | 35712 |
| prompt | protect20 | 23324 | 11662 | 2 | 222 | 2976 | 2976 | 0 | 0 | 279888 | 35712 |
| prompt | no_reinvest | 23324 | 11662 | 194 | 21470 | 288672 | 104160 | 186 | 2976 | 279888 | 35712 |
| prompt | bayes | 23324 | 11662 | 0 | 0 | 0 | 0 | 0 | 11662 | 279888 | 35720 |

| Clock | Head | Warm tuple fits | Warm bisections | Holdout searches | Holdout tuple fits | Holdout bisections | Shadow rows | Retired shadow rows | Issued bank expert × rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | reference | 69 | 2829 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | proposal | 69 | 2829 | 3 | 207 | 8487 | 11662 | 2928 | 0 |
| delayed | empty8 | 0 | 0 | 4 | 276 | 11316 | 11662 | 4320 | 0 |
| delayed | bank | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6449086 |
| prompt | reference | 69 | 2829 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | proposal | 69 | 2829 | 3 | 207 | 8487 | 11662 | 0 | 0 |
| prompt | empty8 | 0 | 0 | 4 | 276 | 11316 | 11662 | 0 | 0 |
| prompt | bank | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6449086 |

Each wrapper needs both standalone reference and proposal heads, one shared seasonal calendar and the quoted wrapper arithmetic. Primary deployment timings add one standalone calendar to the median native time for a fully assembled policy, including its required endpoint heads and mixture. Primary retained memory adds that complete policy’s simultaneous high-water mark to the external calendar peak. Quarter and pooled calendars run directly. The CSV additionally prices the co-executed pair and wrapper separately and gives the independent endpoint component sum. The instrumented pair timing includes native validation and nested endpoint measurement. The fixed reference and adaptive proposal have separate warm commissioning costs. Calendar-only policies have a direct standalone benchmark. Head profiling, schedule timing, raw audit storage and trace peaks are reported separately; none of these timings measures intervention costs. [Complete-deployment timing](standalone_costs.json) · [Complete resource and native counter table](costs.csv) · [Native timings](timing.json) · [Native work](work.json) · [Allocation traces](allocations.json) · [Independent calendar benchmark](base_costs.json) · [Schedule work](schedule_costs.json)

## Reproduction

[Fresh review to actual subsequent service](review_service.csv) · [Original shadow evidence and discarded rows](stage_service.csv) · [Runs of unchanged correction](state_runs.csv) · [Independent exposure/capital checks](exposure.json) · [Independent fresh-state reproduction](reproduction.json) · [Public independent verifier](verify.py)

In this directory, `python3 outcomes.py --directory .` regenerates score distributions, constrained schedules and sharp bounds from the recorded panels. The deterministic numerical products are content-checked. Run `python3 base_costs.py --directory .` for standalone calendars and `python3 make_report.py` to regenerate the export tables and this report. [Execution receipt](execution_receipt.json) · [Numerical seal](implementation_lock.json) · [Source receipt](source/source_receipt.json)
