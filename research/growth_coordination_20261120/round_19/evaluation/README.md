# Finding one-direction-only pedestrian traffic at Elliott Bay Trail

Each monthly issue forecasts four outcomes for every physical hour at Seattle's Elliott Bay Trail counter in Myrtle Edwards Park. A northbound observation shift succeeds when at least 25 pedestrians travel north and fewer than 25 travel south. Southbound success reverses these conditions. The primary comparison gives two policies the same calendar, warm-fitted root, feedback timing and number of shifts. One can split and merge the tree. The other can refit only its root. [Pre-outcome registration](PROTOCOL.md) · [Decision protocol](OUTCOMES_PROTOCOL.md) · [Numerical handoff](CONTRACT.md)

## What growth changed

**Under the registered two-month feedback schedule, growth gained four exclusive hits over root-only refitting.** There were 383 versus 379 observed hits and 2,618 shifts per policy. The original schedules differed only on fully observed hours under this clock. All 826 incompletely observed assignments per policy were shared, so the full-window paired difference is exactly +4 for every feasible completion. Under one-month feedback growth gained 27 observed hits, with sharp bounds of +26 to +28. [All controls and outcomes](RESULTS.md) · [Issued schedules](schedule.csv.gz)

| Growing conditional tree minus root-only conditional refitting | Two-month feedback | One-month feedback |
|---|---:|---:|
| Exclusive hits on complete pairs (grow / root) | 383 / 379 | 387 / 360 |
| Exclusive-hit gain over every feasible completion | +4 to +4 | +26 to +28 |
| Gain on the base's fixed exclusive hours, complete pairs (bounds) | +5 (+4 to +6) | +2 (+1 to +3) |
| Busy-direction hits on original marginal schedules, complete pairs (bounds) | +3 (+1 to +5) | +5 (+5 to +6) |
| Joint log-loss difference on complete pairs | −39.858 nats | −43.710 nats |
| Mean-of-two-marginals log-loss difference, summed over complete pairs | +36.071 nats | +16.588 nats |

The delayed gain occurred entirely in 2025. The trees chose different directions on 32 shared hours, gaining one hit. Replacing 215 other hours gained a net three. The prompt difference was zero in 2023, −3 in 2024 and +30 on complete pairs in 2025. The delayed southbound contribution was +7 hits and the northbound contribution was −3. Under prompt feedback these contributions were +35 and −8. The site and the two assumed feedback clocks supply one observational history. [Annual, monthly and directional comparisons](RESULTS.md)

Growth installed two splits on each clock. On their first later service panels, the delayed splits gained 5.049 and 6.081 conditional nats over the best historical refit of the unsplit parent. The prompt splits gained 0.372 and lost 0.174 nats, respectively. The first delayed split gained only 0.444 nats over that stronger parent during confirmation, below the ln(10) gate applied to the original incumbent. The fixed bank of 2,871 stump functions had lower complete-pair joint loss than growth by 28.793 nats delayed and 31.497 nats prompt. The paired exclusive-hit bounds for growth minus bank were −57 to +91 and −101 to +123, respectively. [Tree service and unsplit-parent comparisons](MECHANISM.md) · [Every split](split_parent.csv)

Issuing the growing tree and its calendar took 0.617 µs per intended physical hour on the delayed clock and 0.587 µs on the prompt clock. Root-only refitting took 0.589 and 0.601 µs, respectively. Under delay the growing policy scored 26,272 historical candidate trees, including 215 eligible split locations and 144 rejected locations with insufficient discordant support. The root compared 308 candidates. Timing includes the first scored issue's warm fitting amortized over the holdout. [Measured standalone costs](standalone_costs.json) · [Original work counters](work.json)

## What the City measured

The issue grid contains 26,298 hours from January 2023 through December 2025. Both directions were available at 17,882 hours. The complete pairs include 2,494 north-only, 169 south-only, 8,507 both-busy and 6,712 both-quiet hours. Of the remaining hours, 5,638 had only northbound observations, four had only southbound observations, and 2,774 had neither. All nominal source timestamps were present. The source contains a 476-hour uninterrupted run of recorded zeros in both directions in spring 2025; those readings are retained under the registered rules. A recorded zero is an observed quiet direction under the registration. The equipment changed in summer 2024, and the City documentation gives no exact cutover. Complete-pair counts rose from 3,203 in 2023 to 5,942 in 2024 and 8,737 in 2025. [Source edition and exclusions](source/README.md) · [Independent source receipt](source/source_verification.json)

All 13 policies issued for each hour. Partly observed hours retained every joint completion consistent with their direct readings. For example, if north is observed busy and south is missing, north can be the only busy direction or both can be busy. A south-only hit is impossible. Each paired comparison uses one shared outcome per hour, including when the policies select opposite directions. Neither acquisition nor model selection used the target years before registration. The feedback schedules simulate release times on the captured archive. [First City request](source/source_receipt.json) · [Registration seal](protocol_lock.json)

## Public records

| Record | Contents |
|---|---|
| [Issued four-state forecasts](panels.csv.gz) and [calendar tables](calendar_counts.jsonl.gz) | Original warm and scored physical hours, both nullable direct outcomes, all 13 joint probability vectors, and the exact prior pooled, quarterly and monthly counts |
| [Native issues and releases](issues.jsonl.gz), [original shadow panels](shadows.csv.gz), [split service](split_service.csv.gz) | Served and proposed trees, support tests, ranks, frozen unsplit alternatives, retired evidence and first subsequent service |
| [Bank weights](bank_weights.csv.gz), [bank and predicate catalog](domain.json), [warm selections](commission.json) | Every scored weight, all 2,871 distinct stump functions, and each policy's commissioning history |
| [Outcomes and controls](RESULTS.md), [all original assignments](schedule.csv.gz), [cutoff and direction ties](schedule_ties.csv.gz) | Each policy's exclusive, fixed-base-hour and original busy-direction schedules, realized coverage, sharp paired bounds and dependence by direction, year and month |
| [Missing-input ledger](bounds_inputs.csv.gz), [extremizing joint states](bounds_witness.csv.gz) | Native pair eligibility reasons and simultaneous feasible binary outcomes attaining the primary bounds |
| [Search work](work.json), [component timings](timing.json), [complete policy costs](standalone_costs.json) | Candidate, partition, history and evidence work, capped state, numeric workspace, issue/release timings, retained data, and Python allocation traces |

## Reproduction

Run from the repository root with the project environment. The launcher stages the frozen numerical package in an isolated directory, verifies the source archive and imports, and runs three ordered passes under the shared numerical lock. Each policy's cost benchmark uses its own calendar and head, including warm training and the delayed terminal releases. The separate service-analysis program was sealed after its synthetic checks and before its author opened the original model ledgers. The operational freeze had already fixed all original parent and candidate probabilities and deployment dates. A second isolated execution reproduced all 19 deterministic artifacts byte for byte, including every issued forecast, bank weight, schedule, attaining missing-outcome assignment and first-service comparison. Time and Python allocation measurements depend on the machine and current load. [Service-analysis seal](service_analysis_lock.json) [Numerical seal](implementation_lock.json) · [Original execution](execution_receipt.json) · [Fresh reproduction](reproduction.json) · [Independent verifier receipt](verification.json)

```sh
d=research/growth_coordination_20261120/round_19/evaluation
out=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python -B "$d/execute.py" --output-dir "$out"
.venv/bin/python -B "$d/outcomes.py" --directory "$out"
.venv/bin/python -B "$d/mechanism.py" --directory "$out"
.venv/bin/python -B "$d/price.py" --directory "$out"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```
