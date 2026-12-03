# Can one working pedestrian meter support a useful new branch?

**At Seattle’s Mountains to Sound Trail counter, expanding split eligibility to westbound readings worsened the registered two-month forecast by 10.31 nats.** The comparison used 7,774 valid, deliberately withheld westbound observations from January 2018 through December 2021. Positive gain means the comparator’s loss minus the A-support tree’s loss. The A-support tree gained 0.70 nats on the 142 readings with at least 25 passages and lost 11.01 nats on the 7,632 quiet readings. The net was −0.001327 nats per withheld reading. The gain was negative in each of the four years. [Registered field experiment](../BRIEF.md) · [Detailed outcomes, years, classes and costs](RESULTS.md)

| Feedback during deployment | Clock | A-support gain against legacy, nats | Against a refittable root, nats | Against the fixed stump bank, nats | Against the direct quarter calendar, nats |
| --- | --- | ---: | ---: | ---: | ---: |
| Permanent simulated east outage | Two months | −10.31 | −43.54 | −71.44 | +31.18 |
| Permanent simulated east outage | One month | +3.05 | +8.61 | −14.52 | +104.90 |
| Naturally reported east | Two months | 0.00 | −43.54 | −71.44 | +31.18 |
| Naturally reported east | One month | 0.00 | +8.61 | −14.52 | +104.90 |

The updating quarter calendar, the pooled direct calendar, the calendar-month control and the rolling four-release rate all had higher two-month losses than A-support. The fixed bank gave the lowest two-month loss, 532.40 nats. Immediate growth gave the lowest one-month loss, 498.71 nats. Returning natural east telemetry changed the legacy tree’s eligibility. Both gated trees then made identical west forecasts on both clocks. Every policy other than legacy produced the same west marginals under the two east scenarios. East availability still changed the auxiliary joint forecast and could change an exclusive-direction assignment. [Loss for every policy and period](west_scores.csv) · [Paired gains, classes and missing outcomes](west_gains.csv)

### What changed in service

On the permanent, delayed path, A-support installed four splits and legacy installed one. All three additional installed splits that failed the legacy eligibility rule lost to their matched unsplit refit on their first service month. The losses were 7.72, 1.21 and 0.24 nats on the released west readings. One of these splits had gained 4.78 nats against its parent during confirmation. The single additional prompt split also lost against its parent in first service. These comparisons use the learner’s original released observations and its historically fitted parent at the same issue. [Review, eligibility and first-service analysis](MECHANISM.md) · [Every split-parent comparison](split_parent.csv)

The lead independently rescored the original split proposals on measurements withheld from the learner. Across the delayed A-support proposals, the fitted unsplit parents gained 16.51 nats over their incumbents on confirmation. Adding branches to those refits cost 1.34 nats. The four installed splits together lost 6.00 nats to their matched parents on withheld first-service readings. [Held-out parent comparison](../checks/heldout_parent_public.md)

Scoring all 31,385 valid west hours gave the A-support tree a gain against legacy of −42.41 nats on delayed feedback and +39.43 on prompt feedback. The joint log-score gains on the complete pairs were identical because the two trees shared the east-given-west conditional within each issue. [Results on all valid west readings](west_gains.csv) · [Complete-pair and bounded joint comparisons](joint_gains.csv)

Each policy received 3,490 westbound shifts, with a fresh 10 percent budget each month. Under the primary clock the trees chose 124 different hours apiece. A-support covered 306 observed busy hours and legacy covered 305. The full-window difference is exactly **+1 covered west-busy hour** under every feasible completion of missing data. Against the fixed bank, the same A-support schedule covered exactly 14 more busy hours. When the task instead required an exclusive event in the selected direction, the primary tree covered exactly three fewer events than legacy. The prompt differences against legacy were zero west-busy hits and four additional exclusive hits. These schedules measure coverage of archived activity. No actual staff deployment or change in pedestrian behavior was observed. [Monthly plans and bounds](shift_gains.csv) · [Every hour and policy’s choice](shift_choices.csv.gz)

### Availability and interpretation

The December 2026 City edition contains 31,385 complete target pairs and 3,671 hours with neither reading. Among 8,661 prespecified west audit hours, 887 had no valid reading. The delayed trees made identical west predictions on those 887 hours, so their paired loss difference stays −10.31 nats under every possible assignment there. On the prompt clock the measured gain was +3.05 and the range across all designated audit hours was +2.88 to +150.38 nats. Audited dates were chosen by hash before retrieval. These ranges describe missing labels within this edition. They give no sampling interval for future years or other counters.

In 2021 all 5,087 valid west readings were recorded zeros and August–December had no valid pair. All five months remain in the original issue, action and cost totals. Under both telemetry scenarios the learner saw the same 23,611 west readings during testing. Permanent east suppression was simulated across the entire test window. The natural comparison supplied every valid east reading when its release was due. Warm training used the captured 2014–17 edition. [Historical edition, outages and field checks](source/README.md) · [Date-hash decisions](source/day_mask.csv) · [Issued probabilities](panels.csv.gz)

### What the extra search cost

A-support evaluated 73,366 scored-period candidates under permanent delayed feedback, compared with 4,308 for legacy. Its standalone issue and release costs were 1.891 and 0.233 µs per intended hour. Legacy used 1.546 and 0.227 µs, the root used 1.415 and 0.192 µs, and the bank used 0.612 and 0.487 µs. Each tree had a combined head-plus-calendar numeric peak upper bound of 2,458,170 bytes. The bank’s corresponding bound was 291,336 bytes. A separate allocation trace measured a Python-visible peak of 25.87 MB for A-support, including temporary allocations and the live benchmark reader. Timings include warm-cut commissioning in the first scored issue, exclude tape parsing and audit writes, and depend on machine load. [Measured costs for all 48 deployments](costs.csv) · [Shift ranking costs for both decisions](schedule_costs.csv)

### Reproduce the study

The City query, count validity rules, evaluator and code pathways were sealed before the first observation request. A second numerical seal pinned the completed shared model package, calendars, outcome scorer and isolated worker before the first public forecast. Each worker received its own timestamp/west/east tape. The outcome scorer fixed exact monthly choices from original binary and joint probabilities before opening assessment. [Pre-acquisition seal](protocol_lock.json) · [Source receipt and authorization](source/source_receipt.json) · [Operational seal](implementation_lock.json) · [Numerical interface](CONTRACT.md) · [Recorded process inputs](boundary.json)

From the repository root, run the following commands in the project environment. The reproduction script uses a fresh temporary directory and compares 33 deterministic artifacts by full-file digest. The independent verifier reconstructs the data, learned trees and shift choices and checks the cost receipts. The original environment used Python 3.12.14, NumPy 2.3.5 and one native-library thread per worker. The lead also reconstructed the primary score directly from the issued west probabilities. [Direct primary check](../checks/primary_public.json)

```sh
study=research/growth_coordination_20261120/round_21/evaluation
.venv/bin/python -B "$study/source/verify_source.py"
.venv/bin/python -B -m unittest discover -s "$study" -p 'test_*.py'
.venv/bin/python -B "$study/reproduce.py"
.venv/bin/python -B "$study/verify.py"
```

To repeat timings on another machine, select a new output directory. The standalone benchmarks verify each original direct-west and joint forecast hash and final work counter. Schedule sorting and tie-key construction are timed separately.

```sh
study=research/growth_coordination_20261120/round_21/evaluation
target_dir=$(mktemp -d)
.venv/bin/python -B "$study/execute.py" --output-dir "$target_dir"
.venv/bin/python -B "$study/outcomes.py" --directory "$target_dir"
.venv/bin/python -B "$study/execute.py" --prices-only --output-dir "$target_dir"
```

[Original issue and release receipt](execution_receipt.json) · [Reproduction receipt](reproduction.json) · [Independent verification receipt](verification.json) · [All assignments](schedule.csv.gz) · [Sharp-bound witnesses](bounds_witness.csv.gz) · [Standalone pricing](standalone_costs.json)
