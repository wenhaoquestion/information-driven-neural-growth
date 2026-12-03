# Seattle practical study, 2023–2024

The registered question was whether waiting for evidence before adding a second interaction factor would improve hourly forecasts of at least 100 Fremont Bridge passages. Across 17,529 scored hours, the targeted policy saved 2.910 nats against fixed dense rank two. It had already saved 6.569 nats in 2023, before it added the factor. Only one of 13 warm-router leaves qualified, on May 12, 2024. Continuing rank one through the end saved 3.716 nats against targeted birth. The fixed four-feature additive policy had the lowest loss of the twelve. [Scores, routes and costs](RESULTS.md)

The hourly replay assumes the meter count becomes available at the close of its hour. The separate 72-cell calendar study issues an entire month using historical counts available by each assumed cutoff. Allowing the latest completed month reduced calendar loss by 38.306 nats compared with waiting an extra month. Both frozen controls are included in that comparison. [Monthly-release scenarios](monthly/RESULTS.md)

## Registration and source

On November 30, 2026, the two warm editions covering 2017–2022 were checked against their previous digests. The eligibility rules, twelve hourly policies, costs, threshold decisions and separate monthly schedule were registered by 11:35:57 p.m. Pacific. The request for 2023–2024 began at 11:36:49 p.m. The executable model and local dependency tree were sealed at 11:43:02 p.m. before scoring. The local times correspond to December 1 UTC in the machine receipts. [Evaluation registration](protocol_lock.json) · [Source registration](source/source_lock.json) · [Monthly registration](monthly/protocol_lock.json) · [Acquisition receipt](source/source_receipt.json) · [Execution lock](implementation_lock.json)

The source report accounts for all 17,544 wall-hour rows and checks the physical one-hour lag across edition boundaries. The independent source verifier reconstructed all 70,101 eligible warm and scored records from the three City editions. [Coverage and source reproduction](source/README.md)

## Forecasts, decisions and verification

- The scored ledger contains the twelve forecasts for each eligible hour, model routes, outcomes and the same-state counterfactuals for the three matched policies. The warm ledger records the chronological inputs used in training. [Scored hours](ledgers/seattle.csv.gz) · [Warm hours](ledgers/seattle_warm.csv.gz)
- The operating-point report covers thresholds 0.20, 0.50 and 0.80, with actual alert changes, false alarms, missed busy hours and illustrative costs. The birth register includes the twelve leaves that finished with an open or uncompleted search. [Threshold decisions](DECISIONS.md) · [Decision counts](decisions.csv) · [Births and censored routes](births.csv)
- The native timing and work records distinguish warm fitting, serving and updating, route and feature preparation, pair search and retained state. Nine experimental heads also have separate allocation traces. For the three historical controls the cost table reports timings and numerical state, with a lower bound for FTRL. [Costs by policy](costs.csv) · [Measured times and environment](timing.json) · [Measured allocations](allocations.json)
- An independent implementation checked every one of the 210,348 policy-hour forecasts, the registered tests, operating points, period summaries and lineage of the frozen files. A separate verifier checked all 70,160 probabilities in the monthly panels, including issues whose target could not be settled. [Hourly verification](verification.json) · [Monthly verification](monthly/calendar_verification.json)

## Reproduction

Run from the project root. The tested environment used Python 3.12.14 and NumPy 2.3.5 on macOS arm64. The wrapper checks the frozen execution package and all three archived input editions, stages them in a fresh import tree, and writes the new results to the chosen output directory. It requires the original workspace's training lock. Timings and traced allocations are local measurements. [Execution receipt](execution_receipt.json) · [Shared prototype contract](../prototype/API.md)

```sh
d=research/growth_coordination_20261120/round_11/evaluation
repeat_dir=$(mktemp -d)
.venv/bin/python -B "$d/execute.py" --output-dir "$repeat_dir"
cmp "$d/results.json" "$repeat_dir/results.json"
cmp "$d/ledgers/seattle.csv.gz" "$repeat_dir/ledgers/seattle.csv.gz"
cmp "$d/ledgers/seattle_warm.csv.gz" "$repeat_dir/ledgers/seattle_warm.csv.gz"
.venv/bin/python -B "$d/verify.py"
```

A second execution in a fresh directory produced byte-identical results and both forecast ledgers. Run `export.py` to rebuild the birth and decision tables and `make_report.py` to rebuild the results report and cost table from the measured outputs. The source and monthly reports include their independent reproduction commands. [Repeat-run comparison](reproduction.json) · [Source report](source/README.md) · [Monthly report](monthly/RESULTS.md)
