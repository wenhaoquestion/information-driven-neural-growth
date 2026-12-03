# Reproduce the historical residual forecasts

The two City editions, original assessment grids, fixed bank and eight other historical controls are bound in the source registry. All work here can be repeated locally. The direct bank probability for each warm block is the actual Round 23 precommissioning quarter marginal. The incoming bank moves at each original release. The five residual learners only receive the just-issued bank, 26 original predicates and feedback that has fallen due. [Source and controls](source/PROTOCOL.md) · [Field model and pricing](CONTRACT.md)

From the workspace root use the provided Python environment. Each command defaults to a separate temporary output directory and compares generated files against the retained original. A complete replay covers every warm and scored issue, both clocks, standalone costs, every historical score and shift assignment, and effective residual decisions.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_24/evaluation/test_field.py
.venv/bin/python -B research/growth_coordination_20261120/round_24/evaluation/test_outcomes.py
.venv/bin/python -B research/growth_coordination_20261120/round_24/evaluation/test_mechanism.py
.venv/bin/python -B research/growth_coordination_20261120/round_24/evaluation/reproduce.py --site fremont
.venv/bin/python -B research/growth_coordination_20261120/round_24/evaluation/reproduce.py --site thomas
```

To keep a replay, pass an empty directory with --work-dir and a new receipt path with --receipt. Round 23’s prepared assessment remains outside the numerical staging directory. A separate standalone pass prices the bank and each of the five bank-plus-residual combinations through their normal calls. Its three timing passes and one allocation trace check every warm and scored public joint and scalar forecast hash, the final bank and calendar work, and residual work against the original deployment.

The residual direct-A values used by the gate are the shared head’s original outputs. R23 separately stored both the scalar bank marginal and four rounded joint cells. The public adapter copies the original joint on every row with unchanged direct A, including every warm row. Elsewhere the shared head preserves the bank’s B conditionals within each A class. Rounding of a sum of two original cells can differ from the original marginal by an ulp. Native complete-joint diagnostics refer to the shared head’s own lift. Public joint scores, ties and exclusive shifts use the archived issued joint. A-only losses, gate evidence and direct-A shift schedules use its issued scalar throughout.

The independent reconstruction prices every physical outcome on original dates, checks the complete set of historical bank probabilities, independently fits and prices candidate residuals, checks the frozen review probabilities and verifies the resulting schedule and cost accounting. The published evaluation uses development cohorts shared with Round 23. All nonzero decisions, ties, vetoes and terminal closures retain their original absolute issue numbers. [Public targets](OUTCOMES_PROTOCOL.md) · [Clean receipts](reproduction.json) · [Independent check](verification.json)

The service reader’s original test registration referred to an earlier version of the prototype’s artificial fixture. Its exact bytes are preserved under registration/service_residual_fixture.py. Three tests ran in fresh interpreters against each fixture version. Both produced the same complete service digest on 22 artificial trajectories, and both sites’ published service outputs still match their original hashes. The field deployments used the final frozen numerical head. [Fixture custody addendum](service_custody_addendum.json) · [Both-version verification](service_fixture_verification.json)
