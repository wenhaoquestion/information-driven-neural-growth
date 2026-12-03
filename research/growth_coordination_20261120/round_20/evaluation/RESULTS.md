# Elliott Bay, January–August 2026

**Primary result.** The observed-reading growing tree minus the complete-only growing tree had a sharp range of **[0, 129] exclusive hits** on their original schedules under the artificial outage and two-month feedback. The bounds permit equal coverage as well as a difference in one direction. Both issued 581 one-direction shifts. Of 5,831 intended hours, 0 had both assessment readings available.

The complete-pair hit subtotal for each plan is additive zero when there are no complete observations. Its hit rate and observed paired difference are then unavailable. The reported range uses both archived directions when available, including readings hidden from the learner. Each missing side retains its two possible outcomes. An observed quiet north rules out a north-only event; it leaves a south-only event possible. [Registered outcome definitions](OUTCOMES_PROTOCOL.md) · [Source validity and outages](source/README.md)

## Sensor coverage and public decisions

| Telemetry | Direction | Archived readings | Naturally unknown | Recorded zeros | Archived busy | Supplied readings | Known withheld | Already unknown on suppressed slots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| masked | northbound | 5,590 | 241 | 5,566 | 0 | 3,239 | 2,351 | 72 |
| masked | southbound | 0 | 5,831 | 0 | 0 | 0 | 0 | 2,232 |
| natural | northbound | 5,590 | 241 | 5,566 | 0 | 5,590 | 0 | 0 |
| natural | southbound | 0 | 5,831 | 0 | 0 | 0 | 0 | 0 |

The same source edition evaluates both feedback paths. A date-level hash suppresses a named sensor before the masked learner receives a release. Natural feedback retains every usable direct reading. Calendar counts update from supplied complete pairs only. The public experiment changes the inputs a model receives; it does not identify how many pedestrians actually used a naturally missing direction. [Month-by-month source and administrative availability](availability_directions.csv) · [Assessment by supplied pattern](availability_patterns.csv)

| Telemetry | Feedback | Shifts | Observed complete Δ hits | Full Δ hits | Same slot | Opposite on shared hour | Hours only obs chose | Supplied-feedback Δ nats | Full joint Δ nats |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| masked | delayed | 581 | — | [0, 129] | 443 | 44 | 94 | -274.203 | [-3,659.13, 0.00] |
| masked | prompt | 581 | — | [0, 178] | 380 | 44 | 157 | -378.572 | [-5,234.13, 12.68] |
| natural | delayed | 581 | — | [0, 138] | 443 | 44 | 94 | -525.232 | [-3,721.89, 0.00] |
| natural | prompt | 581 | — | [0, 171] | 391 | 44 | 146 | -688.103 | [-5,150.88, 0.00] |

Positive shifts favor the observed-reading tree; negative loss differences favor its forecasts. Coarsened loss is the negative log of the probability of the supplied bits: a one-meter reading uses its binary marginal and an entirely absent pair contributes zero. It directly measures forecasts of available telemetry. Exclusive utility needs both directions. [All forecast scores](scores.csv) · [Every paired latent loss and bound](score_contrasts.csv) · [Supplied-reading scores](coarsened_scores.csv) · [Scores stratified by both masks](coarsened_strata.csv)

| Telemetry | Feedback | Schedule | Full Δ hits | Shared-hour reversal Δ | Changed-hour Δ | North Δ | South Δ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| masked | delayed | exclusive | [0, 129] | [0, 44] | [0, 85] | [0, 0] | [0, 129] |
| masked | delayed | fixed_base_hours | [0, 96] | [0, 96] | [0, 0] | [0, 0] | [0, 96] |
| masked | delayed | marginal | [0, 0] | [0, 0] | [0, 0] | [0, 0] | [0, 0] |
| masked | prompt | exclusive | [0, 178] | [0, 44] | [0, 134] | [0, 0] | [0, 178] |
| masked | prompt | fixed_base_hours | [0, 118] | [0, 118] | [0, 0] | [0, 0] | [0, 118] |
| masked | prompt | marginal | [0, 0] | [0, 0] | [0, 0] | [0, 0] | [0, 0] |
| natural | delayed | exclusive | [0, 138] | [0, 44] | [0, 94] | [0, 0] | [0, 138] |
| natural | delayed | fixed_base_hours | [0, 96] | [0, 96] | [0, 0] | [0, 0] | [0, 96] |
| natural | delayed | marginal | [0, 0] | [0, 0] | [0, 0] | [0, 0] | [0, 0] |
| natural | prompt | exclusive | [0, 171] | [0, 44] | [0, 127] | [0, 0] | [0, 171] |
| natural | prompt | fixed_base_hours | [0, 118] | [0, 118] | [0, 0] | [0, 0] | [0, 118] |
| natural | prompt | marginal | [0, 9] | [0, 9] | [0, 0] | [0, 0] | [0, 9] |

Fixed-base-hour schedules give both policies the calendar base’s exclusive hours within each telemetry path. Ordinary-busy schedules select by the marginal probability that a single direction is busy. North and south extrema can use different completions of a shared physical hour; the full bounds optimize their paired sum directly. [All schedule comparisons](shift_contrasts.csv) · [Per-slot attribution](shift_attribution.csv) · [Directional contrasts](directional_shift_contrasts.csv) · [Every original selection](schedule.csv.gz) · [All hourly choices](shift_choices.csv.gz)

### Monthly limits on the primary contrast

| Month | Issued hours | Shifts | Complete assessment | North supplied | Full exclusive Δ hits | Supplied Δ nats | Full averaged marginal Δ nats |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-01 | 744 | 74 | 0 | 359 | [0, 0] | +0.000 | [0.00, 0.00] |
| 2026-02 | 672 | 67 | 0 | 432 | [0, 0] | +0.000 | [0.00, 0.00] |
| 2026-03 | 743 | 74 | 0 | 360 | [0, 0] | +0.000 | [0.00, 0.00] |
| 2026-04 | 720 | 72 | 0 | 408 | [0, 0] | +0.000 | [0.00, 0.00] |
| 2026-05 | 744 | 74 | 0 | 480 | [0, 26] | -66.103 | [-69.42, -25.20] |
| 2026-06 | 720 | 72 | 0 | 288 | [0, 26] | -37.635 | [-69.70, -25.64] |
| 2026-07 | 744 | 74 | 0 | 432 | [0, 39] | -81.025 | [-86.05, -24.66] |
| 2026-08 | 744 | 74 | 0 | 480 | [0, 38] | -89.439 | [-84.71, -23.62] |

The bounds combine month by month because scheduling was fixed before release and each month had its own budget. [Monthly denominators and retrospective ceilings](coverage.csv) · [Primary attaining witnesses](bounds_witness.csv.gz)

## Fifteen original probability paths

Each entry in the shift columns is the absolute full-assessment range of exclusive hits. The four loss columns give observed coarsened nats under the corresponding actual supplied feedback. Two paths can evaluate differently on one sensor while their exclusive schedules coincide. Comparisons across telemetry scenarios use a common scoring mask in the next table.

| Path | Masked D shifts | Masked P shifts | Natural D shifts | Natural P shifts | Masked D nats | Masked P nats | Natural D nats | Natural P nats |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| obs | [0, 165] | [0, 237] | [0, 174] | [0, 230] | 5,409.67 | 5,275.35 | 9,350.48 | 9,136.15 |
| complete | [0, 36] | [0, 59] | [0, 36] | [0, 59] | 5,683.88 | 5,653.92 | 9,875.71 | 9,824.26 |
| fit_obs | [0, 36] | [0, 59] | [0, 36] | [0, 59] | 5,683.88 | 5,653.92 | 9,875.71 | 9,824.26 |
| gate_obs | [0, 165] | [0, 195] | [0, 165] | [0, 195] | 5,621.83 | 5,594.79 | 9,765.53 | 9,717.18 |
| root_obs | [0, 143] | [0, 237] | [0, 143] | [0, 237] | 5,464.52 | 5,265.30 | 9,472.25 | 9,131.29 |
| root_complete | [0, 36] | [0, 59] | [0, 36] | [0, 59] | 5,683.88 | 5,653.92 | 9,875.71 | 9,824.26 |
| base | [0, 59] | [0, 59] | [0, 59] | [0, 59] | 5,654.32 | 5,653.92 | 9,824.81 | 9,824.26 |
| warm_root | [0, 36] | [0, 59] | [0, 36] | [0, 59] | 5,683.88 | 5,653.92 | 9,875.71 | 9,824.26 |
| warm_tree | [0, 192] | [0, 204] | [0, 192] | [0, 204] | 5,761.24 | 5,688.29 | 10,007.43 | 9,882.28 |
| bank_obs | [0, 230] | [0, 261] | [0, 237] | [0, 268] | 5,278.61 | 5,232.32 | 9,142.58 | 9,070.20 |
| bank_complete | [0, 59] | [0, 59] | [0, 59] | [0, 59] | 5,649.21 | 5,639.67 | 9,812.94 | 9,798.95 |
| immediate | [0, 236] | [0, 268] | [0, 236] | [0, 268] | 5,277.02 | 5,227.32 | 9,148.46 | 9,070.94 |
| month | [0, 173] | [0, 173] | [0, 173] | [0, 173] | 5,588.72 | 5,587.58 | 9,751.84 | 9,750.25 |
| pooled | [0, 24] | [0, 24] | [0, 24] | [0, 24] | 4,569.19 | 4,562.38 | 7,883.31 | 7,874.06 |
| product | [0, 236] | [0, 236] | [0, 236] | [0, 236] | 5,654.32 | 5,653.92 | 9,824.81 | 9,824.26 |

D is the two-block feedback delay and P the one-block delay. The four growing arms vary whether ranking, confirmation, both or neither use the observed-reading likelihood. The root arms use one leaf. Fixed warm alternatives, both likelihood-weighted stump banks, immediate growth and the quarter, month, pooled and independent-product calendar controls use the same issue times. [Path scores and full latent ranges](scores.csv) · [Confirmed and possible coverage for all paths, months, directions and schedules](shift_coverage.csv) · [Direct marginal descriptive scores](directional_marginals.csv)

## What losing a sensor changed

Each row compares the same policy under masked versus natural telemetry. The two forecasts in a pair are scored against the same naturally available readings, so a signed loss change reflects a change in forecasts. Negative favors the path trained with the administrative mask. The reported coverage range likewise fixes the same assessment state for both paths on a physical hour.

| Path | D Δ exclusive hits | P Δ exclusive hits | D common natural Δ nats | P common natural Δ nats | D common masked Δ nats | P common masked Δ nats | D changed hours | P changed hours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| obs | [-9, 0] | [0, 7] | +26.932 | +10.748 | +26.510 | +7.304 | 632 | 630 |
| complete | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| fit_obs | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| gate_obs | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| root_obs | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| root_complete | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| base | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| warm_root | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| warm_tree | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| bank_obs | [-7, 0] | [-7, 0] | +11.212 | +8.687 | +5.926 | +5.709 | 3865 | 4337 |
| bank_complete | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| immediate | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| month | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| pooled | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |
| product | [0, 0] | [0, 0] | +0.000 | +0.000 | +0.000 | +0.000 | 0 | 0 |

Changed hours use a joint-probability tolerance of 10⁻¹². The export also gives the difference between each path’s *own* supplied loss. That descriptive number depends on how many readings are supplied as well as on the forecasts. [All within-policy telemetry contrasts](telemetry.csv) · [Timing and direction changes by month](shift_contrasts.csv)

## Structure, resources and reproducibility

[Structural review and split-service audit](MECHANISM.md) · [Prospective stages](stage_service.csv) · [Review outcomes](review_service.csv) · [Served states](state_runs.csv) · [Split versus unsplit parent](split_parent.csv)

| Scenario | Feedback | Model | First scored issue ms | Issue µs/hour | Release µs/hour | Numeric peak upper MiB | Python-visible peak MiB | Ranked candidates | Unsupported splits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| masked | delayed | obs | 8.19 | 2.079 | 0.210 | 4.066 | 6.903 | 7457 | 93 |
| masked | delayed | complete | 7.89 | 1.716 | 0.226 | 4.066 | 6.903 | 2343 | 85 |
| masked | delayed | fit_obs | 7.91 | 1.661 | 0.243 | 4.066 | 6.903 | 2321 | 33 |
| masked | delayed | gate_obs | 7.90 | 1.773 | 0.217 | 4.066 | 6.903 | 6410 | 150 |
| masked | delayed | root_obs | 7.62 | 1.966 | 0.203 | 4.066 | 6.903 | 66 | 0 |
| masked | delayed | root_complete | 7.72 | 1.626 | 0.207 | 4.066 | 6.903 | 44 | 0 |
| masked | delayed | bank_obs | 0.22 | 0.280 | 0.397 | 0.250 | 2.171 | 0 | 0 |
| masked | delayed | bank_complete | 0.22 | 0.290 | 0.279 | 0.250 | 2.160 | 0 | 0 |
| masked | delayed | base | 0.02 | 0.029 | 0.042 | 0.012 | 0.088 | 0 | 0 |
| masked | prompt | obs | 8.19 | 10.475 | 0.453 | 4.045 | 6.935 | 9388 | 201 |
| masked | prompt | complete | 8.17 | 1.705 | 0.224 | 4.045 | 6.935 | 2233 | 112 |
| masked | prompt | fit_obs | 8.14 | 8.616 | 1.423 | 4.045 | 6.935 | 2200 | 34 |
| masked | prompt | gate_obs | 12.19 | 2.802 | 0.416 | 4.045 | 6.935 | 6353 | 251 |
| masked | prompt | root_obs | 28.04 | 6.255 | 0.231 | 4.045 | 6.935 | 88 | 0 |
| masked | prompt | root_complete | 7.98 | 1.662 | 0.221 | 4.045 | 6.935 | 55 | 0 |
| masked | prompt | bank_obs | 0.24 | 0.286 | 0.391 | 0.185 | 2.117 | 0 | 0 |
| masked | prompt | bank_complete | 0.25 | 0.307 | 0.261 | 0.185 | 2.117 | 0 | 0 |
| masked | prompt | base | 0.02 | 0.040 | 0.067 | 0.012 | 0.087 | 0 | 0 |
| natural | delayed | obs | 8.08 | 3.315 | 0.363 | 4.066 | 6.903 | 6610 | 100 |
| natural | delayed | complete | 7.86 | 1.612 | 0.198 | 4.066 | 6.903 | 2343 | 85 |
| natural | delayed | fit_obs | 7.82 | 2.685 | 0.356 | 4.066 | 6.903 | 2321 | 33 |
| natural | delayed | gate_obs | 27.89 | 5.217 | 0.244 | 4.066 | 6.903 | 6410 | 150 |
| natural | delayed | root_obs | 7.64 | 4.690 | 0.210 | 4.066 | 6.903 | 66 | 0 |
| natural | delayed | root_complete | 7.76 | 1.636 | 0.206 | 4.066 | 6.903 | 44 | 0 |
| natural | delayed | bank_obs | 0.24 | 0.297 | 0.651 | 0.250 | 2.176 | 0 | 0 |
| natural | delayed | bank_complete | 0.24 | 0.284 | 0.229 | 0.250 | 2.160 | 0 | 0 |
| natural | delayed | base | 0.03 | 0.038 | 0.216 | 0.012 | 0.088 | 0 | 0 |
| natural | prompt | obs | 8.08 | 2.453 | 0.267 | 4.045 | 6.935 | 6632 | 152 |
| natural | prompt | complete | 8.15 | 1.702 | 0.323 | 4.045 | 6.935 | 2233 | 112 |
| natural | prompt | fit_obs | 7.95 | 1.677 | 0.284 | 4.045 | 6.935 | 2200 | 34 |
| natural | prompt | gate_obs | 7.84 | 1.906 | 0.239 | 4.045 | 6.935 | 8200 | 286 |
| natural | prompt | root_obs | 7.79 | 2.362 | 0.182 | 4.045 | 6.935 | 88 | 0 |
| natural | prompt | root_complete | 7.84 | 1.683 | 0.295 | 4.045 | 6.935 | 55 | 0 |
| natural | prompt | bank_obs | 0.25 | 0.396 | 0.512 | 0.185 | 2.117 | 0 | 0 |
| natural | prompt | bank_complete | 0.23 | 0.294 | 0.255 | 0.185 | 2.117 | 0 | 0 |
| natural | prompt | base | 0.02 | 0.027 | 0.031 | 0.012 | 0.087 | 0 | 0 |

Three reordered standalone replays checked each original issue digest and the final model work. Issue timing includes first-issue commissioning; release timing includes terminal releases. A separate traced pass measures Python-visible allocation. Summing each head and calendar numeric peak gives an upper bound because they may occur at different times. The stump banks have their own expert-row, marginalization and contraction counts. Sorting and tie-key generation for observation shifts have separate three-pass timings. [All 60 native deployments and commissioning, work and memory](costs.csv) · [All 180 schedule pricing rows](schedule_costs.csv) · [Original costs](standalone_costs.json) · [Tie counts](schedule_ties.csv.gz)

Rebuild the tables from the immutable original outputs with the following command at the project root.

```sh
python3 -B research/growth_coordination_20261120/round_20/evaluation/make_report.py
```

[Original label-free forecast panels](panels.csv.gz) · [First execution receipt](execution_receipt.json) · [Machine-readable results](results.json) · [Report generator](make_report.py)
