# Where the Elliott Bay tree gained joint score

**With two-month feedback, the growing tree saved 39.858 nats of joint log loss over the refitted root on observed pairs.** It gained 62.418 nats on north-only hours and lost 22.559 on south-only hours. The same forecasts increased the average binary busy-direction loss by 36.071 nats. Reconstructing the registered primary assignments from each original monthly issue gives 383 identified exclusive hits for growth and 379 for the root. Of 2,618 assignments per arm, 583 per arm had unresolved outcomes. One-month feedback gave 387 versus 360 identified hits, with 581 unresolved per arm. The original assignment files agree down to the ordered direction and timestamp. [Original forecasts](../evaluation/panels.csv.gz) · [Original assignments](../evaluation/schedule.csv.gz)

## Evidence available for the direction score

Of **26,298** intended hours, **17,882** had complete pairs. They comprised 6,712 both quiet, 8,507 both busy, 2,494 north only and 169 south only. Thus 2,663 hours identified a discordant direction. A further 5,638 hours supplied only the north label, four only the south label, and 2,774 neither. The full-grid count of discordances can range from 2,663 to 11,079 under compatible completions. Nine months supplied zero observed discordances. Five of those had no complete pairs, three had some complete pairs alongside missing labels, and only one was fully observed with zero discordance. Terminal releases first revealed 99 of the discordances on the delayed clock and 57 on the prompt clock. They are included in the scores. [Original issue and release receipts](../evaluation/issues.jsonl.gz)

The following gains equal root loss minus growing-tree loss on the same observed pairs. Both the four-state joint and conditional direction score give the joint-gain columns. The averaged marginal score uses the two binary busy indicators on those same complete pairs.

| Year | Intended | Complete | North only / south only | Joint gain, delayed | Joint gain, prompt | Marginal gain, delayed | Marginal gain, prompt |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023 | 8,758 | 3,203 | 2,014 / 5 | 0.000 | 0.000 | 0.000 | 0.000 |
| 2024 | 8,782 | 5,942 | 180 / 60 | +45.147 | +26.155 | +5.361 | +3.383 |
| 2025 | 8,758 | 8,737 | 300 / 104 | −5.289 | +17.555 | −41.432 | −19.971 |
| All | 26,298 | 17,882 | 2,494 / 169 | **+39.858** | **+43.710** | **−36.071** | **−16.588** |

| Gain denominator | Two-month feedback | One-month feedback |
|---|---:|---:|
| Per complete pair | +0.002229 | +0.002444 |
| Per observed discordant pair | +0.014967 | +0.016414 |
| Observed gain per intended hour | +0.001516 | +0.001662 |

The last row divides the observed total by all intended hours. Incomplete pairs contributed no measured joint loss. The two heads' four-state probabilities differed by more than $10^{-12}$ in at least one cell on 10,965 delayed hours and 12,429 prompt hours. Of these, 551 and 599 respectively had an observed discordant outcome and could distinguish the conditional scores. Both clocks used the same observed labels at this site.

## What the common aggregate forecast could explain

For a complete pair, score the aggregate outcome as both quiet, both busy or discordant, using $q_{00},q_{11},d=q_{10}+q_{01}$. Add $-\log(q_{10}/d)$ on a north-only outcome or $-\log(q_{01}/d)$ on a south-only outcome. This equals the four-state joint loss. The checker verifies the decomposition row by row for all 13 arms, with maximum error $8.89\times10^{-16}$ nat rounded upward. The ten common-base arms, including the stump bank, preserved the three aggregate probabilities on all intended hours to within $1.67\times10^{-16}$. Thus every measured joint gain of growth over root came from the conditional direction. [Registered forecast design](../BRIEF.md)

| Original arm | Aggregate loss, delayed | Direction loss, delayed | Aggregate loss, prompt | Direction loss, prompt |
|---|---:|---:|---:|---:|
| Growing conditional tree | 17,913.764 | 701.089 | 16,746.488 | 581.156 |
| Refit root | 17,913.764 | 740.947 | 16,746.488 | 624.866 |
| Fixed warm tree | 17,913.764 | 978.752 | 16,746.488 | 688.774 |
| Conditional stump bank | 17,913.764 | 672.296 | 16,746.488 | 549.659 |
| Unedited quarter table | 17,913.764 | 1,386.690 | 16,746.488 | 1,140.323 |
| Product of its marginals | 20,708.124 | 1,344.215 | 19,590.539 | 1,219.361 |
| Pooled joint calendar | 16,993.098 | 1,094.210 | 16,466.506 | 965.940 |

The stump bank saved another 28.792 delayed and 31.497 prompt nats over growth within the same aggregate forecast. The pooled calendar improved delayed aggregate loss by 920.666 nats over growth, lost 393.122 on direction and saved 527.544 overall. On the eventual complete subset the common base assigned a total discordance probability of 1,440.143 delayed and 1,465.174 prompt, against 2,663 observed discordances. This comparison conditions on eventual availability. The missing hours preclude translating that discrepancy directly into a full-grid calibration estimate.

## Cost of the issued comparison

Pairs of entries below give two-month / one-month feedback. Candidate counts distinguish warm commissioning from searches during scored service. Timing is the median of three archived standalone calendar-plus-head runs, in microseconds per intended scored hour. Issue includes commissioning at the first scored month. Release includes terminal drainage. Schedule sorting is priced separately.

| Head | Candidates at commissioning | Candidates ranked during scored service | Issue µs/hour | Release µs/hour |
|---|---:|---:|---:|---:|
| Growing conditional tree | 11 / 11 | 26,272 / 27,415 | 0.617 / 0.587 | 0.201 / 0.202 |
| Refit root | 11 / 11 | 308 / 308 | 0.589 / 0.601 | 0.143 / 0.154 |
| Fixed warm tree | 8,000 / 8,726 | 0 / 0 | 0.336 / 0.336 | 0.100 / 0.097 |
| Conditional stump bank | 0 / 0 | 0 / 0 | 0.436 / 0.449 | 0.246 / 0.243 |

Growth searched 13 / 16 times, the root 28 / 28 times. The two heads reached the same lifetime peak for tracked native state arrays, 2,627,352 / 2,628,840 bytes, including warm history. The bank maintained 2,871 fixed functions and issued 75,501,558 dense-equivalent expert–hour predictions per clock through 7,521,228 grouped projection cells. Its peak tracked state arrays used 201,144 / 157,992 bytes, separate from Python catalog memory and temporary arrays. [Original work counters](../evaluation/work.json) · [Standalone timing and allocation receipt](../evaluation/standalone_costs.json)

The read-only checker verifies the execution hashes, every monthly release denominator, and every primary assignment against the saved schedule. [Numerical receipt](../evaluation/execution_receipt.json) · [Independent checker](check_public.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_19/theory/check_public.py
~~~
