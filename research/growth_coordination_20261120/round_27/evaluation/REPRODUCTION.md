# Reissuing the retrospective field comparison

The source manifest points to the three archived Seattle cohorts. Every source byte, hour, release clock, masked date and historical forecast comes from Round 26 or its pinned Round 25 precursor. The allocator and menu run only on their original forecast inputs. To replay a cohort from the project root, use the supplied Python environment. [Eligibility and scoring registration](protocol_lock.json) · [Source and forecast custody](source/CUSTODY.md) · [Public issue-only contract](CONTRACT.md)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_27/evaluation/test_field.py
.venv/bin/python -B research/growth_coordination_20261120/round_27/evaluation/reproduce.py --site broadway_2019
.venv/bin/python -B research/growth_coordination_20261120/round_27/evaluation/reproduce.py --site broadway_2017
.venv/bin/python -B research/growth_coordination_20261120/round_27/evaluation/reproduce.py --site fremont_2015
```

The default replay uses a temporary directory. Supply `--work-dir` with an empty directory and `--receipt` with an unused output path to retain it. The issuer verifies every original bank and grower joint/direct digest, the two previously protected options and physical row alignment. It streams only the issue’s timestamp keys, original bank joint, bank and growth marginals to the isolated worker, plus digests for the menu check. The menu regenerates both original constituent forecasts and pays their full valuation and selection costs. The allocator calls the shared issue-only solver on all intended hours. It emits its certificate, objective under the grower’s probabilities, worst-subset loss allowance and each direct and lifted joint forecast before assessment. [Worker](field_worker.py) · [Shared solver](../prototype/API.md)

The replay reselects the original monthly shift quotas on all 24 policies before joining outcomes. It repeats each R27 standalone forecast three times for elapsed wall and CPU time, plus one separate allocation trace, checking original per-issue digests each time. The underlying calendar, bank and grower costs come from the same frozen deployment's earlier independent measurements. Clean file comparisons cover deterministic data, price and model-work ledgers; timing and allocator measurements retain their run identity. [Clean reissue index](reproduction.json) · [Independent reconstruction](verification.json)
