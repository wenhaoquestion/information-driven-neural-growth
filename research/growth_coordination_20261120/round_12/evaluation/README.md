# Seattle month-start forecasts for 2025

Under the registered two-month release delay, replacing a previously accepted calendar correction increased loss by 12.974 nats relative to keeping the first correction. Both policies issued the same forecasts through August. The September replacement cost 23.671 nats over its remaining horizon, and the November replacement recovered 10.696. Under the one-month clock, three replacements together saved 24.723 nats. The best warm correction held fixed led all eight policies on the delayed clock. Immediate use of the highest historical score led on the prompt clock. [Study results](RESULTS.md) · [All monthly comparisons](contrasts.csv)

Every policy issued at month start for all 8,758 eligible local hours. All 2025 outcomes settled, including 3,736 hours with at least 100 Fremont Bridge passages. The 2017–2024 warm history includes eleven issued hours that never settled. Both clocks are retrospective publication scenarios. [Source coverage and verification](source/README.md) · [Settled and issued decisions](decisions.csv)

An independent replay reconstructed all 1,261,920 warm and scored policy probabilities, including the 140,128 forecasts issued for 2025. The largest probability discrepancy was 2.56 × 10⁻¹⁵, and the largest policy loss discrepancy was below 4.6 × 10⁻¹³ nats. Every fresh review and each replacement's contribution to the primary comparison reconciled. [Independent verification receipt](verification.json)

## Registration

On December 1, 2026 UTC the Seattle source registration was sealed at 07:55:05 and the evaluation registration at 07:56:57. Retrieval of the new edition began at 07:57:32. All three warm editions were checked against their compressed and original City response digests before retrieval. The 41-file executable input manifest was sealed at 08:06:42, before the first 2025 policy replay began at 08:06:55. [Source registration](source/source_lock.json) · [Evaluation registration](protocol_lock.json) · [Acquisition receipt](source/source_receipt.json) · [Executable manifest](implementation_lock.json) · [Run receipt](execution_receipt.json)

## Contents

| Artifact | Contents |
|---|---|
| [Hourly panels](panels.csv.gz) | All 78,870 warm and scored targets per clock with original base, served and challenger probabilities, issue time, target time and nullable settlement |
| [Issue and release records](issues.jsonl.gz) | Issue-time history, active correction, current or pending challenge, due release, accepted and rejected reviews, panel digest and terminal settlement |
| [Bank weights](bank_weights.csv.gz) and [dictionary](domain.json) | All 1,421 expert weights at every issue, the 37 predicates, and the ordered correction IDs |
| [Scores and contribution of each change](results.json) | Both clocks, eight policies, 28 paired contrasts per clock, monthly and annual losses, thresholds and subsequent gains or losses from each accepted change |
| [Costs](costs.csv), [native work](work.json), [timing](timing.json) and [calendar benchmark](base_costs.json) | Warm and deployment costs, serving and ranking, pending rows, state and timing for the correction and calendar policies |
| [Independent model verification](verification.json) and [fresh replay comparison](reproduction.json) | Model and outcome checks plus byte comparisons across two complete executions |

## Reproduction

From the project root, run the following commands with the project environment. The original execution used Python 3.12.14 and NumPy 2.3.5. The wrapper stages the sealed code in a fresh import tree and checks the archived inputs before and after the run. Each invocation takes the project training lock and measures three rotated native passes. An independent execution reproduced all six deterministic output files byte for byte. Local timing and allocation measurements are recorded separately. [Frozen code](execution_files.zip) · [Shared panel contract](../prototype/API.md)

```sh
d=research/growth_coordination_20261120/round_12/evaluation
repeat_dir=$(mktemp -d)
.venv/bin/python -B "$d/execute.py" --output-dir "$repeat_dir"
.venv/bin/python -B "$d/outcomes.py" --directory "$repeat_dir"
for artifact in panels.csv.gz bank_weights.csv.gz issues.jsonl.gz domain.json work.json results.json
do
    cmp "$d/$artifact" "$repeat_dir/$artifact"
done
.venv/bin/python -B "$d/base_costs.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```

The full source-verification commands are in the source report. The standalone calendar benchmark compares seasonal, quarterly and 72-cell probabilities for every warm and scored hour against the original panel. [Source reproduction](source/README.md) · [Standalone calendar instrumentation](base_costs.py)
