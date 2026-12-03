# What can one working pedestrian counter teach a growing tree?

A single working counter can teach a directional correction if the model knows how often both directions are busy and how often exactly one is busy. Under the registered independent outage, a correct split against the unchanged base obtains **2.227 expected nats per 64 heterogeneous hours**, up from **0.839** using the complete pairs alone. Full telemetry would supply 3.356. This additional information can improve forecasts before enough paired observations arrive to authorize a new branch. [Information proof](INFORMATION.md) · [Eligibility theorem and archive audit](SUPPORT.md)

| Registered delayed comparison | Observed-reading growth minus complete-only growth |
|---|---|
| Heterogeneous simulation, independent outages, 24 seeds | **+4.96 observed exclusive hits per seed** out of 1,152 assignments, paired 95% interval −5.80 to +15.71. Thirteen seeds gained and eleven lost. The original assignments gained **10.35 expected hits** under the known law, paired interval +1.92 to +18.77. |
| Elliott Bay, January–August 2026, 581 assignments per arm | **0 to +129 exclusive hits** across compatible completions. A tie remains possible. All 5,590 measured north readings were below the busy threshold, and none of the 5,831 target hours had a valid south reading. |

With prompt feedback the simulation gained 4.92 observed hits per seed (−4.38 to +14.21) and 9.16 expected (+1.35 to +16.98). The public prompt interval was 0 to +178 under masked feedback. Keeping natural telemetry gave intervals of 0 to +138 delayed and 0 to +171 prompt. The distinct, prespecified single-meter assessment found **224.10 fewer nats of north loss** under delayed feedback on the 2,351 administratively withheld north readings. [Original issued-schedule comparison](../checks/primary_issues.json) · [Withheld-meter assessment](../checks/withheld_north.md) · [Registration](../BRIEF.md)

## What changes the interpretation

- **Whether the outage depends on something visible.** If south availability depends only on already-observed north, summing candidate probabilities over compatible states gives a valid report likelihood ratio. If availability depends on hidden south, the probability of each report must include the mask mechanism. In an exact finite example, ignoring that mechanism raised the first-look probability of adopting a wrong edit from 1.54% to 66.78%. With unknown reporting rates, the same observed law can imply full-data gains of +.05 or −.10 nat/hour. [Identification proof and witnesses](IDENTIFICATION.md) · [Sequential assumptions, errors and power](EVIDENCE.md)
- **Whether new branches are admissible.** A single meter identifies a correction on a fixed leaf when the aggregate model is correct. In the masked public delayed searches the observed-reading tree excluded 93 of 154 node–predicate combinations under the shared complete-discordance rule. In 84 of those, both prospective children had informative readings. On the heterogeneous random-outage simulation, that same rule excluded just six of 10,560 depth-one options for observed-reading growth. Exclusion counts describe lost fitting opportunities. Their true exclusive-hit benefit is unknown. [Support counts and direct learner-tape replay](SUPPORT.md)
- **Whether the common base is right.** An ignorable outage can still shift a fitted direction when the calendar misstates the both-busy mass. A legal split saved 0.679 observed nats over the complete-only solution on a 64-hour panel while losing 0.12 expected exclusive hits. On stationary simulated traffic with selection by hidden south, the observed-reading trees in service underestimated the north share among discordances by 20.34 percentage points. [Population optima and adverse panel](PROJECTION.md) · [Original served-tree calibration](SERVED.md)
- **How the observed probability relates to the decision.** With correct shared aggregate probabilities, absolute observed-law KL controls exclusive-hit regret even with only north working. Without this constraint, two models can predict the north bit identically and disagree by 0.989 expected hit on one assignment. On the public readings a single root of −1.5 attained the best possible hindsight north score in the whole direction-only tree family. Its delayed minimum of 9,018.08 nats shows how much loss persisted with frozen aggregate probabilities. [Decision proof](DECISION_BOUND.md) · [Public model-class floor](PUBLIC_FLOOR.md)
- **What a fixed architecture can learn.** Reweighting the identical 1,331-function bank with singleton readings added 31.83 observed hits per seed over complete-only bank weighting (+25.38 to +38.29). It also beat observed-reading growth by 14.67 hits (+5.16 to +24.18) under the primary simulated outage. The bank issued 16.36 million dense-equivalent expert-hour predictions per seed. The growing tree scored about 67,003 candidate edits and the complete-only tree about 86,100. [Finite bank construction](BANK.md) · [Original weights, forecasts and costs](BANK_ARCHIVE.md)

## Reproduce

Run from the project root with the project Python, the Round 19 law functions and the original Round 20 archives. The archive checks read the saved issuance and release artifacts. The finite native bank fixture uses its own short synthetic sequence. Checks that integrate over the registered hash probabilities describe the mask-averaged design; the support replay also conditions directly on the realized hash masks.

~~~sh
r20=research/growth_coordination_20261120/round_20/theory
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
for script in "$r20"/check_*.py; do
    case "$script" in
        */check_identification.py) .venv/bin/python -B "$script" --native ;;
        */check_support.py) .venv/bin/python -B "$script" --archives --public ;;
        *) .venv/bin/python -B "$script" ;;
    esac || exit 1
done
~~~

The verification receipt identifies each script, its complete invocation options and the output digest of the saved run. The checks contain numerical tolerances for platform-level floating-point differences. [Verification receipt](verification.json) · [Controlled archive schema](../prototype/STUDY_API.md) · [Public execution receipt](../evaluation/execution_receipt.json)
