# What the fitted gate did at the Thomas Street Overpass

On all **35,080 settled direction-hours** from January 2024 through December 2025, fitting the triple coefficient with an eight-month confirmation limit saved **11.706 nats** against the coarse eight-month gate under the registered two-month release delay, or 0.334 nats per 1,000 cases. Southbound gains outweighed northbound losses on both clocks. [Issued forecasts](../evaluation/panels.csv.gz) · [Review chronology](../evaluation/issues.jsonl.gz) · [Read-only checker](check_public.py)

| Release delay | Fitted H=8 loss | Coarse H=8 loss | Fitted minus coarse | Northbound contribution | Southbound contribution | Fixed warm fitted loss |
|---:|---:|---:|---:|---:|---:|---:|
| 2 months | 10,589.179 | 10,600.885 | −11.706 | +42.072 | −53.778 | 10,580.975 |
| 1 month | 10,523.412 | 10,537.353 | −13.940 | +50.682 | −64.622 | 10,516.526 |

Both clocks commissioned an empty warm pair. Coarse H=8 ranked its full grid in each of 24 months, never nominated a residual, and issued the seasonal base throughout. Fitted H=8 nominated nine times per clock. All 18 fitted nominee magnitudes fell between 0.083836 and 0.238467, below the coarse grid's minimum of 0.5. Per clock, three reviews crossed the upper boundary and installed, five crossed the lower boundary, and one ended at terminal settlement before reaching a boundary or the eight-panel cap. Fitted H=8 served a residual on 22 months (32,200 cases) with delayed release and 23 months (33,592 cases) with prompt release. The fixed warm fitted residual achieved the lowest loss among the three predictors in the table.

| Installed signed triple of predicates | Delayed first service | Coefficient | Confirmation months used | Prompt first service | Coefficient | Confirmation months used |
|---|---|---:|---:|---|---:|---:|
| Hour ≥20 × Saturday × northbound | Mar 2024 | −0.127967 | 1 | Feb 2024 | −0.143026 | 1 |
| Hour ≥22 × Sunday × northbound | Oct 2024 | −0.125233 | 2 | Sep 2024 | −0.122703 | 3 |
| Hour ≥22 × Saturday × northbound | Dec 2025 | −0.116948 | 4 | Dec 2025 | −0.115880 | 6 |

Each predictor multiplies three ±1 signs, so a triple can change forecasts in either direction of travel. The second and third installations took multiple releases. A crossing records accumulated log loss saved against the incumbent on those original shadows. A per-review likelihood guarantee additionally needs correctly specified sequential null probabilities. The paired directions can share hourly shocks. If only each direction's conditional marginal is correct given past hours, Cauchy–Schwarz controls the exponential of **half** the combined log gain. The observed gate crossings and the realized holdout loss do not establish that calibration premise. [Registered review and validation conditions](../BRIEF.md) · [Paired-direction argument](../../round_15/theory/DIRECTIONS.md)

**Work paid.** Coarse H=8 ranked 277 states per search (empty plus four coefficients on 69 tuples) and accumulated 38,868,640 historical candidate-rows per clock. Fitted H=8 optimized 621 tuple coefficients across its nine searches, using 25,461 bisections and 26,703 derivative evaluations per clock. On the delayed clock, it issued 35,080 shadow-row forecasts, consumed 23,658 in evidence and discarded 11,422 from eight overlapping months. On the prompt clock it consumed all 35,080. Scored pending payload writes totaled 1,789,080 bytes for fitted H=8 and 1,227,800 for coarse H=8 per clock. The byte totals accumulate writes over all 24 scored issues. [Native work record](../evaluation/work.json)

The checker pins the execution receipt and verifies its hashes for the input ledgers. It reconstructs the primary loss directly from the original issued probabilities and labels, independently rebuilds each served and shadow probability from its signed tuple and coefficient, and checks every included gain, stopped review, discarded shadow and effective state. It reads the published files without executing either deployment. [Execution receipt](../evaluation/execution_receipt.json) · [Scored results](../evaluation/results.json)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_17/theory/check_public.py
~~~
