# Fremont Bridge hourly forecasts from monthly releases

**The city portal publishes reviewed counts monthly.** SDOT describes monthly uploads after staff review. The Fremont catalogue defines Date as the detection hour and gives two sidewalk counts and a combined hourly total. It supplies no guaranteed release day or first-publication timestamp per row. [SDOT counter programme](https://www.seattle.gov/transportation/projects-and-programs/programs/bike-program/bike-counters) · [City catalogue](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) · [Saved official metadata](../../round_09/evaluation/new_source/catalog.json)

Round nine's 2017–2020 edition was first retrieved on 2026-11-21 at 08:15:23 UTC. Its dataset-wide HTTP Last-Modified was 2026-10-14. The adapter recovered a valid preceding-hour count for 17,538 of 17,540 scored 2019–2020 hours. The replay learned from each label immediately. Those 17,538 rows establish retrospective coverage. The receipt documents availability of that edition in 2026. [Receipt](../../round_09/evaluation/new_source/source_receipt.json) · [Coverage](../../round_09/evaluation/new_source/coverage.json) · [Adapter](../../round_09/evaluation/new_source/source.py) · [Replay](../../round_09/evaluation/run.py)

For target hour t, Y(t) = 1{combined recorded passages ≥100}. At issue time s, condition on the calendar and editions received by s. A previous-hour lag requires a valid published count for the interval beginning 3,600 elapsed seconds before t. A model update requires the corresponding released label.

| Quantity | Available at issue |
|---|---|
| Calendar | All 37 hour, month and day-type predicates; five of eight FTRL tags including the bias. DST-ineligible wall hours can be excluded in advance. |
| Lag | Seven threshold bits, the verified missing flag, three lag-dependent FTRL tags and derived routes/products require the predecessor's edition. Until receipt, only its **unavailability at issue** is known. Later missing or invalid rows have a different meaning. |
| Feedback | Model weights, evidence and admissions can reflect labels received by s. A monthly panel shares one information cutoff. Preserve its original features when outcomes arrive. |

[Feature encoding](../../../continuation_20261120/application/features.py) · [FTRL tags](../../../continuation_20261120/application/benchmark.py)

**Same-target test.** Seal all next-month probabilities by noon Seattle time on the final day of the preceding month. Each baseline cell is local hour × weekday/Saturday/Sunday. From already received labels, let N count valid observations in that cell and S count events. Issue (S+½)/(N+1). Every target's preceding hour ends after this cutoff. A candidate evaluated against the table must therefore use the same lag-unavailable training and issuance regime. Score both on identical hours under the original target and DST/quality rules. Predeclare a timeout, for example 90 days after month end, and settle each hour on its first valid received label before that deadline. Report summed candidate-minus-table log loss, paired count, pending/unsettled hours and missed issues. A negative difference favors the candidate. [Target and quality rules](../../round_09/evaluation/new_source/PROTOCOL.md)

**As-of evidence.** Retain immutable UTC receipt and issue times, source queries and version hashes, latest included event time, local timezone/cutoff, intended hour IDs and probabilities, code/config hashes, and an issue digest. Preserve later revisions separately from first settlements. Record missed issues without backfilling. A historical assumed-delay replay is a simulation. Demonstrating actual historical availability requires contemporaneous editions or release evidence at each issue.

This pre-acquisition audit used official metadata and the existing 2017–2020 artifacts. It accessed no 2021–2022 observations and ran no forecasting models.
