# A split hurdle at two Seattle counters

**The additional split hurdle increased loss on the registered Fremont comparison.** On two-month feedback, the guarded tree accumulated 1,542.626 nats and the unguarded tree 1,539.867 across 4,775 withheld counter readings. The signed gain was −2.760 nats, or −0.000578 per reading. The guard gained 4.221 nats on 2,201 quiet hours and lost 6.981 on 2,574 busy hours. The direct quarter calendar had the lowest loss of the nine policies, 1,473.363. The guard ranked sixth, behind the refittable root by 46.696 nats and ahead of the fixed bank by 63.625. [Fremont results and costs](fremont/RESULTS.md) · [Source census](source/CENSUS.md)

| Site and scored window | Feedback delay | Valid withheld A | Guarded loss | Unguarded loss | Unguarded minus guarded | Guard rank of 9 | Lowest-loss policy |
|---|---:|---:|---:|---:|---:|---:|---|
| Fremont, 2015–16 | 2 months | 4,775 | 1,542.626 | 1,539.867 | −2.760 | 6 | Quarter calendar |
| Fremont, 2015–16 | 1 month | 4,775 | 1,380.893 | 1,377.770 | −3.123 | 4 | Fixed stump bank |
| Thomas Street, 2024–25 | 2 months | 4,125 | 1,429.460 | 1,429.460 | 0 | 3, tied | Month calendar |
| Thomas Street, 2024–25 | 1 month | 4,125 | 1,517.966 | 1,533.763 | +15.797 | 6 | Month calendar |

**The separate Thomas Street transfer depended on release timing.** With delayed feedback the trees served identical forecasts. With prompt feedback the guard gained 12.298 nats on quiet hours and 3.499 on busy hours. Even on that positive contrast the refittable root beat the guard by 100.058 nats and the fixed bank beat it by 76.466. Thomas Street reuses a previously studied edition. Its results remain distinct from the fresh Fremont window. [Thomas Street results and costs](thomas/RESULTS.md)

## What changed on the original histories

Both switch orders attribute the entire delayed Fremont contrast to May 2016. The guard used a newly fitted unsplit parent and the unguarded rule used the proposed split. Although the parent gained 0.24 nats on the first held monthly issue, it lost 3.558 nats over the first three issues together. It recovered 0.798 in the remaining months. On prompt Thomas Street feedback, the same +15.797 total came mostly from the first three months when intervening on guarded histories (+15.545), and mostly from later months on unguarded histories (+17.703). The choice of prior history changed the timing assigned to the gain. [Switch contributions, later searches and replay costs](SWITCHES.md) · [Fremont native decision evidence](fremont/MECHANISM.md) · [Thomas Street native decision evidence](thomas/MECHANISM.md)

## Source, missingness and action costs

Fremont A is the field fremont_bridge_sb and B is fremont_bridge_nb. The City’s dataset description and column definitions disagree about sidewalk assignment. Both loops record pathway passages irrespective of direction. Thomas A and B are the original northbound and southbound pedestrian fields. A busy hour required at least 25 measured passages at that field. The fresh Fremont query and both site contracts were sealed before acquisition. The Thomas transfer used the pinned Round 17 raw response. [Source registration](source/PROTOCOL.md) · [Joint pre-acquisition seal](protocol_lock.json)

Each site had 17,540 intended scored hours and 24 monthly issue panels per clock. B remained hidden throughout scoring. A stayed hidden on all dates selected by the registered digest. Every withheld A hour had an accepted target at each site. Fremont had three naturally missing A readings elsewhere in the full scored window. Across all valid Fremont readings the delayed guarded gain was +11.929 nats. The policies assigned identical probabilities on the three unknown hours, so the sharp paired all-hour bound also equals +11.929. Thomas had complete observations throughout its scored window. The issued panels retain every timestamp and holdout date regardless of outcome. [Fremont paired bounds](fremont/a_gains.csv) · [Thomas paired bounds](thomas/a_gains.csv)

Each policy scheduled 1,746 observation hours per site and clock. On delayed Fremont feedback both direct-A plans selected 1,691 busy hours, left 55 selected hours quiet and missed 7,621 of the 9,312 measured busy hours. The guarded exclusive plan captured four fewer measured exclusive events, with a sharp paired range of [−4, −4]. On prompt Thomas feedback the guard captured 61 more direct-A busy hours and 44 more exclusive events. These are historical counter outcomes at the scheduled times. The data provide no staffing intervention outcomes. [Fremont shift assignments and bounds](fremont/shift_gains.csv) · [Thomas shift assignments and bounds](thomas/shift_gains.csv)

On the delayed Fremont holdout the guarded mean probability was 0.567 against a measured busy fraction of 0.539. Its Brier score was 0.09780. Issuing the guarded forecast cost a median 1.487 µs per scored hour including commissioning on the recorded machine. Unguarded cost 1.420 µs and the fixed quarter calendar 0.103 µs. Timing varied across runs. The original records distinguish issue and release time, counts of learning operations, temporary and retained allocations, schedule construction and source bytes. [Fremont calibration](fremont/calibration.csv) · [Fremont raw costs](fremont/costs.csv) · [Thomas raw costs](thomas/costs.csv)

## Reproduction

Run with Python 3.12 and NumPy 2.3.5 from the repository root. The supplied workspace has both in .venv. The following commands reuse the preserved source bytes and write repeat panels to temporary directories. Each full clean run compares all 45 deterministic artifacts for its site with the original files, including both clock-specific switch archives.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_23/evaluation/source/verify_source.py
.venv/bin/python -B research/growth_coordination_20261120/round_23/evaluation/reproduce.py --site fremont
.venv/bin/python -B research/growth_coordination_20261120/round_23/evaluation/reproduce.py --site thomas
```

The source census preceded issuance. The isolated native worker staged one first-due tape per site, pinned numerical code and clock settings. The compact switch runner used the original exogenous bases, features and released labels. An assessor separately prices the actual held readings. The literal verifier reconstructs warm commissioned states, closures, candidate searches and every switch using an independent implementation. Timing receipts preserve the original machine measurements. [Public native contract](CONTRACT.md) · [Implementation seal](implementation_lock.json) · [Switch seal](switch_lock.json) · [Independent numerical and action verification](verification.json) · [Clean reproduction receipts](reproduction.json)
