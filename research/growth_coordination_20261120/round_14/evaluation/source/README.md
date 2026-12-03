# Spokane Street Bridge, January through December 2025

The City archive provided valid labels for **8,061 of 8,758 intended hours**. The counter recorded at least 50 passages in 1,292 accepted hours and exactly zero in 1,789. The 697 missing outcomes were concentrated in May and July. None of them met the conditions under which the directional-count bracket can recover a label. Both missing-label sensitivity analyses therefore leave the same 697 outcomes free. [Monthly coverage and reason counts](coverage.json) · [Every target’s allowed labels](brackets_2025.csv.gz)

| Target month | Intended | Settled | ≥50 passages | Valid zero | Conflicting rows | Invalid total |
|---|---:|---:|---:|---:|---:|---:|
| 2025-01 | 744 | 744 | 69 | 59 | 0 | 0 |
| 2025-02 | 672 | 672 | 28 | 144 | 0 | 0 |
| 2025-03 | 743 | 743 | 97 | 36 | 0 | 0 |
| 2025-04 | 720 | 720 | 186 | 18 | 0 | 0 |
| 2025-05 | 744 | 638 | 21 | 590 | 0 | 106 |
| 2025-06 | 720 | 720 | 18 | 665 | 0 | 0 |
| 2025-07 | 744 | 153 | 0 | 153 | 591 | 0 |
| 2025-08 | 744 | 744 | 289 | 15 | 0 | 0 |
| 2025-09 | 720 | 720 | 264 | 8 | 0 | 0 |
| 2025-10 | 744 | 744 | 164 | 11 | 0 | 0 |
| 2025-11 | 719 | 719 | 119 | 37 | 0 | 0 |
| 2025-12 | 744 | 744 | 37 | 53 | 0 | 0 |

The City returned 10,920 records on 8,760 nominal local wall hours. Of 2,160 hours with repeated timestamps, 1,569 extra records exactly matched a record for that hour and were collapsed. For 591 July hours, different values remained. Those hours and 106 May hours with invalid combined totals retained their issued forecasts and received no training or evaluation label. No target hour contained subhourly timestamps. The spring and fall clock changes removed one nonexistent and one ambiguous wall hour. Throughout the ten other target months every intended hour had a valid label. [Four-field capture and City response metadata](source_receipt.json) · [Eligibility rules](PROTOCOL.md)

The longest consecutive run of accepted zero counts lasted **749 hours**, from May 26 at 03:00 through June 26 at 07:00 PDT. Both direction measurements were available at every accepted target hour. East was zero with positive west traffic during 502 hours, and west was zero with positive east traffic during 461 hours. The longest run of missing labels lasted **429 hours**, from July 14 at 03:00 through July 31 at 23:00 PDT. Only 153 July hours settled, with zero observed high-volume events among them. The cause of the prolonged zeros and the traffic in the withheld hours remain unknown. [Directional diagnostics and dated runs](coverage.json) · [City sensor definitions](../../../round_13/evaluation/source/field_mapping.json)

## What the bracket checks

A unique hourly record whose valid combined total disagrees with the sum of two valid directions could still determine a label if both counts sit on the same side of 50. There were **zero** such disagreements in the accepted-or-missing 2025 issue grid. None of the July conflicts has one unique native record, and none of the May invalid totals supplies two valid bracket endpoints. Each missing hour therefore permits either binary label. Keeping a record with an internally consistent count would have required choosing among conflicting records, which the registration excludes. The bracket leaves official acceptance, training and pending validation unchanged. [Per-hour official label, allowed values and reason](brackets_2025.csv.gz) · [Earlier bracket derivation](../../../round_13/checks/missing_bounds.md)

## Source custody and reproducibility

The source was sealed at 08:44:32 UTC on December 1, 2026, and the joint evaluation registration followed at 08:46:31 UTC. The first complete primary response arrived at 08:47:34 UTC. Its header dates the City edition to October 14, 2026 at 16:36:24 UTC. The preserved gzip expands to 422,923 original CSV bytes, SHA-256 `b4f8317ec7dd6df1e5865626d09b573f0f5e589c4d39327f6d7a9aacf9681d41`. The threshold, four source fields, mixed-resolution rule and bracket eligibility were fixed before retrieval. [Source registration](source_lock.json) · [Joint registration](../protocol_lock.json) · [Original City response](spokane_2025.csv.gz) · [City catalogue](https://data.seattle.gov/d/upms-nr8w)

The historical eight-year prefix reproduces the prior amended edition’s sample SHA-256 `ebe1e96dda53a7fa808d3b0e1fe80c23406694b228855e7a9b09c2a0c9cf6fca`. It supplies 70,112 intended warm hours, 66,102 accepted labels and 13,881 high-volume events, with 744 mixed-resolution May 2022 hours withheld. This round registered that treatment from the start. Complete older monthly batches are assumed available under each simulated clock. The archive provides no issue-time publication receipts for 2025. [Earlier source status and amendment](../../../round_13/evaluation/source/README.md)

The calendar-only API `issue_grid.iter_calendar(2017, 2026)` yields aware Seattle timestamps and 37 binary calendar predicates. `iter_stream()` adds the nullable official outcome. The separate post-scoring `iter_brackets()` yields the timestamp, official outcome, allowed binary-label tuple and reason. The independent UTC verifier matched timestamps, every feature, official outcome and allowed set across all 78,870 intended hours, and checked the full 8,758-record target bracket export. The combined issue SHA-256 is `e17e3cdb95fea1761387eb0a6c0d7f8f629ad6624b5639641894df2d7ebf30c5`. [Source code](issue_grid.py) · [Implementation lock](implementation_lock.json) · [Independent verification](source_verification.json)

From the project root, reproduce the receipts with the following commands.

```sh
d=research/growth_coordination_20261120/round_14/evaluation/source
.venv/bin/python -I -B "$d/issue_grid.py" --write-brackets "$d/brackets_2025.csv.gz"
.venv/bin/python -I -B "$d/verify_source.py"
```
