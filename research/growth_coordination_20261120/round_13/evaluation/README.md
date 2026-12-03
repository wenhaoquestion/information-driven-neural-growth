# Spokane Street Bridge transfer, 2023–2024

**The original registered test produced no score.** Both City endpoints returned the same edition. The exact-hour validation rejected 2,232 quarter-hour timestamps in the warm period. All 744 affected hours were in May 2022. The source report preserves both responses' digests, the publisher's field definitions, the failure and the observed coverage. [Original outcome](registered_outcome.json) · [Original registration](PROTOCOL.md) · [Source report](source/README.md)

A **supplemental replay**, registered after timestamp inspection and before policy fitting, kept all original issue hours and withheld the hourly labels wherever a sub-hourly row occurred. The amendment retained the threshold of 50 combined passages, the correction rules and the two publication clocks. All nine policies issued every one of the 17,540 intended holdout forecasts. Of those hours, 15,585 had valid outcomes, including 2,474 high-volume hours and 13,111 negatives. The 1,955 missing outcomes all fell in 2024. The clocks simulate monthly releases from one archived City edition. [Supplemental registration](SUPPLEMENTAL_REGISTRATION.md) · [Coverage by period](source/coverage.json)

Under a two-month delay, protected growth saved 91.187 nats against single-slot repair. It saved 148.192 nats in 2023 and lost 57.005 in 2024. Selecting both terms from warm data saved another 85.495 nats against protected growth. Under a one-month delay, protected growth lost 552.648 nats against repair, and the uncorrected seasonal base had the lowest loss of the nine policies. [Results and costs](RESULTS.md)

## Registration and custody

| Stage | Evidence |
|---|---|
| Before either metadata or observation request | [Source lock](source/source_lock.json) and [evaluation lock](protocol_lock.json) |
| Before the first count request | [Four-field mapping and metadata receipt](source/field_mapping.json) |
| Exact-hour validation failed on both hosts | [Acquisition receipt](source/source_receipt.json) and [unscored registered comparison](registered_outcome.json) |
| After timestamp inspection, before processing count values under the new rule | [Source amendment lock](source/amendment_lock.json) and [joint supplemental lock](supplemental_lock.json) |
| Before supplemental model scoring | [Verified source edition](source/implementation_lock.json), [shared numerical contract](../prototype/model_lock.json) and [executable input manifest](implementation_lock.json) |
| Completed native runs | [Execution receipt](execution_receipt.json) and [fresh replay comparison](reproduction.json) |

## Reading the evidence

- The forecast ledger includes issue and target timestamps, nullable settlements, nine original served probabilities, and any fresh challenger probabilities. Issue records identify the due release, warm history, anchor, occupied slot, proposed challenger and terminal review. [Forecast ledger](panels.csv.gz) · [Issue and release ledger](issues.jsonl.gz) · [Scored service by policy and month](service.csv)
- The commissioning receipts give the gain scores used to freeze A, the arrived and pending warm block IDs, residual eligibility, warm residual scores and bank weights. Weights at scored issue time use original full dictionary IDs. [Commissioning receipts](commission.json) · [Ordered dictionary](domain.json) · [Bank weights](bank_weights.csv.gz)
- The scores cover both clocks, each of 24 months, both years and the full holdout. Directional threshold switches distinguish settled labels from actions taken on hours with missing outcomes. The attribution includes unchanged intervals, all acceptances and qualifications after the last issue. [Outcome details](results.json) · [All pairwise contrasts](contrasts.csv) · [Threshold decisions](decisions.csv)
- Costs include the warm archive, distinct work at the cut, ordinary issue/update time, pending storage, search and bank work. Dedicated runs measured allocator peaks across all 14 native clock-policy combinations as well as the standalone costs of three calendar bases. Audit storage is tabulated on disk and after decompression. [Cost table](costs.csv) · [Native counters](work.json) · [Native timing](timing.json) · [Traced allocation](allocations.json) · [Standalone calendar costs](base_costs.json) · [Audit storage](audit_storage.json)

## Reproduction

From the project root, use Python 3.12.14 and NumPy 2.3.5 as in the recorded run. The wrapper restores the sealed input tree and the pinned Spokane edition, checks hashes and takes the project training lock. A fresh run reproduced all seven deterministic outputs byte for byte. Measurements of elapsed time and allocator peaks are machine-specific. [Execution package](execution_files.zip) · [Independent verification](verification.json)

```sh
d=research/growth_coordination_20261120/round_13/evaluation
repeat_dir=$(mktemp -d)
.venv/bin/python -B "$d/execute.py" --output-dir "$repeat_dir"
.venv/bin/python -B "$d/outcomes.py" --directory "$repeat_dir"
for artifact in panels.csv.gz issues.jsonl.gz bank_weights.csv.gz domain.json work.json commission.json results.json
do
    cmp "$d/$artifact" "$repeat_dir/$artifact"
done
.venv/bin/python -B "$d/profile_native.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/base_costs.py" --directory "$repeat_dir"
.venv/bin/python -B "$d/verify.py" --directory "$d"
```
