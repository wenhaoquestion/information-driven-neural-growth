# Burke-Gilman Trail directional bicycle forecasts

This study predicts whether at least 25 bicycles will pass the counter north of NE 70th Street in a given hour and direction. At the start of each month, a single learner forecast every northbound and southbound hour. The primary comparison asks whether a replacement improves when the model measures the contribution of its new term separately and can remove the old term alone. A negative loss difference favors that rule. Both policies start with the same warm-selected interaction. [Preregistered analysis](PROTOCOL.md) · [Policy definitions](../prototype/API.md)

## What changed in service

**The separate rule increased loss under the registered two-month delay.** Its disadvantage remained positive for every completion of the missing direction-hour labels. Under prompt release the observed comparison went in the same direction, but missing outcomes could reverse it. Both policies gave identical forecasts throughout 2023. [Detailed results](RESULTS.md) · [Bounds by period and direction](bounds.csv)

| Separate minus standard joint, nats | Observed | Northbound | Southbound | Sharp full-panel interval |
|---|---:|---:|---:|---:|
| Two-month delay, primary | +115.096 | +78.985 | +36.111 | [+62.433, +128.433] |
| One-month delay, prompt | +84.119 | +54.617 | +29.502 | [−244.712, +499.288] |

Raising the joint threshold alone produced identical forecasts to the standard joint gate. Keeping the incremental test and disabling the deletion fallback reduced observed loss by 198.134 nats on the delayed clock and 90.939 on the prompt clock relative to the full separate rule. In April 2024 the delayed rule dropped an existing term after the proposed new term failed its incremental test. That deletion cost 196.189 nats over its next 7,344 settled cases compared with retaining the prior state. The prompt rule served three fallback deletions, the last in wholly missing December 2024. Both warm-fixed controls chose empty states, and the seasonal calendar tied them for the lowest loss on both clocks. [Every review](reviews.csv) · [Later service of each edit](edits.csv) · [Policy scores](scores.csv)

At a 0.50 alert threshold, the delayed separate rule produced 36 fewer false alarms and 57 more missed high-volume direction-hours than the joint rule. With prompt release it produced 33 more false alarms and 70 more misses. The separate rule needed 7,246 extra common-state forecasts for decisions on delayed release and 16,170 on prompt release. Measured issue time for the head plus the seasonal calendar was 4.632 and 9.117 µs per intended direction-hour respectively. The standard joint times were 4.667 and 9.125 µs and include its audit-only common-state calculations. The standalone seasonal calendar took about 0.007 µs per intended direction-hour at issue on each clock. Monetary intervention costs and contemporaneous monthly vintages are unavailable. [Measured costs](costs.csv) · [Decisions at all three thresholds](decisions.csv) · [Paired alert changes](action_switches.csv)

## City edition and missing observations

The source and evaluation rules were sealed on December 1, 2026 at 09:18 and 09:20 UTC. The six City fields were bound to their published meanings at 09:21 UTC before the count request. The archived response contains 61,032 records for 2017–2024, including 720 exact duplicate rows. There were no conflicting or sub-hourly records. The City describes bicycle detection by inductive wires and separate infrared pedestrian detection. Both pedestrian channels were unavailable throughout the holdout, so the all-mode sum could only be cross-checked in the warm years. The edition establishes the counts present at retrieval. The two clocks simulate monthly reporting schedules. [City catalogue](https://data.seattle.gov/d/2z5v-ecg8) · [Source registration](source/source_lock.json) · [Evaluation registration](protocol_lock.json) · [Field binding](source/field_mapping.json) · [City response receipt](source/source_receipt.json)

| Phase and direction | Intended hours | Settled | Missing | At least 25 | Measured zero |
|---|---:|---:|---:|---:|---:|
| 2017–2022 warm, north | 52,572 | 41,138 | 11,434 | 10,523 | 11,238 |
| 2017–2022 warm, south | 52,572 | 41,138 | 11,434 | 11,979 | 9,783 |
| 2023–2024 holdout, north | 17,540 | 16,732 | 808 | 4,537 | 4,528 |
| 2023–2024 holdout, south | 17,540 | 16,732 | 808 | 4,602 | 3,311 |

Both directions settled together in this edition. For each direction, 64 intended November 2024 hours have invalid or missing bicycle counts, and all 744 December 2024 hours have no source record. Every one of these hours retains its original forecast and alert. The published bounds vary each missing direction-hour label over both values while keeping the issued trajectories fixed. Two labels from the same hour are paired observations. A second raw parser and physical-time enumeration verified 140,224 calendar rows and every recorded missing/zero run. [Source history](source/README.md) · [Coverage by month and direction](source/coverage.json) · [Outage and zero runs](source/direction_runs.csv.gz) · [Independent source verification](source/source_verification.json)

## Numerical records

| Evidence | Content |
|---|---|
| [Results](RESULTS.md) and [outcomes](results.json) | Thirteen policies, both clocks, direction, year and month, all paired loss contrasts, false alarms, misses and paired alert changes |
| [Original forecasts](panels.csv.gz) and [chronology](issues.jsonl.gz) | Each warm and scored forecast, directional settlement, prospective shadow forecast, pending review, actual decision and terminal outcome |
| [Warm commissioning](commission.json), [dictionary](domain.json) and [candidate losses](neighbor_losses.csv.gz) | Common warm anchors, fixed terms, all 95 physical pairs, all search candidates and their frozen-history losses |
| [Missing cases and reasons](bounds_inputs.csv.gz) and [attaining witnesses](bounds_witness.csv.gz) | Additive lower and upper loss contributions for each missing direction-hour with a shared label for the two policies |
| [Costs](costs.csv), [work counts](work.json), [timing](timing.json) and [allocation](allocations.json) | Historical reranking and validation work, additional common-state shadow costs, mixture components, measured timing and traced peak memory |
| [Calendar costs](base_costs.json) and [archive sizes](audit_storage.json) | Work and timing for independent calendar baselines, numeric state, and the size of stored ledgers |

## Reproduction

The wrapper stages the sealed programs and pinned City data in a fresh directory and checks every digest. Two clean runs of the 47-input contract, each with three passes, reproduced all nine deterministic artifacts byte for byte. Independent recomputation checked 3,645,824 served probabilities, 275,760 challenger probabilities, 91,760 stored common-state probabilities and all 171,084 candidate losses. Wall times and traced peaks depend on the machine. [Model seal](../prototype/model_lock.json) · [Numerical seal](implementation_lock.json) · [Execution receipt](execution_receipt.json) · [Clean replay comparison](reproduction.json) · [Independent direct verification](verification.json)

```sh
d=research/growth_coordination_20261120/round_15/evaluation
repeat_dir=$(mktemp -d)
.venv/bin/python -B "$d/execute.py" --output-dir "$repeat_dir"
.venv/bin/python -B "$d/outcomes.py" --directory "$repeat_dir"
for artifact in panels.csv.gz issues.jsonl.gz neighbor_losses.csv.gz bounds_inputs.csv.gz domain.json work.json commission.json results.json bounds_witness.csv.gz
do
    cmp "$d/$artifact" "$repeat_dir/$artifact"
done
.venv/bin/python -B "$d/profile_native.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/base_costs.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```
