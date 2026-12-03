# Did the proposed branch improve on its own refitted parent?

Across the four-year public target, 7,774 westbound readings were measured on audit dates and permanently withheld under both feedback scenarios. Of those, 142 were busy and 7,632 were quiet. Each row below covers only the confirmation panels originally consumed for proposed splits on that arm’s own history. Positive shape gain means the split had lower binary log loss than the best unsplit parent refit on that same training history. Positive refit gain means that parent had lower loss than the actual incumbent. [Registered diagnostic](heldout_parent_protocol.md) · [Per-proposal, class and month results](heldout_parent_public.json)

On the primary permanent-outage, delayed-feedback path, the split proposals gained **15.172 nats** against their incumbents on the withheld confirmation readings. Recalibrating the unsplit parents supplied **16.513 nats**; replacing those parents with the proposed branches cost **1.341 nats**. Four proposals installed. The split beat its fitted parent by 3.999 nats on those installations’ confirmation panels and lost 5.995 nats on their first actual service. Three of the four installations were newly eligible. Across the six newly eligible proposals, shape gained 1.113 nats on confirmation and lost 3.185 on first service, while recalibration gained 12.922 on confirmation. On the 68 high readings, the branches gained 5.786 nats over their parents; on the 2,090 low readings, they lost 7.127. The calculation covers the original selected review panels. [Matched confirmations, closures and first-service panels](heldout_parent_public.json)

| East feedback | Clock | Arm | Splits proposed / installed | Used panels | Withheld high / low | Branch shape, nats | Parent refit, nats | Total, nats | Shape positive / tied / negative reviews |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Permanent | Delayed | a support | 8 / 4 | 14 | 68 / 2090 | -1.341 | +16.513 | +15.172 | 3 / 0 / 5 |
| Permanent | Delayed | legacy | 2 / 1 | 4 | 27 / 525 | -2.455 | +3.591 | +1.136 | 1 / 0 / 1 |
| Permanent | Prompt | a support | 8 / 3 | 13 | 8 / 2319 | -5.447 | -5.584 | -11.030 | 1 / 0 / 7 |
| Permanent | Prompt | legacy | 2 / 2 | 2 | 5 / 283 | -0.477 | +3.181 | +2.703 | 1 / 0 / 1 |
| Natural | Delayed | a support | 8 / 4 | 14 | 68 / 2090 | -1.341 | +16.513 | +15.172 | 3 / 0 / 5 |
| Natural | Delayed | legacy | 8 / 4 | 14 | 68 / 2090 | -1.341 | +16.513 | +15.172 | 3 / 0 / 5 |
| Natural | Prompt | a support | 8 / 3 | 13 | 8 / 2319 | -5.447 | -5.584 | -11.030 | 1 / 0 / 7 |
| Natural | Prompt | legacy | 7 / 3 | 11 | 8 / 1911 | -5.297 | -4.342 | -9.639 | 1 / 0 / 6 |

## First actual use after installation

| East feedback | Clock | Arm | First-use panels | Withheld high / low | Branch shape, nats | High / low contribution | Positive / tied / negative installations |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Permanent | Delayed | a support | 4 | 28 / 812 | -5.995 | -3.835 / -2.161 | 1 / 0 / 3 |
| Permanent | Delayed | legacy | 1 | 22 / 194 | -2.811 | -4.368 / +1.557 | 0 / 0 / 1 |
| Permanent | Prompt | a support | 3 | 3 / 405 | +0.134 | +0.000 / +0.134 | 2 / 0 / 1 |
| Permanent | Prompt | legacy | 2 | 3 / 237 | +0.414 | +0.000 / +0.414 | 2 / 0 / 0 |
| Natural | Delayed | a support | 4 | 28 / 812 | -5.995 | -3.835 / -2.161 | 1 / 0 / 3 |
| Natural | Delayed | legacy | 4 | 28 / 812 | -5.995 | -3.835 / -2.161 | 1 / 0 / 3 |
| Natural | Prompt | a support | 3 | 3 / 405 | +0.134 | +0.000 / +0.134 | 2 / 0 / 1 |
| Natural | Prompt | legacy | 3 | 3 / 405 | +0.134 | +0.000 / +0.134 | 2 / 0 / 1 |

The first-service ledger contains the installed split and its frozen unsplit parent. The archive contains 51 scored split proposals across the eight arm/scenario/clock paths, 85 consumed confirmation panels and 24 first-service panels. None of these split reviews closed at terminal. A rejected proposal has no first-service panel. An upper crossing released at terminal also has zero future service. Rejected and terminal proposals remain in the confirmation denominator. A review with no valid held-out west reading contributes no observed sign. Stage counts include each original panel once within its review; a first service of one split may overlap confirmation of another. [Original reviews and closures](../evaluation/issues.jsonl.gz) · [First-service forecasts](../evaluation/split_service.csv.gz)

## What the observed-west support rule made available

For each scored ranking, the checker uses the registered calendar predicates and the actual learner tape. It counts released west observations and complete discordant pairs in both children of the actual proposed leaf. A proposal is newly eligible when both children have west support but at least one child has no complete discordant pair. The search counts below include original free issues whose winning edit was a refit, merge or retention. One extra legal split location admits 121 ordered pairs of child offsets. These are candidate opportunities across the original history; they do not require each candidate to be scored independently at every hour. [All search totals and original per-child counts](heldout_parent_public.json)

| East feedback | Clock | A-support searches | Extra candidate offset pairs | Newly eligible proposals / installed | Newly eligible shape on confirmation / first use, nats | Other proposed splits |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Permanent | Delayed | 22 | 68,970 | 6 / 3 | +1.113 / -3.185 | 2 |
| Permanent | Prompt | 22 | 49,731 | 6 / 1 | -4.969 / -0.281 | 2 |
| Natural | Delayed | 22 | 55,539 | 0 / 0 | — / — | 8 |
| Natural | Prompt | 22 | 39,567 | 1 / 0 | -0.150 / — | 7 |

Under permanent east outage, December 2017 supplied the last complete discordance (origin 47). Its last eligible history expired before June 2018 issuance on the delayed clock, May on prompt (global issues 53 and 52). With natural telemetry, November 2020 supplied the last such release (origin 82); it expired before May 2021 on delayed and April 2021 on prompt (88 and 87). The JSON explicitly partitions each original path before and after that expiry, records all actually consumed and discarded shadow counts, and retains distinct installation and rejection totals. [Assessment and learner tape coverage](../evaluation/source/coverage.json) · [Results by support and expiry](heldout_parent_public.json)

The audit verified source and original forecast archive hashes, the served west probability commitment on every consumed confirmation and first-service panel, original release order and closure, and feedback gains on the visible west readings. On the held-out hours, all compared projections shared the same east conditional given west. Their relative joint log scores on those hours consequently equal the west binary contrasts for either possible east completion. The predictions were issued before assessment. The result identifies relative scoring of these issued alternatives only on the cases measured. [Implementation](heldout_parent_public.py) · [Independent joint-ratio fixture](heldout_parent_public.fixture.json) · [Original confirmation forecasts](../evaluation/shadows.csv.gz)
