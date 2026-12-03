# Can a served pair guide triple search at the Burke-Gilman counter?

The primary comparison is cumulative log loss for the served-parent generator minus flat triple search on the 2025 public holdout. A negative difference favors parent-generated triples. Both models start from the same seasonal base and warm-selected pair. The parent model can add a triple only when it contains that pair. Flat search can add any of 69 hour × day type × direction triples. Both fit one residual term and require the same fresh evidence before adopting it. [Registered design](PROTOCOL.md) · [Shared model interface](../prototype/API.md)

## Result on the 2025 holdout

**The parent and flat models issued identical probabilities on all 17,516 direction-hours under each clock.** Warm commissioning selected an empty anchor on both clocks, leaving the parent model with zero eligible triples. Flat search evaluated all 69 physical triples at four signed coefficients and selected the empty residual in every monthly search. Even the immediate and fixed warm triple controls stayed empty. The best nonempty warm pair was hour ≥1 × Sunday with coefficient +0.5. Generating from that pair without first requiring it to enter service made four signed children available, and all remained unused. This site therefore measures the cost of the search restriction when a parent is unavailable. [Policy results](RESULTS.md) · [Commissioned libraries](commission.json) · [All rankings](neighbor_losses.csv.gz)

| Registered outcome | Two-month delay | One-month delay |
|---|---:|---:|
| Parent and flat loss on 14,580 observed direction-hours | 3,693.428 nats each | 3,688.783 nats each |
| Observed parent minus flat loss | 0 nats | 0 nats |
| Full-panel loss difference over all assignments of 2,936 missing labels | [0, 0] nats | [0, 0] nats |
| Scheduled shifts per policy / known high-volume events covered | 872 / 506 | 872 / 506 |
| Possible events covered per policy / paired difference | 506–646 / [0, 0] | 506–646 / [0, 0] |
| Measured issue time, parent / flat, including the seasonal calendar | 0.477 / 3.664 µs per direction-hour | 0.343 / 3.817 µs per direction-hour |

The seasonal calendar tied for lowest loss on both clocks and took 0.007 and 0.009 µs per direction-hour to issue. Flat search compared 277 residual states including empty, giving 14,840,552 candidate-by-valid-row comparisons on the delayed clock. Its grouped kernel evaluated 53,576 base losses and 214,304 shifted losses to rank them. The parent searched only empty, with the same 53,576 base losses. Flat retained 277 distinct candidate functions even on the later valid subsets, so duplicated functions did not explain its empty decisions. [Costs](costs.csv) · [Distinct functions](alias_counts.csv)

Only the adaptive pair-residual model installed changes. Its delayed January proposal gained 37.43 nats at validation. After installation in March, it added 243.98 nats of loss over its seven months of service compared with keeping the seasonal calendar. Across the full year, pair adaptation was worse by 243.98 nats delayed and 142.47 prompt. Its last prompt proposal qualified after the December issue and had no future service. [Edit follow-up](review_service.csv) · [Served states and exposure](state_runs.csv)

## Source and clock

The event is at least 25 measured bicycle passages in one direction during a local hour at Seattle's Burke-Gilman Trail counter north of NE 70th Street. All policies learned from the original 2017–2024 City edition. A separate date-scoped request supplied 2025. Both protocols and their hashes preceded that request. The lead clarified the wording for the issue and first-release sequence between the source and evaluation seals. The registrations preserve both versions. [Source registration](source/source_lock.json) · [Evaluation registration](protocol_lock.json) · [Field definitions](../../round_15/evaluation/source/field_mapping.json) · [City catalogue](https://data.seattle.gov/d/2z5v-ecg8)

Each model issued a complete month of northbound and southbound direction-hours at month start. The primary clock releases the month two blocks earlier, and the prompt clock releases the preceding month. The original issue-date publication vintages are unavailable. Of the 17,516 issued 2025 direction-hours, 14,580 had valid bicycle counts. These included 1,858 northbound and 1,895 southbound high-volume hours. All 2,936 missing counts occurred in matched north–south pairs. Each month retained some valid observations. The 2025 pedestrian channels were unavailable, precluding the five-channel sum check. [Monthly and directional coverage](source/README.md) · [Independent source audit](source/source_verification.json)

## Original records and tests

| Evidence | Contents |
|---|---|
| [Results and comparisons](RESULTS.md) and [outcomes](results.json) | All 13 policies on the same hours, both clocks, month and direction strata, all 78 paired contrasts and threshold decisions |
| [Issue probabilities](panels.csv.gz) and [issue and release chronology](issues.jsonl.gz) | Both directions, observed and missing targets, original model and challenger forecasts, effective states, review decisions and terminal releases |
| [Commissioning](commission.json), [feature dictionary](domain.json) and [searched losses](neighbor_losses.csv.gz) | Warm-selected A and best nonempty P, eligible residuals for each model, candidate loss and four-month history |
| [Distinct forecast functions](alias_counts.csv) and [equivalent candidate groups](alias_groups.json.gz) | Counts and exact signed-ID groups on all 144 physical cells, actually issued cells and later valid cells |
| [Selected observation shifts](schedule.csv.gz) and [schedule costs](schedule_costs.json) | A monthly budget of floor(H/10) one-direction shifts across H intended hours, frozen per model before outcomes, with known hits and missing exposure |
| [Source reasons](bounds_inputs.csv.gz) and [attaining labels](bounds_witness.csv.gz) | Sharp paired full-panel loss bounds with issued forecasts fixed and each unknown binary label free |
| [Reviews and later service](review_service.csv) and [served-state runs](state_runs.csv) | Original nominations, elapsed time to first release, increment gain, actual installed service and subsequent loss against retaining the incumbent |
| [Costs](costs.csv), [native work](work.json), [timing](timing.json), [allocations](allocations.json) and [standalone calendars](base_costs.json) | Warm commissioning, scored search, future validation, state and temporary allocation costs on the actual issued grid |

North and south share time and source conditions. The full-panel loss bounds retain the registered paired forecast comparison at each missing direction-hour. The observation metric counts a covered high-volume direction-hour. Its bounds cancel missing observations selected by both schedules. The 10% budget is illustrative, and intervention costs in dollars are unavailable. [Outcome and allocation protocol](OUTCOMES_PROTOCOL.md)

## Reproduction

From the project root, use the project Python environment and a fresh directory. The wrapper verifies the archived inputs and model, uses the shared training lock and runs three native chronological passes. A separate replay measures allocations for each arm under each clock. Two clean executions, with three native passes each, reproduced all 15 deterministic artifacts byte for byte. An independent model reconstructed all 4,101,240 served probabilities and 20,636 challenger probabilities within 2.23 × 10⁻¹⁶, all 139 candidate rankings, and the 22,672 selected observation slots across the 13 policies and two clocks. Timing and allocation receipts are machine-specific. [Numerical seal](implementation_lock.json) · [Original execution](execution_receipt.json) · [Independent verification](verification.json) · [Fresh replay comparison](reproduction.json)

```sh
d=research/growth_coordination_20261120/round_16/evaluation
repeat_dir=$(mktemp -d)
.venv/bin/python -B "$d/execute.py" --output-dir "$repeat_dir"
.venv/bin/python -B "$d/outcomes.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/mechanism.py" --directory "$repeat_dir"
for file in alias_counts.csv alias_groups.json.gz panels.csv.gz issues.jsonl.gz neighbor_losses.csv.gz bounds_inputs.csv.gz domain.json work.json commission.json results.json bounds_witness.csv.gz schedule.csv.gz review_service.csv state_runs.csv mechanism.json
do
    cmp "$d/$file" "$repeat_dir/$file"
done
.venv/bin/python -B "$d/profile_native.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/base_costs.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```
