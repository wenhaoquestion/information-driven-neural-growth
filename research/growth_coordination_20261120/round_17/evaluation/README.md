# Fitted pedestrian demand at the Thomas Street Overpass

This Seattle holdout tests whether estimating the coefficient of a new interaction improves pedestrian forecasts once both searches receive the same opportunity to confirm it. The primary difference is fitted minus coarse cumulative log loss with up to eight fresh releases and two-month reporting delay. Lower favors fitting. The warm pair is held fixed. Each adaptive model can serve one residual term. Six gated paths, a fixed 553-expert probability mixture, immediate and warm-fixed fits, and the calendar controls issued on the same direction-hours. [Registered study](PROTOCOL.md) · [Shared model interface](../prototype/API.md)

## What the holdout showed

**Fitted H=8 reduced log loss against coarse H=8 by 11.706 nats with delayed feedback and 13.940 nats with prompt feedback.** Both clocks started with an empty warm anchor. Coarse H=8 and H=1 kept the seasonal forecast for all 24 months. The fitted H=8 rule installed three small corrections on each clock. Its lower pooled loss came from southbound forecasts. Northbound loss increased under both schedules. [Directional and annual loss](RESULTS.md) · [Every served coefficient](state_runs.csv)

| Fitted H=8 relative to coarse H=8 | Two-month delay | One-month delay |
|---|---:|---:|
| Paired log-loss difference, all direction-hours | −11.706 nats | −13.940 nats |
| Northbound contribution | +42.072 nats | +50.682 nats |
| Southbound contribution | −53.778 nats | −64.622 nats |
| Busy cases covered by fitted / coarse at the fixed 1,746-shift budget | 1,629 / 1,632 | 1,626 / 1,631 |
| Measured issue time, fitted / coarse, including base | 6.832 / 4.715 µs per direction-hour | 6.661 / 4.899 µs per direction-hour |

The eight-release fitted rule reduced loss against the one-release fitted rule by 6.180 nats delayed and 21.165 nats prompt. Against the H=8 fine grid it saved 7.836 and 16.034 nats, respectively. The fixed 553-expert bank lost 22.854 and 0.962 nats more than fitted H=8. **The lowest-loss policy on both clocks was the fixed warm fitted triple.** It retained the hour ≥20 × Saturday × northbound signed product, with coefficient −0.07428 delayed and −0.09258 prompt. It saved a further 8.204 and 6.886 nats relative to adaptive fitted H=8. [Matched horizon comparisons](matched_horizons.csv) · [All registered comparisons](contrasts.csv) · [Frozen warm fit](commission.json)

Fitted H=8 opened nine reviews per clock, crossed the upper boundary three times and the lower boundary five times, and finished with one censored review. Its first delayed correction gained 4.874 nats on its confirmation panel. From March through September 2024 it incurred 7.741 more nats than the incumbent it replaced. The next two installations needed two and four fresh releases under delay, and three and six under prompt feedback. Of 24 originally issued delayed challenger panels, 16 supplied evidence and eight were discarded after their review closed. All 24 prompt panels supplied evidence. At the 0.50 alert threshold, delayed fitted H=8 generated 71 fewer false alarms and missed 103 more high-volume direction-hours than coarse H=8. [Original review stages](stage_service.csv) · [Subsequent service loss](review_service.csv) · [Threshold decisions](decisions.csv)

## City edition and issue chronology

The target is at least 25 measured pedestrian passages in an hour in a specified direction. The northbound and southbound cases share a site and timestamp. The City catalogue identified the direct pedestrian fields, the two bicycle fields and the combined total before any counts were requested. The source and evaluation seals preceded the date-scoped City request. The City uses an infrared pedestrian sensor at the overpass entrance. Each monthly forecast used only time, direction and observations released under its specified clock. Actual issue-date publication vintages and staffing costs are unavailable. [City catalogue](https://data.seattle.gov/d/t8i6-tipf) · [Frozen source protocol](source/source_lock.json) · [Evaluation seal](protocol_lock.json) · [Edition and request](source/source_receipt.json)

The 2022–2023 warm grid contained 35,032 intended direction-hours. Of those, 31,458 had valid labels. January and February 2022 were completely missing and stayed in the chronology. All 35,080 intended direction-hours in 2024–2025 settled. The City measured at least 25 passages in 6,956 northbound and 8,692 southbound hours. All 17,540 scored timestamps passed the five-channel total check. Both the loss and shift-coverage bounds are therefore points on the scored period. The bounds software was also tested on invented partially and wholly missing periods. [Coverage and outages](source/README.md) · [Independent source verification](source/source_verification.json) · [Outcome rules](OUTCOMES_PROTOCOL.md)

## Evaluation records

| Evidence | Contents |
|---|---|
| [Detailed results](RESULTS.md), [losses](scores.csv) and [comparisons](contrasts.csv) | Thirteen operational paths, all 78 pairs, both clocks, month, year and travel direction |
| [Original forecasts and shadows](panels.csv.gz) and [chronology](issues.jsonl.gz) | Every warm and scored forecast, first-release outcome, bank prediction, pending and retired review and actual service |
| [Warm commissioning](commission.json), [dictionary](domain.json), [candidate losses](candidate_losses.csv.gz) and [fitted coefficients](candidate_fits.csv.gz) | Warm A and fixed fitted residual, physical terms, every actual scored ranking, and bounded optima on the original training windows |
| [Fixed warm fit table](warm_fit_losses.csv.gz) and [original bank weights](bank_weights.csv.gz) | All canonical fixed warm fit candidates and the 553 original mixture weights each scored month |
| [Review results](review_service.csv), [shadow stages](stage_service.csv) and [served states](state_runs.csv) | Fresh evidence relative to the frozen incumbent, discarded evidence, termination, effective months, refits, subsequent service and loss |
| [Scheduled shifts](schedule.csv.gz) and [paired coverage](allocation_contrasts.csv) | Each arm's selected direction and hour, original probability, known positives, overlaps and missing-label bounds |
| [Loss bounds](bounds.csv), [attaining labels](bounds_witness.csv.gz) and [target availability](bounds_inputs.csv.gz) | Original issued trajectories held fixed; individual missing outcomes share one value across the compared arms |
| [Costs](costs.csv), [work](work.json), [timing](timing.json), [traced allocations](allocations.json), [calendar timing](base_costs.json) and [schedule timing](schedule_costs.json) | Actual numerical work, warm archive fitting, bank prediction, used and discarded shadows, measured costs per direction-hour and allocator peaks |

Each policy schedules floor(H/10) one-hour shifts in a month of H intended hours, with a maximum of one direction per hour. Shared unknown cases cancel in paired coverage differences. The two-block and one-block schedules simulate release times on one archived site. A true pedestrian interaction coefficient and any effect of staffing on pedestrian traffic are unobserved.

## Reproduction

Run from the repository root using the project environment and a fresh directory. The wrapper checks the frozen inputs, stages a clean import tree, takes the shared training lock and executes three chronological passes. The original source, including its missing warm intervals, stays pinned. Two clean runs, each with three passes, reproduced all 17 deterministic artifacts byte for byte. The separate profile verifies each native arm and measures transient allocations. Wall times depend on the machine. [Numerical seal](implementation_lock.json) · [Execution receipt](execution_receipt.json) · [Independent verification](verification.json) · [Clean replay comparison](reproduction.json)

```sh
d=research/growth_coordination_20261120/round_17/evaluation
repeat_dir=$(mktemp -d)
.venv/bin/python -B "$d/execute.py" --output-dir "$repeat_dir"
.venv/bin/python -B "$d/outcomes.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/mechanism.py" --directory "$repeat_dir"
for f in bank_weights.csv.gz candidate_fits.csv.gz warm_fit_losses.csv.gz panels.csv.gz issues.jsonl.gz candidate_losses.csv.gz bounds_inputs.csv.gz domain.json work.json commission.json results.json bounds_witness.csv.gz schedule.csv.gz review_service.csv stage_service.csv state_runs.csv mechanism.json
do
    cmp "$d/$f" "$repeat_dir/$f"
done
.venv/bin/python -B "$d/profile_native.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/base_costs.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```
