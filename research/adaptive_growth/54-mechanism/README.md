# When a fixed pool beats ordering weights on demand

[Paper](paper.pdf) · [Issue #54](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/54) · [Design freeze](PROTOCOL.md) · [Initial comparison](initial.csv) · [Refined comparison](refined.csv)

**The switch is at 24 simultaneous installations.** In the [released model](../41-mechanism/PROTOCOL.md) with a price of 0.200 per scalar, access to on-demand ordering costs an additional [preregistered](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c2bbf7fb312c4916e6717fe436cdac6dd1f4e587) 0.001 per installation. It wins at every size from 1 to 23. A pool reserved before seeing any scores wins at every size from 24 on. At 24 order 27 slots. This result allows sequential, batch-aware purchases on both sides. All output counts and signs must be committed before calibration.

The on-demand bill before premium is 1.709066206738. The table reports excess over that bill. The lower bound covers **all** pools. The upper bound is a feasible policy. Endpoints here round outwards.

| Installations | Optimal extra slots | Lower gap | Upper gap | Winner after premium |
|---:|---:|---:|---:|---|
| 1 or 2 | 0 | 0.00340356 | 0.00340357 | On demand |
| 23 | 2 | 0.00100256 | 0.00100335 | On demand |
| 24 | 3 | 0.00099310 | 0.00099626 | Pool |
| 64 | 7 | 0.00036221 | 0.00036224 | Pool |
| 512 | 60 | 0.00004116 | 0.00004117 | Pool |
| 4096 | 482 | 0.00000237 | 0.00000238 | Pool |

At 24 an extra coordination charge of 0.000004 per installation would erase the displayed policy's win. Without the premium on-demand ordering is strictly better at every finite size. The [asymptotic result](paper.pdf#page=6) gives a strictly positive leading term of approximately 0.00007215 divided by the square root of batch size. The finite comparison uses the actual distribution, since convergence to this constant is slow.

## Why changing the inspection rule matters

Each item has one slot guaranteed. The second relieves the signed sharing constraint. Its value is the reduction in refitted prediction loss plus the avoided sign charge. A noisy clue can change both the second slot's value and the best fit with one slot. Both effects enter the inspection decision.

- **Copy** buys on precisely the same scores as on-demand ordering, then assigns K spares where they save the most. At 24 its best excess cost is 0.00147021. Copying alone misses the reversal.
- **First adaptive rule** uses the same ranking as the refined policy for candidate inspections but considers only optional indices above M, the largest fixed-count switch in the [paper](paper.pdf#page=3). Other items use their one-slot optima. Its excess cost of 0.00100254 left size 24 unresolved. The [original results](initial.csv) remain intact.
- **Refinement after those bounds** keeps comparing the next candidate with the actual uses already available. This lets the controller inspect a lower-ranked case when its alternatives are weak. Call `allocate(scores, k, read)` in [allocate.py](allocate.py) with integer percentage scores, prepaid spares and a zero-based callback returning a boolean paid sign. It returns each count and any required sign. The separate pre-calibration posterior and refit formulas are in [study 41](../41-mechanism/paper.pdf#page=2). The reference implementation rescans the available values for clarity. A heap of K values would suffice.
- **Failure of exact policy optimality.** At two equal priors of 0.28 with one spare, inspecting just the first item costs 3.55638439 in total. Give it the spare on a positive answer, otherwise give it to the second item. The refined rule sometimes pays for a redundant second clue and costs 3.55977113. A separate public arithmetic replication agreed with local exhaustive recursion on the first bill and decision. No assumption of optimal inspection is needed for the feasible bound.

[Section 4](paper.pdf#page=5) uses batches 24 through 47 as building blocks for all larger sizes. [Section 6](paper.pdf#page=7) locates the work relative to inspection with surrogate prices, allocation under an equal quota and inventory pooling. The specific step is the agreement of the optimistic and feasible rankings near the charged price despite the value of a clue even without a second slot. These are model expectations for independent workloads with ideal assignment, with no deployment or hardware evidence.

## Reproduce

From this folder in a checkout containing the [released cells](../41-mechanism/variance.csv), the decisive check uses only Python 3.12's standard library. Keep assertions enabled.

```sh
python3 -B audit.py
```

The audit rebuilds the two distributions from raw cells independently of the optimizer and checks all 1,175 pairs of batch size and K through 47 by exact binomial expansion. It verifies capacity choices, clue bills, the lower gap above 0.00100256 through 23, and the upper gap below 0.00099626 for 24 through 47. The proof relies on the earlier risk enclosures. [Their derivation and checks](../41-mechanism/README.md#reproduce) remain separate.

The full replay uses Python 3.12.3 and Tectonic 0.17.0.

```sh
set -eu
out=$(mktemp -d)
python3 -B law.py
python3 -B small.py > "$out/small.json"
cmp "$out/small.json" small.json
python3 -B pool.py > "$out/initial.csv"
cmp "$out/initial.csv" initial.csv
python3 -B refined.py > "$out/refined.csv"
cmp "$out/refined.csv" refined.csv
python3 -B audit.py
python3 -B allocate.py
python3 -B exhibit.py > "$out/exhibit.tex"
cmp "$out/exhibit.tex" exhibit.tex
tectonic --keep-logs -o "$out" paper.tex
```

A clean archive reproduced the four generated files byte for byte and the [seven-page PDF](paper.pdf) text. On one CPU thread the small decision trees took about 1.2 seconds, initial and refined scans 1.3 and 2.9 seconds, independent audit 1.6 seconds and actual policy checks 0.8 seconds. The latter enumerate all answer strings for six example score vectors at every allowed K, 33 cases in total. Timings depend on the machine and are outside the stipulated lookup and refit charges. No random draws, simulated service panels, development data or held inputs enter this analysis.

## Reading the evidence

In [refined.csv](refined.csv), `lower` and `upper` bracket the optimal gap. Allow 1e−14 absolute error on each printed value. The range `min_k` to `max_k` retains every spare count whose optimistic bound can meet the feasible bill. It is a singleton in every listed batch. `k` gives the implemented spare count. All remaining entries are per installation under that policy. Clues, route, compute and capacity are charges. Idle, missed and surplus are counts. Idle slots are fully priced, but every remaining use has positive value, so all are assigned. Missed and surplus compare with on-demand decisions on the same potential answers. The initial CSV uses separate columns for priority and copy. Equal displayed bounds need not imply exact equality.

For the larger sizes, [pool.py](pool.py) expands the same binomial tails by starting with weight Q = 10³⁰ at the mode and rounding each outward recurrence down. Outward probability ratios are at most one. The error in each unnormalized weight is at most n, so the total error is at most n(n+1). The retained normalizer is at least Q. Each normalized tail error including the last rounding is bounded by (2n(n+1)+1)/Q, below 4 × 10⁻²³ for n ≤ 4096. Value increments telescope over a range below one. Rounding the levels to 1/Q also moves each order statistic by at most 1/Q. Recovering the inspection rate sums at most 50 differences of expected capped fractions divided by probabilities at least 0.28. The variance-cell contribution, final decimal conversion and these errors fit within 1e−14. The exact certificate through 47 avoids the recurrence entirely.

The [protocol](PROTOCOL.md) pins input hashes. The small check at `f2ba89cb` preceded the initial bounds at `3ff9aa31`, the refinement at `cfb63460` and the separate exact calculation at `e75d1394`. No previous results changed.
