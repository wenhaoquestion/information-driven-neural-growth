# At Elliott Bay, the growing tree gained most when it changed hours and directions together

The growing conditional tree covered **four additional exclusive events** over the root-only refit under two-month release, with a sharp completion interval of **[4, 4]**. With one-month release it covered **27 more [26, 28]**. An exclusive hit requires ≥25 pedestrian passages in the selected direction and fewer than 25 in the other. Each policy had the same 2,618 shifts over 36 monthly issues. Holding the root’s preferred direction on every hour, switching to the tree’s hour set added **zero** exclusive hits on complete pairs on either clock. [Preregistered comparison](decision_attribution.md) · [Crossed selections and all monthly results](decision_public.json)

## Four schedules with the same budget

The two middle columns below cross one policy’s scheduled hours with the other’s preferred direction on those hours. Every cell is a hit count on complete pairs. Direction preferences were available for the entire grid, including hours the original policy did not select. The ordinary-busy objective counts a busy selected direction even when both directions were busy. [All hour sets, original ranks and direction rules](decision_public.slots.csv.gz)

| Release clock and objective | Root hours, root directions | Tree hours, root directions | Root hours, tree directions | Tree hours, tree directions |
|---|---:|---:|---:|---:|
| Two months, exclusive | 379 | 379 | 380 | 383 |
| One month, exclusive | 360 | 360 | 362 | 387 |
| Two months, ordinary | 1,639 | 1,634 | 1,648 | 1,642 |
| One month, ordinary | 1,647 | 1,645 | 1,653 | 1,652 |

Averaging the two orders of changing hours and directions apportions the gain symmetrically. Half hits arise from that averaging. The brackets give separately attainable ranges over the same missing binary outcomes at each physical hour. The total has its own bound. [Attribution solver](decision_attribution.py) · [Registered public outcomes](../evaluation/OUTCOMES_PROTOCOL.md)

| Release clock and objective | Timing contribution [bounds] | Direction contribution [bounds] | Total gain [bounds] | Predicted total gain under tree / root |
|---|---:|---:|---:|---:|
| Two months, exclusive | +1.5 [1.5, 1.5] | +2.5 [2.5, 2.5] | +4 [4, 4] | +5.14 / −7.91 |
| One month, exclusive | +12.5 [12, 13.5] | +14.5 [14, 15] | +27 [26, 28] | +18.49 / −14.11 |
| Two months, ordinary | −5.5 [−7.5, −3.5] | +8.5 [8.5, 8.5] | +3 [1, 5] | +5.91 / −3.10 |
| One month, ordinary | −1.5 [−1.5, −0.5] | +6.5 [6.5, 6.5] | +5 [5, 6] | +3.29 / −1.54 |

## What changed and when

For exclusive coverage, the delayed tree exchanged 215 physical hours and reversed direction on 32 shared hours. The prompt tree exchanged 339 hours and reversed 63 shared directions. On their full grids, the tree and root disagreed about the preferred direction on 1,605 delayed and 1,939 prompt hours. Neither model tied its north/south probabilities within an hour. The monthly capacity cutoff split tied hours on 31 delayed and 33 prompt tree issues, compared with 30 on each clock for root. The frozen hash rule determined which tied hours entered the schedule. [Original selections](../evaluation/schedule.csv.gz) · [Tie counts](../evaluation/schedule_ties.csv.gz)

Exclusive gains by year were 0, 0 and +4 on the delayed clock, and 0, −3 and +30 [29, 31] on the prompt clock for 2023, 2024 and 2025, respectively. The delayed exclusive net combined three fewer northbound and seven more southbound complete hits. The prompt net combined eight fewer northbound and 35 more southbound. Ordinary timing was adverse on both clocks. The delayed ordinary gain was +10 in 2024 and −7 [−9, −5] in 2025. The City documents a hardware change during summer 2024. These results describe the periods observed and cannot establish a cause for the year-to-year changes or an effect of staffing. [Annual and monthly decomposition](decision_public.json) · [Source conditions](../evaluation/source/README.md)

## Missing counterparts and verification

Of 26,298 physical hours, 17,882 had both labels, 5,638 only north, four only south, and 2,774 neither. On the delayed exclusive schedules absolute tree hits could range from 383 to 966 and root hits from 379 to 962, while their *paired difference* is exactly four. On the prompt exclusive schedules just two incomplete hours changed the feasible gain, both on June 4, 2025. At 21:00 the tree-only selection could add one timing hit. At 22:00 the feasible (timing, direction) contributions were (0, 0), (−0.5, +0.5) and (−0.5, −0.5). Thus adding the two component maxima would give 28.5, while the greatest attainable total is 28. These are physical-hour completion bounds. They carry no independent-hour sampling interpretation. [Feasible joint outcomes for each affected shift](decision_public.json)

The independent adapter reproduced all 20,944 original ranked selections across the two clocks, two objectives and two policies. It checked native directions, binary64 objective probabilities, rank, tie digest, complete-pair hit counts and paired bounds in every month. Each hybrid also met the original monthly capacity and one-direction-per-hour constraint. The fixture enumerated all 16 joint completions of a six-hour grid, including a partially observed direction and an instance where separately optimized contributions cannot occur together. [Runnable audit](decision_public.py) · [Fixture results](decision_public.fixture.json) · [Original execution receipt](../evaluation/execution_receipt.json)
