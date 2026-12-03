# Pair rankings on the compressed learner's observed history

This audit compares two rankings at the same nomination decision. It uses the compressed policy's issued probabilities, observed signs, labels, occupied slots and last-tested-pair exclusion. A comparison with the separately trained exact arm would include the effects of that arm's earlier decisions on its forecasts and future residuals. [Frozen model interface](../prototype/API.md)

## Registered study

The full-matrix ranking selected a different eligible pair at **18,386 of 22,304 nominations (82.43%)** on the compressed paths. The reconstructed decoder matched the logged ID and rounded score at every nomination across all five ledgers and 24 seeds per law. The percentage includes nominations at the last visit. The subsequent pass counts exclude them.

| Law | Nominations | Disagreements | Disagreement % | Pending disagreements | Pending agreements | Passes / completed agreements |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| parity18 | 4,547 | 3,816 | 83.92 | 21 | 2 | 29 / 729 |
| parity075 | 4,547 | 3,707 | 81.53 | 14 | 8 | 29 / 832 |
| two_edges | 4,020 | 3,315 | 82.46 | 15 | 2 | 48 / 703 |
| linear18 | 4,608 | 3,768 | 81.77 | 20 | 4 | 4 / 836 |
| stationary | 4,582 | 3,780 | 82.50 | 19 | 4 | 4 / 798 |
| **All** | **22,304** | **18,386** | **82.43** | **89** | **20** | **114 / 3,898** |

Each of the 18,297 completed disagreements contributes one observed review of the compressed nominee and one same-block replay for the full-matrix nominee. The four joint outcome columns partition those blocks.

| Law | Completed disagreements | Compressed only | Full matrix only | Both pass | Neither passes | Compressed passes | Full-matrix passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parity18 | 3,795 | 20 | 30 | 0 | 3,745 | 20 | 30 |
| parity075 | 3,693 | 18 | 31 | 0 | 3,644 | 18 | 31 |
| two_edges | 3,300 | 19 | 46 | 3 | 3,232 | 22 | 49 |
| linear18 | 3,748 | 22 | 20 | 0 | 3,706 | 22 | 20 |
| stationary | 3,761 | 25 | 17 | 0 | 3,719 | 25 | 17 |
| **All** | **18,297** | **104** | **144** | **3** | **18,046** | **107** | **147** |

Including agreed choices, the compressed nominee passed 221 of the 22,195 completed blocks and the full-matrix nominee passed 261 on those same blocks. The largest difference arose under `two_edges`, where 46 disagreements passed only for the full-matrix nominee and 19 passed only for the compressed nominee. Each fraction weights nominations on the observed compressed paths. Runs that filled all four slots stopped nominating, and the five laws share random draws and pre-onset histories. The one-block replay measures the difference at these decision points. A separately deployed full-matrix scheduler can reach different decision points and losses. [Registered ledgers and metadata](../prototype/results/controlled.json)

## A deterministic check at the production interface

The fixture calls `commission`, `forecast` and `update` on a single compressed route with six features, an empty warm history and baseline probability 0.5. Each of its ten 64-visit blocks shuffles one copy of the six-bit cube with Python's random generator seeded at 650143. A label equals one when its sign product is positive. Blocks 1–4 use coordinates (2,4), blocks 5–8 use (1,5), and blocks 9–10 use (0,3,5). These inputs form a technical test outside the registered study.

The reconstructed decoded choice matched all ten logged nominations, with zero discrepancy in their rounded scores. Switching to the full-matrix ranking on those same histories changed seven choices (70%). Nine nominations had a complete subsequent confirmation block.

| Same-history ranking | Nominations | Subsequent blocks completed | Compressed nominee admitted | Full-matrix nominee passed the same block |
| --- | ---: | ---: | ---: | ---: |
| Agree | 3 | 3 | 2 | 2 |
| Differ | 7 | 6 | 0 | 0 |

The table gives both terminal log evidence values at each disagreement. Each row uses the 64 visits immediately following the nomination. The admission threshold is 2.302585.

| Nomination after visit | Compressed pair | Actual probe log evidence | Full-matrix pair | Replayed log evidence |
| ---: | --- | ---: | --- | ---: |
| 128 | (0,2) | −1.607603 | (4,5) | −1.607896 |
| 192 | (0,4) | −1.605034 | (1,3) | −1.604983 |
| 384 | (0,2) | −1.607540 | (0,4) | −1.607731 |
| 448 | (0,1) | −1.606750 | (0,4) | −1.606606 |
| 512 | (3,5) | −1.606255 | (0,4) | −1.606246 |
| 576 | (0,1) | −1.607453 | (0,4) | −1.607449 |
| 640 | (3,5) | No further visits | (2,3) | No further visits |

After visit 320 both rankings chose (1,5), whose next block ended at 38.074652 and admitted it. These counts describe only this fixture.

## Reconstruction from issued forecasts

For each seed and law, begin with a zero square matrix of the feature width at the deployment cut. On every active label, accumulate the off-diagonal entries of

\[
 M_t=(1-\rho)M_{t-1}+\rho(y_t-p_t)(z_t z_t^\top-I),\qquad
 \rho=1-2^{-1/256}.
\]

The checker groups this sum into completed blocks using the geometric powers of \(1-\rho\). Recreate the route-zero sketch signs \(S\) from the fixed sketch seed 910271 and let \(G=SS^\top\). The two matrices ranked by absolute magnitude are \(M_t\) and \((M_tG+GM_t)/8\). Each decision includes its preceding closing label. Remove all admitted pairs and, if another option exists, the recently tested pair. Sort scores rounded to 12 decimal places, breaking ties by lexicographic pair ID.

The opening probe is prescribed before residuals accumulate and is excluded. A ranking made on the last label counts as a decision with no subsequent confirmation. For every completed next block, hold its labels, feature signs and raw parent logits \(\eta_t\) fixed. For pair \((i,j)\) and each offset \(d\in\{-2,-1,0,1,2\}\), sum the Bernoulli log likelihood ratios for \(\eta_t+d z_{ti}z_{tj}\) against \(\eta_t\) across the 64 visits. The terminal log evidence is the log mean exponential of these five sums. The checker verifies the deployed pair against its recorded terminal evidence, scores the full-matrix nominee on the same rows, and counts each value at or above \(\log 10\) as a pass.

The identification is exact for a single switch at this nomination. All probe candidates start cold and stay outside the served coefficients until the 64th incumbent update, so switching the candidate leaves the history of issued parent logits inside the block intact. The deployed learner only acts on its own review. A different admission can change subsequent slot occupancy, training, forecasts and nominations, which would require a new policy trajectory.

The command below reproduces the registered tables from the five 12-feature study ledgers. It verifies ledger and forecast SHA-256 digests before reconstructing the rankings and reviews. Pass `--results DIR` to locate the ledgers elsewhere. Omitting `--registered` runs the ten-decision fixture. Use `--algebra-only` to compare block reconstruction with direct per-row sketch updates. [Audit code](check_realized_ranking.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_realized_ranking.py --registered
~~~
