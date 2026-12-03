# Fresh Spokane Street Bridge evaluation for 2025

The study forecasts whether the south pathway records at least 50 passages in a local hour. Each policy issued a full month using only calendar features and earlier released monthly counts. The delayed scenario releases t−2 before issue t, and the prompt scenario releases t−1. The primary comparison is the natural-log loss of the model with two editable terms minus that of the model protecting its warm term. Negative differences favor allowing both terms to change. [Registered evaluation](PROTOCOL.md) · [Model interface](../prototype/API.md)

**The primary comparison was an exact tie.** Both delayed policies served the same states on all 8,758 intended hours. With prompt release, the editable model retired the warm term in August and incurred 102.430 additional nats. All 697 missing hours had identical primary-policy probabilities under each clock, so their unknown labels contribute exactly zero to the comparison. Both the unrestricted and bracketed full-panel intervals reduce to a point on each clock. The quarter-smoothed calendar had the lowest settled loss among all ten policies on both clocks. [Results](RESULTS.md) · [Monthly and annual bounds](bounds.csv)

## Data and registration

The archived 2017–2024 edition supplied 96 warm blocks with 66,102 valid labels among 70,112 issued hours. Its original counts, mixed-resolution mask and ordered inputs were checked against the previous edition. The evaluation and 2025 query were sealed on December 1, 2026 UTC, before the City request began at 08:47:10. The mixed-resolution rule was part of this new registration. [Evaluation lock](protocol_lock.json) · [Query and source lock](source/source_lock.json) · [Acquisition receipt](source/source_receipt.json)

The 2025 grid contains 8,758 unique Seattle hours. Of these, 8,061 settled, with 1,292 high-volume events and 6,769 negatives. May contributed 106 invalid combined totals, and July contributed 591 hours with conflicting records. All policies issued forecasts for all 697 of these hours. The count-bracket rule leaves every one of their labels free. All 153 settled July hours had an explicit zero count. The longest continuous zero run on the counter was 749 hours spanning May and June. [Source report](source/README.md) · [Monthly coverage](source/coverage.json) · [Per-hour admissible labels](bounds_inputs.csv.gz)

## Outputs

| Evidence | Contents |
|---|---|
| [Results](RESULTS.md) and [machine-readable outcomes](results.json) | Ten policies, both clocks, complete and settled exposures, monthly and annual paired losses, nominal alert thresholds and full-panel bounds |
| [Forecasts](panels.csv.gz) and [issue and release records](issues.jsonl.gz) | Original forecast, shadow, nullable settlement, served canonical state, fresh decision, terminal settlement and both mixture components |
| [Warm freeze](commission.json), [ordered entries](domain.json) and [searched state losses](neighbor_losses.csv.gz) | Cut histories, initial warm choices and a lookup of every state and raw historical loss from each operational search |
| [Endpoint witnesses](bounds_witness.csv.gz) | Each missing target's two possible paired contributions and the labels attaining both bounds for each clock and assumption |
| [Costs](costs.csv), [native work](work.json), [timing](timing.json) and [allocation](allocations.json) | Warm selection, four-block search and rereads, pending state, gate and mixture work, actual call durations and separately traced allocator peaks |
| [Calendar costs](base_costs.json) and [audit storage](audit_storage.json) | Standalone base provisioning and the encoded versus decoded size of the archived forecasts and diagnostics |

## Reproduction

From the project root, the wrapper stages the frozen code and two pinned City editions in a clean import tree. Run under the project's Python/NumPy environment. It checks input hashes and takes the common training lock. The outcome command applies the registered masks and writes the endpoint witnesses. A second execution reproduced all nine deterministic files byte for byte. Independent verification covered 1,577,400 served probabilities, 35,822 challenger probabilities, 170,098 candidate losses and every endpoint witness. Native timings and allocation peaks are machine-specific. [Numerical seal](implementation_lock.json) · [Execution receipt](execution_receipt.json) · [Independent verification](verification.json) · [Fresh replay comparison](reproduction.json)

```sh
d=research/growth_coordination_20261120/round_14/evaluation
repeat_dir=$(mktemp -d)
.venv/bin/python -B "$d/execute.py" --output-dir "$repeat_dir"
.venv/bin/python -B "$d/outcomes.py" --directory "$repeat_dir"
for artifact in panels.csv.gz issues.jsonl.gz neighbor_losses.csv.gz bounds_inputs.csv.gz domain.json work.json commission.json results.json bounds_witness.csv.gz
do
    cmp "$d/$artifact" "$repeat_dir/$artifact"
done
.venv/bin/python -B "$d/profile_native.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/base_costs.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```
