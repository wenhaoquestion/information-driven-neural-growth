# Independent field check of three-cell eligibility

**The Broadway primary is an exact tie.** Under delayed feedback the original four-cell and domain-aware direct policies each incurred **197.048263 nats** on 4,150 valid withheld northbound readings. They issued the same A probability on every one of the 17,516 scored hours. Both therefore have identical loss for either outcome of the single missing audit hour, giving a sharp full-audit difference of **[0, 0] nats**. Both policies kept the neutral global correction throughout the 24 months. Prompt feedback also produced identical forecasts. [Verified forecasts, review dispositions and scores](primary_field.json)

| Site and feedback delay | Valid audit A | Original direct minus domain-aware | Fixed band minus domain-aware | Global minus domain-aware | Bare bank minus domain-aware | Quarter minus domain-aware | Lowest-loss arm |
|---|---:|---:|---:|---:|---:|---:|---|
| Broadway, 2 months | 4,150 | 0.000 | +28.382 | 0.000 | 0.000 | −9.457 | Prior guarded / unguarded trees |
| Broadway, 1 month | 4,150 | 0.000 | +14.816 | 0.000 | 0.000 | −0.342 | Prior guarded / unguarded trees |
| Fremont transfer, 2 months | 4,775 | 0.000 | +402.494 | −111.574 | −100.314 | −233.203 | Quarter calendar |
| Fremont transfer, 1 month | 4,775 | +20.024 | +269.331 | 0.000 | −23.047 | +7.611 | Bare bank |

All entries are observed natural-log gains, with positive values favoring the domain-aware direct learner. Broadway’s 173 masked dates supplied 4,151 intended hours, **87 busy**, **4,063 quiet** and **one unavailable**. The 1,009 explicit zeros are included among quiet readings. At 09:00 local time on January 3, 2017, the original total and both direction fields were blank. No count was imputed. Fremont reused the Round 23 date mask and raw source with 2,574 busy and 2,201 quiet audit readings. Its three unmeasured scored hours were outside the audit dates. [Broadway source receipt](../evaluation/source/broadway/source_receipt.json) · [Fremont source receipt](../evaluation/source/fremont/source_receipt.json)

On prompt Fremont the domain-aware direct learner remained global throughout, while the original direct learner served hour≥7 × weekday for 16 issues. Their forecasts differed on 10,230 intended hours. The domain-aware advantage comprised 17.874 nats on quiet hours and 2.150 on busy hours. On delayed Fremont both methods served the same four-cell hour≥19 × weekday correction for the final 19 issues. Across these four site–clock paths **the domain-aware direct learner never served a three-cell correction**. The prompt transfer gain shows an effect of changed candidate selection without deploying the expanded type of partition. [Served features and offsets by issue](primary_field.json)

| Site and feedback delay | Scheduled hours | Busy hits, domain-aware | Original direct | Fixed band | Global | Bare bank | Quarter |
|---|---:|---:|---:|---:|---:|---:|---:|
| Broadway, 2 months | 1,744 | 380 | 380 | 380 | 380 | 380 | 381 |
| Broadway, 1 month | 1,744 | 380 | 380 | 381 | 380 | 380 | 381 |
| Fremont, 2 months | 1,746 | 1,687 | 1,687 | 1,672 | 1,703 | 1,703 | 1,704 |
| Fremont, 1 month | 1,746 | 1,707 | 1,692 | 1,692 | 1,707 | 1,707 | 1,705 |

Each monthly A schedule chooses the top floor(H/10) of all H intended hours, before joining measurements. These hit counts describe potentially observable counter events. Both Broadway direct plans captured 84 of the 87 measured audit-date busy events on either clock. [Full and audit-date schedule details](primary_field.json)

The independent reader checked raw tokens, duplicate and clock rules, named A and B channels, count reconciliation, resource-specific date hashes and released labels against every published source row. For all 192 clock–site–issue panels (warm and scored) it verified the original probability digests and release masks. It reconstructed the two direct learners’ forecasts from their own frozen leaf indices and the common bank, checked closure decisions and first service, and matched the inherited Fremont paths to R23/R24. It repriced all 17 direct comparisons by class, including sharp missing-label bounds, and checked the original ranked A assignments against the published schedules. It performed zero fits. [Reproducible reader](primary_field.py) · [Broadway outcomes](../evaluation/broadway/results.json) · [Fremont outcomes](../evaluation/fremont/results.json)
