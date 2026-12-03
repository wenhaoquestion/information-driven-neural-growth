# Which westbound splits paid for their extra branch?

On the primary two-month clock with permanent east outage, west-only support let the grower install **three splits that the legacy support rule excluded**. Every one lost to the best fitted unsplit parent in its first month of service. The first lost 7.720 nats, the second 1.213 and the third 0.241. On 7,774 independently withheld west readings the A-support tree cost **10.313 more nats than legacy**. It gained 0.697 on 142 busy hours and lost 11.010 on 7,632 quiet hours. It cost 43.540 more nats than the refittable root and 71.444 more than the fixed stump bank on those same withheld readings. [Split–parent comparisons on learner feedback](split_parent.csv) · [Held-out west score comparisons](west_gains.csv)

A-support requires at least one released west reading on each side of a candidate split. Legacy requires one released pair with different busy directions on each side. Both rank and confirm using every available west reading. The root, bank and both growers start from the direct west calendar, which also updates from all released west readings. The cases used to compare a nominee with its matched parent in this report are exactly those available to the learner at the original release. The separate held-out score evaluates the 361 prespecified audit dates. [Registered definitions](PROTOCOL.md) · [Source and coverage](source/README.md)

## Every installed A-support split with east permanently suppressed

A positive gain reduces Bernoulli loss on west. The parent retains all other leaves and selects the best of the eleven offsets for the candidate's unsplit leaf. The audit independently refit those eleven alternatives on the same original issue-specific marginals and historical releases. The gate requires at least ln(10) nats relative to the serving incumbent. An installed split can clear this gate even if its fitted unsplit parent would score better. [Chronological nominations and gates](review_service.csv) · [Exact first-service predictions](split_service.csv.gz)

| Clock | Nominated → first service | Also eligible under legacy? | Known west below / above predicate on original leaf | History gain vs parent | Confirmation vs incumbent | Confirmation vs parent | First service vs parent | Known west in first service |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Delayed | Jan → May 2018 | Yes | 975 / 1,952 | 8.482 | 2.896 | 2.896 | +4.530 | 528 |
| Delayed | Jul → Sep 2018 | No | 352 / 1,088 | 3.956 | 16.470 | 4.775 | −7.720 | 528 |
| Delayed | Jan → Apr 2019 | No | 616 / 792 | 6.859 | 3.758 | −1.761 | −1.213 | 504 |
| Delayed | Nov 2020 → Jan 2021 | No | 1,824 / 288 | 10.465 | 9.641 | −0.324 | −0.241 | 528 |
| Prompt | Jan → Feb 2018 | Yes | 975 / 1,952 | 3.718 | 4.975 | 0.606 | +0.414 | 480 |
| Prompt | Feb → Mar 2018 | Yes | 528 / 1,376 | 2.871 | 2.517 | 0.007 | +2.271 | 695 |
| Prompt | Dec 2018 → Feb 2019 | No | 616 / 792 | 6.530 | 3.730 | −2.062 | −0.842 | 504 |

The July 2018 nomination is the clearest reversal. The extra weekday branch inside the hours from 08:00 gained 4.775 nats beyond its refitted parent during confirmation. In its first service month the branch lost 7.859 nats on quiet feedback and gained 0.140 on busy feedback. Over the two months before the next edit it still gained 26.729 nats against retaining its *previously served* tree. The January 2019 nomination also appeared useful against the incumbent through its two-month run, gaining 16.251 nats, while failing the first-month parent comparison. The November 2020 nomination lost to both comparisons in later service, including 16.009 nats against retaining the incumbent over six months. Every A-only opening in the table had zero complete discordances in both proposed children on its training history. [Class-specific parent scores](split_parent.csv) · [Loss through the next edit](review_service.csv) · [Served tree encodings and durations](state_runs.csv)

## What changed across clocks and telemetry

With permanent outage, the delayed legacy tree installed the January 2018 split and subsequently six leaf refits and one merge. Its eight multi-leaf months compare with 34 for A-support, of which 31 months assigned different offsets to different calendar cells. On the prompt clock the legacy tree installed the two warm-supported early splits and persisted with multiple leaves for 11 months. A-support served multiple distinct offsets for 47 months. Its extra December 2018 proposal lost to its refitted parent at confirmation and on first service. Nevertheless its aggregate held-out advantage over legacy was +3.054 nats on the prompt clock. That gain combined +13.320 quiet and −10.265 busy nats. The stump bank still beat A-support by 14.520 nats. [Original tree runs](state_runs.csv) · [Held-out class-specific totals](west_gains.csv)

| Feedback | Clock | A-support reviews / installed edits | Legacy reviews / installed edits | A-support split / refit / merge installs | Legacy split / refit / merge installs |
|---|---|---:|---:|---:|---:|
| Permanent outage | Delayed | 14 / 9 | 12 / 8 | 4 / 1 / 4 | 1 / 6 / 1 |
| Permanent outage | Prompt | 21 / 6 | 18 / 10 | 3 / 1 / 2 | 2 / 6 / 2 |
| Natural east | Delayed | 14 / 9 | 14 / 9 | 4 / 1 / 4 | 4 / 1 / 4 |
| Natural east | Prompt | 21 / 6 | 21 / 6 | 3 / 1 / 2 | 3 / 1 / 2 |

Natural east feedback restored 466 discordant scored training pairs and produced the same A-support and legacy served paths on each clock. Their withheld west loss difference was exactly zero. On the two-month clock they both searched histories in which only 143 of A-support's 602 eligible predicate/leaf locations met the old rule, yet the smaller search selected the same edits. On the one-month clock the corresponding counts were 133 of 460. Changing the support set can leave the chosen tree unchanged. With permanent east outage, the last free A-support ranking with any legacy-eligible split was May 2018 on the delayed clock and March 2018 on prompt. This dates the searches that actually occurred; a pending confirmation prevents a fresh search. [All 674 original rankings and their support](fit_support.csv)

Delayed feedback provided 46 scored releases that could change a later issue, prompt feedback 47. Across the four gated policies, permanent delayed retired 43 already-issued monthly panels after their reviews closed. Natural delayed retired 42, and the prompt clocks retired none. Their archived scores had zero weight in the decision. Both delayed fixed-topology policies finished with a censored refit review. The last five months of 2021 had no valid west readings. Every issue remained in service and unavailable labels supplied zero measured evidence. [Original prospective stages](stage_service.csv) · [Zero-exposure decisions and service intervals](review_service.csv) · [Monthly availability](source/coverage.json)

## Cost of searching the larger eligible set

The permanent delayed grower evaluated 73,366 candidate representations across scored rankings, against 4,308 for legacy. The score-grid arithmetic reuses rows within each leaf. Candidate-by-row equivalents count the conceptual comparison workload. The reported trace and native timers retain the actual grouped work. These costs include unsuccessful searches. [Native accounting](work.json) · [Standalone per-arm timings](standalone_costs.json)

| Permanent delayed arm | Ranked candidates | Candidate × row equivalents | Split-support predicate × rows | Bank expert × scored rows | Peak numeric head state, bytes | Peak grouped workspace, bytes | Scored issue µs/hour, with cut | Scored release µs/hour |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A-support | 73,366 | 156,207,211 | 1,076,240 | 0 | 2,439,402 | 7,582,510 | 1.891 | 0.233 |
| Legacy | 4,308 | 11,833,452 | 7,321 | 0 | 2,439,402 | 7,582,510 | 1.546 | 0.227 |
| Root | 396 | 854,370 | 0 | 0 | 2,439,402 | 7,582,510 | 1.415 | 0.192 |
| Fixed stump bank | 0 | 0 | 0 | 67,787,181 | 272,568 | 315,440 | 0.612 | 0.487 |

The native search counters cover the scored phase. State and workspace are separate lifetime high-water measurements. The standalone median post-cut issue times, with commissioning excluded, were 1.233, 1.221, 1.100 and 0.613 µs/hour respectively. On this archive the extra candidate work was real; actual wall time also reflected commissioning, shared within-leaf arithmetic and the cost of the separately priced calendar. [Standalone commissioning, timing and allocation measurements](standalone_costs.json)

The audit reconstructed west forecasts from the explicit direct-A vector, verified the known-west versus complete-discordant eligibility of every candidate location, and checked feedback loss by class. Successive fixed-tree comparisons through the final issue sum to the full loss difference from retaining the commissioned tree. That identity held for every deterministic arm for total A loss, quiet loss, busy loss and complete-pair A loss. The five underlying ledger hashes and the two supplied feedback hashes matched the issuance receipts. The resulting files contain 373 reviews and immediate edits, 576 prospective stages, 265 served-tree runs and 115 split–parent comparisons including rejected proposals and warm or immediate alternatives. [Separate service-analysis seal](service_analysis_lock.json) · [Execution receipt](execution_receipt.json) · [Verified output hashes](mechanism.json)
