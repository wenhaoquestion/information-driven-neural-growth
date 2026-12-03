# How quickly the fixed bank found the subgroup

Under permanent B outage, four released post-change blocks moved **99.15%** of the bank weight onto stumps using X. The exact generating stump held **36.60%**. The bank expressed nearly the full subgroup probability change before the A-support tree did. On two-block feedback its early expected A loss was **38.296 nats/64**, against **40.268** for growth. Late in the same streams growth narrowly led, **36.730 versus 36.759**. Under parity neither method consistently recovered the interaction. [Original controlled manifest](../prototype/results/controlled.json) · [Representational limits](CAPACITY.md)

## The first changed releases

These are original subgroup forecasts, averaged over 24 seeds. The exact stump uses X with child offsets (−1,+1). The X family contains all 110 unequal-child stumps on X. The base column is its posterior weight. The named expert’s forecast contribution is its weighted sum of busy probabilities divided by the bank’s total predicted busy count over the same hours, calculated within seed before averaging. All four columns are percentages. The final columns measure the change relative to the issued base probability, averaged on X=+1 hours minus the same quantity on X=−1 hours, in percentage points. Delay 2 / delay 1 is shown for the two learned policies.

| Available history at issue | Exact stump weight | X family | Base | Named contribution | Bank contrast, 2 / 1 | Growth contrast, 2 / 1 |
|---|---:|---:|---:|---:|---:|---:|
| Stable, blocks 24–55 | <.00001 | 1.79 | 74.40 | <.00001 | −.03 / −.02 | −.01 / −.15 |
| Changed hours before first changed release | <.00001 | 2.26 | 77.00 | <.00001 | −.04 / −.01 | −.14 / −.30 |
| One changed release | .00014 | 5.90 | 74.85 | .00014 | .73 / .75 | .80 / −.38 |
| Two | 1.45 | 36.40 | 50.67 | 1.40 | 8.49 / 8.43 | .68 / .80 |
| Three | 12.29 | 84.88 | 11.80 | 11.81 | 25.88 / 26.06 | 1.02 / 5.21 |
| Four | 36.60 | 99.15 | .70 | 36.51 | 41.48 / 41.38 | 6.30 / 9.83 |
| Late, blocks 72–215 | 33.84 | 99.58 | .34 | 33.70 | 43.29 / 43.29 | 43.71 / 41.22 |

The first four columns show the delayed clock. At the first through fourth changed releases, both clocks see the identical four original training blocks with the identical known A readings, so their weights agree. Their next physical panels differ by one issue. On the prompt clock late weights were 33.78% on the exact stump, 99.57% on X, .34% on base, and the named expert contributed 33.62% of predicted busy mass. The true late subgroup contrast was 43.96 points, while root and legacy contrasts both had magnitude below .01 point on both clocks.

For the interaction law the actual offset is XZ. There is no correct named single stump. Late delayed weight on the specific (−1,+1) X expert was **.000161%**, total X weight was **2.02%**, and base weight was **75.81%**. The true contrast between XZ=+1 and XZ=−1 was 43.99 points. The delayed bank and growing tree produced respectively −.0002 and +.0115 points. With prompt feedback they produced +.0067 and +1.0061 points. These contrasts measure realized service on the finite covariate panels. The tree’s capacity to express parity did not guarantee discovery.

## Loss on original service

Each cell gives **realized / generating-law expected** A log loss per original 64-hour panel. Every physical A outcome enters the realized diagnostic; expectation replaces that bit by its original true busy probability at the same issued inputs. Smaller values are better. The windows are the registered early change [56,72), late change [72,216) and whole deployment [24,216).

| Law | Delay | Window | Bank | A-support tree | Legacy tree | Root |
|---|---:|---|---:|---:|---:|---:|
| subgroup | 2 | early | 38.134 / 38.296 | 40.058 / 40.268 | 43.241 / 43.263 | 43.255 / 43.270 |
| subgroup | 2 | late | 36.707 / 36.759 | 36.662 / 36.730 | 43.226 / 43.215 | 43.232 / 43.227 |
| subgroup | 2 | deployed | 37.780 / 37.838 | 37.933 / 37.997 | 43.110 / 43.098 | 43.112 / 43.105 |
| subgroup | 1 | early | 37.745 / 37.882 | 39.677 / 39.927 | 43.230 / 43.252 | 43.240 / 43.264 |
| subgroup | 1 | late | 36.697 / 36.761 | 37.115 / 37.211 | 43.215 / 43.207 | 43.225 / 43.217 |
| subgroup | 1 | deployed | 37.739 / 37.804 | 38.253 / 38.345 | 43.100 / 43.096 | 43.105 / 43.099 |
| interaction | 2 | early | 43.303 / 43.264 | 43.537 / 43.503 | 43.301 / 43.283 | 43.315 / 43.287 |
| interaction | 2 | late | 43.303 / 43.243 | 43.578 / 43.507 | 43.342 / 43.275 | 43.348 / 43.282 |
| interaction | 2 | deployed | 43.158 / 43.114 | 43.410 / 43.349 | 43.202 / 43.144 | 43.204 / 43.148 |
| interaction | 1 | early | 43.311 / 43.260 | 43.582 / 43.531 | 43.293 / 43.260 | 43.312 / 43.276 |
| interaction | 1 | late | 43.303 / 43.240 | 43.498 / 43.440 | 43.314 / 43.247 | 43.340 / 43.269 |
| interaction | 1 | deployed | 43.157 / 43.112 | 43.366 / 43.317 | 43.179 / 43.127 | 43.197 / 43.139 |

Across whole-deployment seed means, the bank beat growth on expected subgroup loss in 20/24 delayed and 18/24 prompt streams. In the late window the counts were 11/24 and 12/24, respectively. Under interaction those counts were 19/24 delayed and 20/24 prompt in both windows. All comparisons had zero ties at 10⁻⁸ nat/64. These are service diagnostics on the common latent stream; the primary A-support versus legacy withheld-reading comparison is separate.

## Work paid for these paths

Per stream the bank issued **16,355,328 expert-hour equivalents** over 192 scored panels and scored a mean **12,273,428** on the A readings that arrived. It retained four 1,331-entry score vectors, 42,592 bytes, and a 10,648-byte prior vector. The published bank implementation also records 256,472 bytes of expert metadata separately from peak numeric state. The following figures list delayed / prompt values, averaged over seeds. Candidate-row equivalents describe historical tree search. The bank uses grouped contractions to execute its expert-row equivalents, so those counts and elapsed time describe different aspects of cost.

| Law | Policy | Scored candidate-row equivalents, millions | Recorded total ms per stream | Peak state arrays, bytes |
|---|---|---:|---:|---:|
| subgroup | bank | — | 83.20 / 74.57 | 65,016 / 59,128 |
| subgroup | a_support | 12.680 / 14.769 | 71.14 / 76.15 | 87,808 / 85,376 |
| subgroup | legacy | 0.648 / 0.630 | 58.81 / 60.29 | 87,808 / 85,376 |
| subgroup | root | 0.115 / 0.144 | 55.22 / 57.12 | 87,808 / 85,376 |
| interaction | bank | — | 106.92 / 91.49 | 65,016 / 59,128 |
| interaction | a_support | 14.820 / 18.874 | 94.05 / 103.14 | 87,808 / 85,376 |
| interaction | legacy | 0.649 / 0.627 | 65.07 / 73.12 | 87,808 / 85,376 |
| interaction | root | 0.117 / 0.140 | 64.37 / 67.33 | 87,808 / 85,376 |

Elapsed time sums archived construction, warm and scored issue/release calls, and terminal drain, excluding separately recorded nested first-issue/commission intervals. The script verifies the freeze, manifest, four source-archive hashes and every stored weight-vector digest. For seed 92100 on both laws it independently scores all 1,331 experts from the original available A labels at each release, applies the fixed prior to the last four score vectors, and reproduces every issued bank weight and predicted probability on both clocks. Maximum weight discrepancy was 2.21×10⁻¹⁴ on subgroup and 6.00×10⁻¹⁵ on interaction. [Read-only checker](check_bank_service.py) · [Original array contract](../prototype/STUDY_API.md)
