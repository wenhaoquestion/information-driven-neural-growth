# Reproducing the field panels and their budgets

The pinned City archive provides the 2017–18 warm edition. The sole new City request covers 2019–20. The two previously observed cohorts resolve original source and model paths in place. Source masks, ties and the four numerical transforms were fixed before field evaluation. The original issuer commits 48 monthly issues on each of two separate feedback clocks for each cohort. [Source registration](source/PROTOCOL.md) · [Study registration](protocol_lock.json) · [Source census and vintage reconciliation](source/CENSUS.md) · [Eighteen-arm native freeze](native_lock.json) · [Protected forecast freeze](transform_lock.json) · [Scoring freeze](outcomes_lock.json)

Run from the repository root with the supplied Python 3.12 environment. The following commands use the preserved local data. Each default full run creates a temporary output directory for the cohort. Use `--work-dir PATH --receipt PATH` to retain the full clean cohort and its comparison. Use `--resume` only with the same partly completed clean replay.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_26/evaluation/test_field.py
.venv/bin/python -B research/growth_coordination_20261120/round_26/evaluation/reproduce.py --site broadway_2019
.venv/bin/python -B research/growth_coordination_20261120/round_26/evaluation/reproduce.py --site broadway_2017
.venv/bin/python -B research/growth_coordination_20261120/round_26/evaluation/reproduce.py --site fremont_2015
```

Fresh native issuance runs the sealed Round 25 calendar, bank and 18 model paths in an isolated process reading a first-due feedback tape. A separate exporter verifies the original bank and growth hashes for every month and projects them into an input containing only issue keys, q, g and bank joint probabilities. The protected worker can access only those inputs, pinned model and runtime modules. Each historical cohort uses its committed native panel. The four transforms preserve native calendar order; the common-weight root uses the full issue including hours without later readings. [Fresh worker](native_worker.py) · [Isolation and projection](issue.py) · [Shared numerical API](../prototype/API.md)

For each cohort the clean comparison hashes the protected forecast file, issue certificates, provenance boundary, score groups, ranks and selected slots, class exposures, full budgets and feasible witnesses. At the fresh site it also checks all native issue, confirmation and work ledgers; three measured native passes and a separate allocation trace cover each of the 18 standalone controls. The four live wrapper prices include their own chronological domain-aware learner, bank and calendar. Each separately timed transform checks its original joint and marginal hashes at every issue. Machine-dependent elapsed times and allocator peaks are retained as observations. [Clean receipts](reproduction.json) · [Literal independent reconstruction](verification.json)

The independent verifier rereads the raw editions, computes the protected probabilities and budgets separately, and checks published score and cost receipts. The small fixture option enumerates binary outcomes and subset choices without opening field data.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_26/evaluation/verify.py --fixtures
.venv/bin/python -B research/growth_coordination_20261120/round_26/evaluation/verify.py --output /tmp/r26-independent.json
```

The combined replay index also re-renders six published score, class-bound, budget and shift tables per cohort from clean score groups. With a retained directory containing one clean subdirectory for each of the three cohort IDs, use the `--work-dir` and `--output` options of [the index generator](summarize_replays.py). [Normalized lookup tables and ranking costs](broadway_2019/RESULTS.md)
