# Elliott Bay Trail pedestrian schedules, January–August 2026

**Allowing the tree to learn from a single meter changed its delayed schedule in a favorable direction against the complete-only tree. The City archive permits anything from a tie to 129 additional exclusive hits across 581 shifts.** The two plans shared 443 identical shifts, chose opposite directions on 44 other shared hours, and each chose 94 hours absent from the other plan. All 129 additional possible hits were on newly selected southbound shifts. Seattle recorded no usable southbound reading in the entire window. Every one of the 5,590 available northbound readings was below 25 pedestrians per hour. These are identification bounds for this archived window. They carry no sampling-confidence interpretation. [Findings](FINDINGS.md) · [Source and monthly coverage](source/README.md) · [All policy results and costs](RESULTS.md)

| Feedback used during learning | First release | Observed-reading tree minus complete-only tree, exclusive hits | Observed-reading tree minus observed-reading bank, exclusive hits | Reduction in loss against complete-only tree on supplied readings, nats |
| --- | --- | ---: | ---: | ---: |
| Date-hash outage | Two months | [0, 129] | [−65, 0] | 274.20 |
| Date-hash outage | One month | [0, 178] | [−24, 0] | 378.57 |
| Natural telemetry | Two months | [0, 138] | [−63, 0] | 525.23 |
| Natural telemetry | One month | [0, 171] | [−38, 0] | 688.10 |

The fixed observed-reading stump bank weakly dominated the observed-reading tree's exclusive schedule on all four paths. The fixed pooled calendar had the lowest loss on the supplied readings in all four. On the primary path the tree saved 54.85 nats over a single adaptive root, with the corresponding exclusive-hit difference spanning −4 to +26. Each of the five installed splits from the observed-reading tree lost to its matched unsplit refit in both confirmation and first service. The gate tested each candidate against the serving incumbent. Refitting could improve that incumbent even when the extra branch added no benefit. [Marginal and joint scoring](RESULTS.md) · [Matched-parent comparisons](MECHANISM.md)

Under the primary clock, scoring both telemetry paths on the same available northbound readings put the administratively masked tree 26.93 nats behind its natural-telemetry counterpart. The prompt difference was 10.75 nats in the same direction. Complete-only growth served its warm root throughout. The four-release history eventually held no complete discordances, so no candidate split could then meet the minimum support on both sides. Source assessment retained all 2,351 usable readings hidden by the day mask. The 241 fully missing hours and every naturally missing southbound label remained unknown for evaluation. The direct archive cannot identify realized exclusive counts, complete-pair joint or conditional losses, or the effect of staffing. [Telemetry contrasts](telemetry.csv) · [Search eligibility](fit_support.csv) · [Source limitations](source/README.md)

### Deployment costs

On the masked two-month path, standalone median issue time was 2.079 µs per intended hour for observed-reading growth, 1.716 µs for complete-only growth, 0.280 µs for the observed-reading stump bank, and 0.021 µs for the pooled calendar. Corresponding release times were 0.210, 0.226, 0.397 and 0.038 µs per hour. Issue time includes January commissioning. The observed-reading and complete-only trees each used a combined head-plus-calendar numeric peak upper bound of 4,263,618 bytes. The bank's upper bound was 261,768 bytes. It represented 2,871 distinct functions and 16,740,801 conceptual expert–hour predictions during the target window. Grouped calculations avoided allocating that dense array. Sorting and tie generation have separate measured costs. Timing depends on the machine and system load. [All 60 policy deployments](costs.csv) · [Schedule cost by design](schedule_costs.csv) · [Raw timings and traced memory](standalone_costs.json)

### Reproduction and audit

The source and evaluation registrations were sealed before the City request at 04:18:11 UTC on December 3, 2026. The runner and shared numerical head were separately sealed before the first public issue. Each scenario used one physically staged feedback-only tape. A first-due release exposed only values allowed on that clock. The evaluator read the original assessment after fixing assignments on all 32 scored monthly panels. [Pre-acquisition registration](protocol_lock.json) · [City receipt](source/source_receipt.json) · [Numerical seal](implementation_lock.json) · [Issue and release contract](CONTRACT.md) · [Scenario file boundaries](boundary.json)

The lead separately scored the 2,351 known northbound readings hidden from the learners. On these same withheld hours, observed-reading growth saved 224.10 nats against complete-only growth under delayed feedback and 298.78 nats under prompt feedback. The fixed observed-reading bank scored lower than both trees on both clocks. This check addresses the northbound forecast only. [Withheld north results](../checks/withheld_north.md) · [Independent schedule reconstruction](../checks/primary_issues.json)

From the repository root, run the following commands in the project Python environment. The reproduction command builds in a fresh temporary directory. It compares 36 original issue, action, service and scoring artifacts byte for byte. The independent verifier reconstructs numerical decisions from the source and tests the information boundary. The original evaluation used Python 3.12.14, NumPy 2.3.5, an eight-logical-CPU ARM Mac and one native-library thread per worker.

```sh
study=research/growth_coordination_20261120/round_20/evaluation
.venv/bin/python -B "$study/source/verify_source.py"
.venv/bin/python -B -m unittest discover -s "$study" -p 'test_*.py'
.venv/bin/python -B "$study/reproduce.py"
.venv/bin/python -B "$study/verify.py"
```

To measure policy and scheduling costs on another machine, specify a new output directory. Each price run checks all original probability digests and final work counters. The scorer prices three budget-constrained schedule designs and records ties separately.

```sh
study=research/growth_coordination_20261120/round_20/evaluation
target_dir=$(mktemp -d)
.venv/bin/python -B "$study/execute.py" --output-dir "$target_dir"
.venv/bin/python -B "$study/outcomes.py" --directory "$target_dir"
.venv/bin/python -B "$study/execute.py" --prices-only --output-dir "$target_dir"
```

[First execution receipt](execution_receipt.json) · [Bytewise reproduction](reproduction.json) · [Independent verifier](verify.py) · [Independent audit receipt](verification.json) · [Source verifier receipt](source/source_verification.json) · [Complete issue probabilities](panels.csv.gz) · [Issue and release commitments](commitments.jsonl.gz) · [All assignments](schedule.csv.gz) · [Attaining outcome assignments](bounds_witness.csv.gz)
