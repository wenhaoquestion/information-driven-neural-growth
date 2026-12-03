# Can a served pair guide the search for a third feature?

The served-parent minus flat loss difference was **+0.000 nats** with two-month feedback and **+0.000 nats** with one-month feedback. Negative values favor the served-parent search.

**The smaller library saved search work. It did not improve public forecast accuracy.** Both warm searches selected an empty anchor, closing the served-parent library. The flat policy could consider all triples and never nominated one. The two policies issued exactly the seasonal calendar’s probabilities for every target under each clock and consequently selected the same observation shifts.

The evaluation issued 17,516 forecasts per policy under each release clock from January through December 2025, covering both bike directions at the Burke-Gilman Trail counter north of NE 70th Street. Of these, 14,580 had a usable bicycle count, 3,753 reached 25 passages, and 2,936 were missing. North and south share an issue, site and release month. The 2017–24 warm edition was pinned before the new holdout was retrieved. [Registration](PROTOCOL.md) · [Source coverage](source/coverage.json) · [Original issued panels](panels.csv.gz)

## Forecast loss

| Policy | Delayed loss (nats) | Per 1,000 settled | Prompt loss (nats) | Per 1,000 settled |
| --- | --- | --- | --- | --- |
| Served-parent triples | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| All triples | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Shifted-parent triples | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Warm-ranked generator | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| All pairs | 3,937.408 | 270.055 | 3,831.256 | 262.775 |
| Seasonal calendar | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Fixed warm anchor | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Fixed warm pair residual | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Fixed warm child | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Fixed warm triple | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Immediate flat triples | 3,693.428 | 253.322 | 3,688.783 | 253.003 |
| Quarter calendar | 3,735.504 | 256.207 | 3,717.521 | 254.974 |
| Pooled 144-cell calendar | 5,418.274 | 371.624 | 5,388.413 | 369.576 |

On delayed release, the adaptive pair model added 243.980 nats over seasonal. Quarter pooling added 42.077 and the year-round 144-cell calendar added 1,724.846. On prompt release, the adaptive pair model added 142.473 nats over seasonal. Quarter pooling added 28.739 and the year-round 144-cell calendar added 1,699.630. Both original triple searches, the shifted and ranked alternatives, the immediate selector and all fixed warm correction controls matched seasonal on this holdout.

| Clock | Direction | Intended | Settled | Missing | Observed parent − flat | Full lower | Full upper | Different forecasts issued |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Both directions | 17516 | 14580 | 2936 | +0.000 | +0.000 | +0.000 | 0 |
| delayed | North | 8758 | 7290 | 1468 | +0.000 | +0.000 | +0.000 | 0 |
| delayed | South | 8758 | 7290 | 1468 | +0.000 | +0.000 | +0.000 | 0 |
| prompt | Both directions | 17516 | 14580 | 2936 | +0.000 | +0.000 | +0.000 | 0 |
| prompt | North | 8758 | 7290 | 1468 | +0.000 | +0.000 | +0.000 | 0 |
| prompt | South | 8758 | 7290 | 1468 | +0.000 | +0.000 | +0.000 | 0 |

For the delayed clock, the two paths always have equal total loss. For the prompt clock, the two paths always have equal total loss. To form each endpoint we use the same unknown binary outcome for both forecasts and sum each missing target’s smaller or larger loss difference. These bounds condition on the original issued paths. A zero-width interval can identify identical full-panel losses even when neither realized loss is measurable. [All subgroup and primary bounds](bounds.csv) · [Attaining labels](bounds_witness.csv.gz)

| Month | Intended | Valid | Missing | ≥25 | Delayed Δ | Lower | Upper | Prompt Δ | Lower | Upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-01 | 1488 | 1488 | 0 | 97 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-02 | 1344 | 1344 | 0 | 46 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-03 | 1486 | 1120 | 366 | 191 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-04 | 1440 | 706 | 734 | 228 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-05 | 1488 | 1150 | 338 | 417 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-06 | 1440 | 756 | 684 | 382 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-07 | 1488 | 1104 | 384 | 592 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-08 | 1488 | 1488 | 0 | 712 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-09 | 1440 | 1440 | 0 | 598 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-10 | 1488 | 1488 | 0 | 282 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-11 | 1438 | 1438 | 0 | 155 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| 2025-12 | 1488 | 1058 | 430 | 53 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |

Every month supplied settled direction-hours. The exports preserve every denominator, policy, pairing, month and direction, including fully missing strata. An em dash identifies an unavailable realized quantity. [Scores](scores.csv) · [All 78 paired contrasts](contrasts.csv)

All 2,936 missing direction-hours came from 1,468 hours with unusable readings in both bicycle channels. Both pedestrian channels were unavailable throughout the holdout, so the five-channel consistency check could not be applied. The registered rule retained each directly measured bike count, including zero. The longest missing run lasted 145 hours. The 2025 response was retrieved in December 2026. Original publication vintages are unavailable, and the two release clocks are retrospective scenarios. [Source coverage and caveats](source/README.md)

## Limited directional observation shifts

At month start each policy chose the more likely direction for each hour and then the highest-scoring hours, using unrounded probabilities and the preregistered common hash tie order. Monthly capacity was floor(H/10) distinct hours for H intended hours. Each shift covers at most one direction. More covered busy cases favors the first policy. An observed zero in the known-hit subtotal has a different meaning from zero possible hits. [Fixed-budget specification](OUTCOMES_PROTOCOL.md)

| Policy | Delayed shifts | Settled | Known hits | Unknown | Possible hits | Σ issued p | Prompt shifts | Settled | Known hits | Unknown | Possible hits | Σ issued p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Served-parent triples | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| All triples | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Shifted-parent triples | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Warm-ranked generator | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| All pairs | 872 | 736 | 506 | 136 | 506 to 642 | 661.3 | 872 | 738 | 497 | 134 | 497 to 631 | 678.4 |
| Seasonal calendar | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Fixed warm anchor | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Fixed warm pair residual | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Fixed warm child | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Fixed warm triple | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Immediate flat triples | 872 | 732 | 506 | 140 | 506 to 646 | 673.6 | 872 | 732 | 506 | 140 | 506 to 646 | 673.3 |
| Quarter calendar | 872 | 731 | 497 | 141 | 497 to 638 | 669.2 | 872 | 726 | 494 | 146 | 494 to 640 | 667.3 |
| Pooled 144-cell calendar | 872 | 722 | 487 | 150 | 487 to 637 | 653.6 | 872 | 722 | 486 | 150 | 486 to 636 | 653.2 |

The uniform feasible schedule on the delayed clock has 872 expected shifts. Its expected count of busy shifts lies between 186.93 and 333.35, with 146.42 expected shifts on missing targets. Σ issued p in the policy table is a model prediction, separate from observed hits.

The uniform feasible schedule on the prompt clock has 872 expected shifts. Its expected count of busy shifts lies between 186.93 and 333.35, with 146.42 expected shifts on missing targets. Σ issued p in the policy table is a model prediction, separate from observed hits.

| Clock | Compared schedules | Shared | Shared unknown | First only | Second only | Unknown first only | Unknown second only | Known hit Δ | Full lower | Full upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | parent − flat | 872 | 140 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | parent − base | 872 | 140 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | flat − base | 872 | 140 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | parent − flat | 872 | 140 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | parent − base | 872 | 140 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | flat − base | 872 | 140 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The shared parent, flat and seasonal plan covered at least 506 observed busy shifts on each clock. Even the largest possible expected count for a uniform feasible plan was 333.35. The calendars concentrated shifts in busy hours. Adding or searching triple terms produced no additional coverage over seasonal.

On delayed release the adaptive pair plan shared 726 shifts with seasonal, with a known hit difference of +0 and a full paired interval from -34 to +30. On prompt release the adaptive pair plan shared 719 shifts with seasonal, with a known hit difference of -9 and a full paired interval from -41 to +17.

The paired lower bound subtracts unknown shifts exclusive to the comparator from the known hit difference. The upper bound adds the first policy’s exclusive unknown shifts. Shared selections cancel for either outcome. All selected shifts remain frozen when counts are missing. Threshold decisions at 0.20, 0.50 and 0.80 provide a separate unconstrained comparison. Actual staffing costs, changes in rider behavior and intervention outcomes were unavailable. [Every chosen shift](schedule.csv.gz) · [All policy allocations](allocations_by_policy.csv) · [All paired allocation bounds](allocation_contrasts.csv) · [Uniform comparison](uniform_allocation.csv)

| Clock | Threshold | Parent alerts | Settled | Unknown | Known false alarms | Known misses | Issued switches vs flat | On missing | Off missing | Weighted cost Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 0.20 | 8035 | 6580 | 1455 | 2870 | 43 | 0 | 0 | 0 | +0.00 |
| delayed | 0.50 | 4927 | 3970 | 957 | 864 | 647 | 0 | 0 | 0 | +0.00 |
| delayed | 0.80 | 1084 | 910 | 174 | 78 | 2921 | 0 | 0 | 0 | +0.00 |
| prompt | 0.20 | 8027 | 6573 | 1454 | 2863 | 43 | 0 | 0 | 0 | +0.00 |
| prompt | 0.50 | 4918 | 3961 | 957 | 857 | 649 | 0 | 0 | 0 | +0.00 |
| prompt | 0.80 | 1100 | 926 | 174 | 79 | 2906 | 0 | 0 | 0 | +0.00 |

Weighted cost is t times false alarms plus (1−t) times misses. Scheduled or threshold decisions can be compared on every issued hour, while their observed errors require settled counts. [All decisions](decisions.csv) · [Paired switches at all thresholds](action_switches.csv)

## Which interactions were available

Commissioning compares 380 signed pairs against empty, using exponentially weighted arrived warm evidence. A is the term actually served. P is the best nonempty signed pair, even if A is empty. A triple needs one feature each from hour, day type and direction. The flat library contains 69 physical triples and 276 signed candidates plus empty. All adaptive libraries start from the same q+A and rerank their own last four released blocks. An installation needs a fresh nonempty gain of at least ln 10.

On delayed feedback, A was **empty** and P was **11 (hour>=1 × sunday, +0.5)**. Commissioning used 115,740 valid direction-hours from 95 released warm months. Outstanding warm blocks were [95].

The served and shifted generators shared 0 physical triples; served and ranked shared 0. The observed site supplies no ground-truth interaction for checking recovery or retirement.

On prompt feedback, A was **empty** and P was **11 (hour>=1 × sunday, +0.5)**. Commissioning used 115,740 valid direction-hours from 96 released warm months. Outstanding warm blocks were [].

The served and shifted generators shared 0 physical triples; served and ranked shared 0. The observed site supplies no ground-truth interaction for checking recovery or retirement.

| Clock | Policy | Signed IDs incl empty | Functions on 144 cells | On issued cells | On valid cells | Tests | Passed | Passed at end | Effective edits | First residual service | Residual months | Residual direction-hours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | parent | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| delayed | flat | 277 | 277 | 277 | 277 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| delayed | shifted | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| delayed | ranked | 5 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| delayed | pair | 381 | 381 | 381 | 381 | 6 | 2 | 0 | 2 | 2025-03 | 7 | 10270 |
| delayed | immediate | 277 | 277 | 277 | 277 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| delayed | fixed_pair | 381 | 381 | 381 | 381 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| delayed | fixed_child | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| delayed | fixed_flat | 277 | 277 | 277 | 277 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | parent | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | flat | 277 | 277 | 277 | 277 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | shifted | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | ranked | 5 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | pair | 381 | 381 | 381 | 381 | 8 | 4 | 1 | 3 | 2025-02 | 9 | 13052 |
| prompt | immediate | 277 | 277 | 277 | 277 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | fixed_pair | 381 | 381 | 381 | 381 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | fixed_child | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | Never | 0 | 0 |
| prompt | fixed_flat | 277 | 277 | 277 | 277 | 0 | 0 | 0 | 0 | Never | 0 | 0 |

Distinct functions are computed from exact signed residual increments relative to the common q+A. An empty valid support gives every eligible residual the same empty vector. Distinct coefficient IDs can also represent one function on a limited support. [All canonical equivalence classes](alias_groups.json.gz) · [Counts by issued and settled support](alias_counts.csv) · [Warm library and score receipts](commission.json)

| Clock | Policy | First use | Residual IDs | Edit | History gain | Fresh gain | Months to next | Issued to next | Settled to next | New − old to next | New − old to end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | pair | 2025-03 | 0 → 11 | fill | +6.40 | +37.43 | 7 | 10270 | 7764 | +243.98 | +211.41 |
| delayed | pair | 2025-10 | 11 → 0 | delete | +77.55 | +40.39 | 3 | 4414 | 3984 | +32.57 | +32.57 |
| prompt | pair | 2025-02 | 0 → 11 | fill | +44.73 | +37.43 | 5 | 7198 | 5076 | +49.89 | +183.04 |
| prompt | pair | 2025-07 | 11 → 0 | delete | +11.92 | +37.97 | 2 | 2976 | 2592 | -92.23 | -133.15 |
| prompt | pair | 2025-09 | 0 → 118 | fill | +62.96 | +6.27 | 4 | 5854 | 5424 | +92.58 | +92.58 |

The full triple library found no strictly improving nomination in any released four-block window. The ranked generator could reach one physical triple through signed pair 11, yet it also nominated none. All 277 flat functions remained distinguishable on the actual issued and valid supports of every month. The lack of an operational triple change therefore persists even when the empty served parent’s availability constraint is removed.

The following terminal tests passed after the final possible issue and had zero subsequent exposure. Prompt pair tested residual 118 → 154 on 2025-12, gaining 31.817 nats on 1,058 settled targets.

Historical gains use the prior four released blocks. A fresh validation gain uses only original incumbent and nominee probabilities on the test month. Subsequent losses compare the installed residual to its predecessor at the original future q. Positive validation gain favors the nominee, while negative new-minus-old service loss favors the installation. Terminal approvals have zero later service. [Every monthly state and ranking](service.csv) · [Every review and terminal outcome](reviews.csv) · [Every effective edit](edits.csv) · [Global entry catalog](domain.json)

## Search work and operating costs

| Clock | Policy | Warm valid rows reread at cut | Searches | Entries ranked | Valid history rows reread | Nominal entry × rows | Grouped shifted losses | Sign multiplications | Contraction terms | Peak kernel workspace B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | parent | 0 | 12 | 12 | 53576 | 53576 | 0 | 0 | 0 | 343568 |
| delayed | flat | 0 | 12 | 3324 | 53576 | 14840552 | 214304 | 7393488 | 7393488 | 1016838 |
| delayed | shifted | 0 | 12 | 12 | 53576 | 53576 | 0 | 0 | 0 | 343568 |
| delayed | ranked | 0 | 12 | 60 | 53576 | 267880 | 214304 | 107152 | 107152 | 629932 |
| delayed | pair | 0 | 7 | 2667 | 32562 | 12406122 | 130248 | 3093390 | 6186780 | 1166962 |
| delayed | immediate | 0 | 12 | 3324 | 53576 | 14840552 | 214304 | 7393488 | 7393488 | 1016838 |
| delayed | fixed_pair | 115740 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 306648 |
| delayed | fixed_child | 115740 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 306648 |
| delayed | fixed_flat | 115740 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 306648 |
| prompt | parent | 0 | 12 | 12 | 53704 | 53704 | 0 | 0 | 0 | 351248 |
| prompt | flat | 0 | 12 | 3324 | 53704 | 14876008 | 214816 | 7411152 | 7411152 | 1039494 |
| prompt | shifted | 0 | 12 | 12 | 53704 | 53704 | 0 | 0 | 0 | 351248 |
| prompt | ranked | 0 | 12 | 60 | 53704 | 268520 | 214816 | 107408 | 107408 | 644012 |
| prompt | pair | 0 | 12 | 4572 | 53704 | 20461224 | 214816 | 5101880 | 10203760 | 1192946 |
| prompt | immediate | 0 | 12 | 3324 | 53704 | 14876008 | 214816 | 7411152 | 7411152 | 1039494 |
| prompt | fixed_pair | 115740 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 306648 |
| prompt | fixed_child | 115740 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 306648 |
| prompt | fixed_flat | 115740 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 306648 |

On delayed feedback the served-parent and flat arms evaluated 53,576 and 14,840,552 nominal candidate-rows, respectively. They formed 0 and 214,304 shifted row losses using the grouped kernel. The difference in library size and compute can be measured even on deployments lacking settled outcomes.

On prompt feedback the served-parent and flat arms evaluated 53,704 and 14,876,008 nominal candidate-rows, respectively. They formed 0 and 214,816 shifted row losses using the grouped kernel. The difference in library size and compute can be measured even on deployments lacking settled outcomes.

| Clock | Policy | Warm s | First head issue s | Issue µs/direction-hour | Release µs/direction-hour | Peak retained numeric bound B | Full-year schedule ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | parent | 0.208 | 0.0006 | 0.477 | 0.112 | 352,520 | 4.91 |
| delayed | flat | 0.205 | 0.0060 | 3.664 | 0.113 | 354,176 | 5.46 |
| delayed | shifted | 0.214 | 0.0006 | 0.348 | 0.112 | 352,520 | 5.02 |
| delayed | ranked | 0.204 | 0.0012 | 0.838 | 0.111 | 352,552 | 5.06 |
| delayed | pair | 0.214 | 0.0098 | 2.704 | 0.151 | 377,848 | 5.02 |
| delayed | base | 0.013 | 0.0001 | 0.007 | 0.087 | 32,928 | 4.89 |
| delayed | anchor | 0.209 | 0.0002 | 0.056 | 0.119 | 141,656 | 5.00 |
| delayed | fixed_pair | 0.216 | 0.2147 | 12.485 | 0.105 | 5,088,640 | 5.25 |
| delayed | fixed_child | 0.211 | 0.0053 | 0.367 | 0.107 | 5,084,080 | 4.97 |
| delayed | fixed_flat | 0.208 | 0.1761 | 10.109 | 0.108 | 5,087,944 | 4.86 |
| delayed | immediate | 0.199 | 0.0060 | 4.268 | 0.113 | 354,176 | 4.88 |
| delayed | quarter | 0.014 | — | 0.008 | 0.093 | 14,496 | 4.73 |
| delayed | cell144 | 0.007 | — | 0.005 | 0.045 | 5,280 | 4.83 |
| prompt | parent | 0.278 | 0.0008 | 0.343 | 0.132 | 298,952 | 5.11 |
| prompt | flat | 0.247 | 0.0050 | 3.817 | 0.132 | 300,608 | 5.10 |
| prompt | shifted | 0.249 | 0.0007 | 0.393 | 0.245 | 298,952 | 5.01 |
| prompt | ranked | 0.264 | 0.0011 | 0.843 | 0.133 | 298,984 | 5.07 |
| prompt | pair | 0.243 | 0.0054 | 7.407 | 0.167 | 324,232 | 4.84 |
| prompt | base | 0.015 | 0.0001 | 0.009 | 0.109 | 31,440 | 4.98 |
| prompt | anchor | 0.199 | 0.0002 | 0.065 | 0.130 | 88,088 | 4.90 |
| prompt | fixed_pair | 0.227 | 0.2691 | 15.407 | 0.129 | 5,088,640 | 4.75 |
| prompt | fixed_child | 0.253 | 0.0050 | 0.352 | 0.128 | 5,084,080 | 5.11 |
| prompt | fixed_flat | 0.230 | 0.2152 | 12.335 | 0.128 | 5,087,944 | 5.06 |
| prompt | immediate | 0.297 | 0.0044 | 5.791 | 0.132 | 300,608 | 5.03 |
| prompt | quarter | 0.014 | — | 0.008 | 0.088 | 13,008 | 5.00 |
| prompt | cell144 | 0.007 | — | 0.005 | 0.046 | 3,792 | 4.92 |

The delayed parent/flat head-plus-calendar issue costs were 0.477/3.664 µs per direction-hour. Seasonal calendar alone took 0.007 µs. The shared schedule tie-key pass added 8.39 ms across the 12 issues and computed 17,516 SHA-256 digests.

The prompt parent/flat head-plus-calendar issue costs were 0.343/3.817 µs per direction-hour. Seasonal calendar alone took 0.009 µs. The shared schedule tie-key pass added 9.21 ms across the 12 issues and computed 17,516 SHA-256 digests.

Each standalone calendar matched every original warm and scored probability in three timed passes and one separate traced pass. Learning costs add independently measured calendar and native-head medians. The first scored head issue includes any required commissioning and archive reread. Peak retained numeric bounds add the two component maxima. Grouping workspace, Python metadata, transient traced allocations, schedule ranking, source loading and audit storage have separate scopes. Schedule times use three independent ranking passes and exclude label lookup and score preparation. [Every native counter and timing scope](costs.csv) · [Schedule work](schedule_costs.json) · [Calendar benchmark](base_costs.json) · [Head timings](timing.json) · [Traced heads](allocations.json) · [Audit storage](audit_storage.json)

[Review-to-service follow-up](review_service.csv)

[Runs of unchanged states](state_runs.csv)

[Independent public replay](verification.json)

## Reproduction

From this directory, run `python3 outcomes.py --directory .` on the recorded panels, `python3 base_costs.py --directory .` for the standalone calendar timing and `python3 make_report.py` for the tables and this report. The source receipt and model seal identify the editions and executable code. [Source receipt](source/source_receipt.json) · [Model and scoring seal](implementation_lock.json) · [Execution receipt](execution_receipt.json)
