# Can one replaceable calendar correction improve Seattle’s monthly forecasts?

With a two-month release delay, replaceable lost 12.974 nats against permanent over 8,758 settled hours in 2025 (+1.481 nats per 1,000). On the one-month prompt clock, it saved 24.723 nats. The lowest-loss policy was best warm entry, fixed under delayed release (2,164.169 nats) and highest past score under prompt release (2,153.815 nats). [Registration](PROTOCOL.md) · [Complete scores](results.json)

Keeping the warm-selected entry throughout 2025 saved 104.756 nats against replaceable on the primary clock and required no further candidate-score updates. With earlier feedback, immediately following the highest historical score saved 62.911 nats against replaceable. The prompt improvement over permanent therefore did not carry over to either of these stronger controls.

Each clock issued 8,758 local hourly forecasts. The Fremont Bridge counter recorded 3,736 hours with at least 100 combined passages and 5,022 below that threshold. 0 issued hours had unavailable or invalid outcomes. The calendar omitted the nonexistent spring hour and the repeated autumn wall hour before forecasting. All eight policies used the same hours under both clocks. [Source and eligibility](source/PROTOCOL.md) · [Issued probabilities](panels.csv.gz)

Both clocks started in January 2017 with probability ½ for all three calendar bases. Each calendar month was issued in full before any of its outcomes arrived. For the January 2025 issue, prompt used observations through December 2024 and delayed through November 2024. Publication delays are assumptions in a retrospective replay. The event labels supply no ground truth about the correct interaction.

## Loss by policy and month

The differences below are replaceable minus the named policy. Negative nats favor replaceable. Each clock supplies all six correction policies the same seasonal base. The last two rows change only the calendar baseline.

| Policy | Delayed loss | Per 1,000 | Delayed difference | Prompt loss | Per 1,000 | Prompt difference |
| --- | --- | --- | --- | --- | --- | --- |
| Replaceable correction | 2,268.925 | 259.069 | +0.000 | 2,216.726 | 253.109 | +0.000 |
| Permanent correction | 2,255.951 | 257.587 | +12.974 | 2,241.449 | 255.932 | -24.723 |
| Uncorrected seasonal | 2,276.934 | 259.983 | -8.009 | 2,272.768 | 259.508 | -56.043 |
| Best warm entry, fixed | 2,164.169 | 247.108 | +104.756 | 2,160.409 | 246.678 | +56.317 |
| Highest past score | 2,245.138 | 256.353 | +23.787 | 2,153.815 | 245.925 | +62.911 |
| Full fixed bank | 2,275.010 | 259.764 | -6.085 | 2,268.378 | 259.006 | -51.653 |
| Quarter-smoothed calendar | 2,340.512 | 267.243 | -71.587 | 2,322.384 | 265.173 | -105.659 |
| 72-cell calendar | 3,088.456 | 352.644 | -819.531 | 3,066.892 | 350.182 | -850.166 |

The seasonal base pools 32 pseudo-observations from its hour-by-day-type cell into the corresponding calendar-month cell. The quarter control uses the same shrinkage with four seasons, and the 72-cell control uses only hour and day type. The fixed bank mixes all 1,421 candidates, including the empty correction. One-slot policies keep their issued entry fixed throughout a month. [Mathematical and release contract](../prototype/API.md)

| 2025 month | Valid | Missing | Delayed replaceable | Δ permanent | Δ seasonal | Prompt replaceable | Δ permanent | Δ seasonal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-01 | 744 | 0 | 187.534 | +0.000 | +0.000 | 187.426 | +0.000 | +0.000 |
| 2025-02 | 672 | 0 | 179.421 | +0.000 | +0.000 | 179.245 | +0.000 | +0.000 |
| 2025-03 | 743 | 0 | 191.336 | +0.000 | +0.000 | 191.252 | +0.000 | +0.000 |
| 2025-04 | 720 | 0 | 222.838 | +0.000 | +0.000 | 214.555 | +0.000 | -8.348 |
| 2025-05 | 744 | 0 | 191.087 | +0.000 | +0.000 | 186.434 | +0.000 | -4.487 |
| 2025-06 | 720 | 0 | 160.494 | +0.000 | +0.000 | 123.876 | -38.715 | -36.224 |
| 2025-07 | 744 | 0 | 144.042 | +0.000 | +4.693 | 126.399 | -17.214 | -12.551 |
| 2025-08 | 744 | 0 | 177.499 | +0.000 | +4.486 | 142.062 | -34.329 | -29.878 |
| 2025-09 | 720 | 0 | 167.392 | -16.215 | -23.203 | 160.420 | -21.627 | -28.625 |
| 2025-10 | 744 | 0 | 215.844 | +11.479 | -8.805 | 219.827 | +15.516 | -4.749 |
| 2025-11 | 719 | 0 | 224.869 | +7.033 | +2.741 | 246.192 | +28.416 | +24.175 |
| 2025-12 | 744 | 0 | 206.570 | +10.678 | +12.079 | 239.037 | +43.230 | +44.644 |

Delayed had 1 lower-loss, 8 tied and 3 higher-loss months against permanent. Prompt had 4 lower-loss, 5 tied and 3 higher-loss months against permanent. The full 28 paired contrasts are available for each clock, month and the entire year. [All policy pairs](contrasts.csv)

## What each installation changed

Before issuing a new month the gate tests its pending challenger on the originally issued validation probabilities. It requires a gain of at least ln 10 on valid outcomes. An accepted entry may fill the empty slot, replace an incumbent or return it to empty. The following counts include reviews closed during terminal settlement.

| Clock | Gate | Reviews | Qualified | Installed | Unchanged months | Terminal reviews | Terminal passed | No payback while served | Lost while served | Redundant on suffix |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Permanent correction | 3 | 1 | 1 | 11 | 0 | 0 | 0 | 0 | 0 |
| delayed | Replaceable correction | 6 | 3 | 3 | 9 | 1 | 0 | 1 | 1 | 0 |
| prompt | Permanent correction | 3 | 1 | 1 | 11 | 0 | 0 | 0 | 0 | 0 |
| prompt | Replaceable correction | 7 | 5 | 4 | 8 | 1 | 1 | 1 | 1 | 0 |

| Clock | First served | Action | Old entry | New entry | Validation | Validation gain | Valid to next | Δ to next | All later valid | Probability ties | Δ to end | First favorable cumulative month |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 2025-07 | fill | empty | 1054 (hour ≥ 19 × weekday, -0.5) | 2025-05 | 4.476 | 1488 | +9.179 | 4415 | 0 | -20.984 | 2025-10 |
| delayed | 2025-09 | swap | 1054 (hour ≥ 19 × weekday, -0.5) | 374 (hour ≥ 7 × month ≥ 11, -0.5) | 2025-07 | 17.415 | 1464 | -4.736 | 2927 | 1464 | +23.671 | 2025-09 |
| delayed | 2025-11 | swap | 374 (hour ≥ 7 × month ≥ 11, -0.5) | 1238 (hour ≥ 23 × month ≥ 3, -0.5) | 2025-09 | 5.620 | 1463 | -10.696 | 1463 | 487 | -10.696 | 2025-11 |
| prompt | 2025-04 | fill | empty | 1054 (hour ≥ 19 × weekday, -0.5) | 2025-03 | 8.167 | 1464 | -12.835 | 6599 | 0 | -31.319 | 2025-04 |
| prompt | 2025-06 | swap | 1054 (hour ≥ 19 × weekday, -0.5) | 374 (hour ≥ 7 × month ≥ 11, -0.5) | 2025-05 | 20.499 | 1464 | -55.929 | 5135 | 2568 | -61.583 | 2025-06 |
| prompt | 2025-08 | swap | 374 (hour ≥ 7 × month ≥ 11, -0.5) | 1238 (hour ≥ 23 × month ≥ 3, -0.5) | 2025-07 | 8.317 | 1464 | -10.355 | 3671 | 1959 | -22.666 | 2025-08 |
| prompt | 2025-10 | swap | 1238 (hour ≥ 23 × month ≥ 3, -0.5) | 288 (hour ≥ 6 × month ≥ 3, +1) | 2025-09 | 16.351 | 2207 | +59.525 | 2207 | 0 | +59.525 | Never |

A downstream change is new-entry minus previous-entry loss on the same issued seasonal bases and valid targets. The first horizon ends when the next actual change starts. The second carries both entries to year-end and can overlap another change. A negative value favors the new entry. Payback is the first complete month when cumulative new-minus-old loss turns negative.

| Clock | Shared first installation | Equal prefix, valid hours | Later changes | Sum of later full-suffix Δ | Observed primary Δ |
| --- | --- | --- | --- | --- | --- |
| delayed | 1 | 5831 | 2 | +12.974 | +12.974 |
| prompt | 1 | 3623 | 3 | -24.723 | -24.723 |

On delayed feedback, the September swap initially saved 4.736 nats through October. Comparing those same entries through December instead gives +23.671 nats. November’s swap contributed -10.696 and recovered only part of that loss. On prompt feedback, June and August contributed -61.583 and -22.666 nats. October’s swap passed validation by 16.351 nats, then lost 59.525 across 2,207 later hours. It never reached a favorable cumulative month.

The prompt challenger on the final validation month qualified by a margin of 32.629 nats of incumbent-minus-challenger loss, above the 2.303-nat threshold. The final settlement could not affect a future issue in this study. Its subsequent exposure was zero.

The suffix contrasts of changes *after* the common first installation add to the observed replaceable-minus-permanent contrast. Unchanged forecasts can occur even when entry IDs differ on the constrained Seattle calendar. Every nomination, rejection and terminal qualification remains in the issue and attribution receipts. [Attribution identity](../checks/repair_attribution.md) · [Review receipts](issues.jsonl.gz) · [Monthly follow-up](results.json)

## Alert decisions

An alert is an issued probability at or above the threshold. False alarms, misses and paired switches use settled hours. The illustrative cost is t × false alarms + (1−t) × misses. An on-switch means replaceable alerted while permanent did not.

| Clock | t | Issued alerts | Settled alerts | Missing alerts | False alarms | Misses | Switched | On, y=0 / 1 | Off, y=0 / 1 | Cost Δ permanent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 0.20 | 4704 | 4704 | 0 | 1061 | 93 | 80 | 65 / 15 | 0 / 0 | +1.00 |
| delayed | 0.50 | 3628 | 3628 | 0 | 424 | 532 | 165 | 59 / 61 | 16 / 29 | +5.50 |
| delayed | 0.80 | 1997 | 1997 | 0 | 88 | 1827 | 107 | 17 / 90 | 0 / 0 | -4.40 |
| prompt | 0.20 | 4806 | 4806 | 0 | 1142 | 72 | 172 | 138 / 34 | 0 / 0 | +0.40 |
| prompt | 0.50 | 3841 | 3841 | 0 | 540 | 435 | 361 | 153 / 164 | 5 / 39 | +11.50 |
| prompt | 0.80 | 2478 | 2478 | 0 | 153 | 1411 | 546 | 84 / 462 | 0 / 0 | -25.20 |

On the delayed clock, replaceable had higher illustrative cost at thresholds 0.20 and 0.50 and saved 4.40 units at 0.80. The prompt clock showed the same directions, with 25.20 units saved at 0.80. At that last operating point, prompt replacement added 462 true alerts and 84 false alarms against permanent.

The policy and month breakdown includes all three thresholds, alerts issued on missing outcomes, and each direction of disagreement against permanent. The full outcome record covers every pair. No monetary values or intervention outcomes were observed. [All policy decisions](decisions.csv) · [All pairwise switches](results.json)

## Training, serving and pending work

Warm time includes all 96 warm-origin releases, including those arriving after the deployment cut. Release time per intended 2025 hour includes final settlements after December’s issue. The table sums separately measured median calendar and correction-head components. Base, quarter and 72-cell rows use a standalone calendar directly. The CSV also records the generic pass-through head that validated inputs during the experimental seasonal replay.

| Clock | Policy | Warm s | Issue µs/hour | Release µs/hour | Peak numeric bound B | Candidate scores, hour×entry | Bank weight terms | Nominations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Replaceable correction | 0.287 | 0.094 | 3.647 | 112,376 | 12,445,118 | 0 | 6 |
| delayed | Permanent correction | 0.286 | 0.102 | 1.327 | 112,376 | 4,091,059 | 0 | 3 |
| delayed | Uncorrected seasonal | 0.009 | 0.012 | 0.116 | 16,464 | 0 | 0 | 0 |
| delayed | Best warm entry, fixed | 0.289 | 0.094 | 0.137 | 100,472 | 0 | 0 | 0 |
| delayed | Highest past score | 0.297 | 0.100 | 3.780 | 100,472 | 12,445,118 | 0 | 0 |
| delayed | Full fixed bank | 0.857 | 7.986 | 2.856 | 632,640 | 0 | 24,872,720 | 0 |
| delayed | Quarter-smoothed calendar | 0.009 | 0.012 | 0.113 | 7,248 | 0 | 0 | 0 |
| delayed | 72-cell calendar | 0.005 | 0.008 | 0.061 | 2,640 | 0 | 0 | 0 |
| prompt | Replaceable correction | 0.260 | 0.123 | 3.817 | 78,152 | 12,445,118 | 0 | 7 |
| prompt | Permanent correction | 0.263 | 0.124 | 0.723 | 78,152 | 2,012,136 | 0 | 3 |
| prompt | Uncorrected seasonal | 0.009 | 0.011 | 0.112 | 15,720 | 0 | 0 | 0 |
| prompt | Best warm entry, fixed | 0.259 | 0.086 | 0.132 | 66,248 | 0 | 0 | 0 |
| prompt | Highest past score | 0.272 | 0.108 | 3.830 | 66,248 | 12,445,118 | 0 | 0 |
| prompt | Full fixed bank | 0.751 | 8.979 | 2.885 | 338,016 | 0 | 24,872,720 | 0 |
| prompt | Quarter-smoothed calendar | 0.009 | 0.012 | 0.113 | 6,504 | 0 | 0 | 0 |
| prompt | 72-cell calendar | 0.005 | 0.008 | 0.062 | 1,896 | 0 | 0 | 0 |

The two delayed gates each served a single nonempty term for 4,415 hours. Continuing to look for a replacement used 12,445,118 valid hour-by-entry score contributions and wrote 464,734 pending bytes. Permanent used 4,091,059 contributions and wrote 231,131 bytes. The fixed bank served 12,445,118 logical hour-by-entry forecasts, evaluating the four offsets through common signed pair products. Each generic head retained a separately measured 137,404-byte Python entry catalog. A direct calendar-only deployment needs just its calendar state and pending cell IDs.

On delayed feedback the native replaceable head alone used 0.278 warm seconds, 0.082 µs per issued hour and 3.531 µs per released hour, including terminal processing. The seasonal base independently used 0.009 warm seconds, 0.012 µs per issue and 0.116 µs per release, both per intended hour. These wall times exclude reading input files, creating the common calendar/sign inputs, writing ledgers and checking predictions. Allocation traces cover Python-visible native calls. They do not measure process RSS.

The byte bound sums each component’s own peak and includes typed arrays and pending copies. Python dictionary entry metadata is reported separately. The retained cell IDs align delayed outcomes to their original hours. Independent base timing used three rotated passes plus a separate allocation trace. All warm and scored base probabilities matched the original panels exactly. Native head work includes the full dictionary, score decays and rankings, pending issue rows, batched loss calculations and bank normalization. [Policy costs](costs.csv) · [Head counters](work.json) · [Native timings](timing.json) · [Standalone base measurements](base_costs.json)

Rebuild these four report files with `python3 make_report.py` in the evaluation directory. The separate base benchmark reads the published warm and scored ledgers with `python base_costs.py --directory .`. A fresh timing run will include ordinary wall-clock variation. [Report generator](make_report.py) · [Three-pass replay receipt](execution_receipt.json) · [Pinned source and coverage](source/README.md)
