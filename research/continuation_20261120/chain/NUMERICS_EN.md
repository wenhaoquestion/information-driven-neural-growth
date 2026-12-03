# Full-menu numerical comparison

The initial 18-source grid put 13 sources inside D8. On those 13, forcing the fifth partition to persist until capacity seven increased the optimum full-chain price by a factor ranging from **1.7425 to 6.9861**. The other five sources are retained in the results. This grid deliberately samples two related source templates and measures their behavior, with no sampling interpretation for the frequency 13/18. [Pre-outcome design](DESIGN_ZH.md) · [All partitions selected and all layer prices](results.json)

| Grid example | D8 | Best free chain | Best held chain | Held/free |
|---|---:|---:|---:|---:|
| Symmetric, n=48, c=4 | Yes | 1.9331 | 3.3684 | 1.7425 |
| Symmetric, n=192, c=1 | Yes | 1.0000 | 2.6807 | 2.6807 |
| Asymmetric, n=192, c=1 | Yes | 1.0343 | 4.9402 | 4.7763 |
| Asymmetric, n=65536, c=12 | Yes | 4.3295 | 30.2459 | 6.9861 |

## What was optimized

A set partition is represented by a sorted tuple of disjoint row masks. The nine level sizes are 1, 255, 3,025, 7,770, 6,951, 2,646, 462, 36 and 1, totaling 21,147. Compute the cost of each of the 511 nonempty subsets. At each capacity take the minimum partition cost, then minimize the maximum relative cost along a path by dynamic programming. Every predecessor joins two blocks. The six independently optimized adjacent-pair prices are included in each record. The returned prices use complete refitted entropy with its internal component.

To justify exact-rank enumeration for at-most budgets, extend any feasible nested witness to a maximal chain through every one of its original partitions. Selecting the rank-k member of this maximal chain refines the original at-most-k member and never increases its entropy. For a held chain use its rank-five member at all three held capacities, then its rank-eight descendant. The score at rank five uses the tightest of the three denominators, U7. Ranks six and seven can be traversed as intermediate graph nodes with zero price solely to find compatible rank-eight descendants. The witness returned at the three held stages really is the same named-row partition.

The field `log_U_nats` stores the natural logarithm of each positive minimum risk. The entries in `log_margins` are log ratios for U4/(BH), B²H/U4, BU7/U4 and U4/(BU8), respectively. The first three must be positive and the fourth nonnegative. U8 is positive in this grid. The smallest absolute log margin across the entire grid was 0.00882.

The source definitions are rational. Numerical subset costs use 60-decimal-digit floating point with arbitrary exponents. Computing the other-label mass directly avoids subtracting two nearly equal large numbers. The partition search uses binary64 log costs, so it enumerates the full combinatorial menu but does not perform exact real arithmetic. At six rows, a separate relation-based solver tested every at-most transition including equality and jumps, with maximum absolute price discrepancy 6.7e−16 on eight prespecified random arrays. Recomputing subset costs at 110 decimal digits for the first and last grid points produced the same reported four prices.

## Follow-up family suggested by the grid

In the asymmetric grid the cost of the last remaining satellite was sensitive to its mass. The follow-up let that mass fall with the scale parameter and restored equal anchors. This choice was made after looking at the grid. It leads to an analytic separation for every sufficiently large integer t. [Source definition and proof](HOLD_SEPARATION_EN.md)

| t | D8 | Free price | Held price | Held/(TB) |
|---:|---:|---:|---:|---:|
| 8 | No | 1.0000 | 3.1563 | 0.33194 |
| 16 | Yes | 1.0000 | 6.3655 | 0.33709 |
| 64 | Yes | 1.0000 | 28.5419 | 0.37871 |
| 256 | Yes | 1.0000 | 122.7354 | 0.40719 |
| 1,024 | Yes | 1.0000 | 505.0694 | 0.41891 |
| Analytic limit | Eventually | 1 | asymptotic to t/2 | 0.42466 |

A second verifier computes each subset's entropy by successive binary label merges. It obtains every flat minimum through a separate 90-decimal-digit subset recurrence, and checks row coverage, refinement, repeated partitions and attained cost for each saved witness. The feasible free and held prices match the universal lower bounds 1 and U5/U7, respectively, to relative error below 1.4e−18 on all seven inputs. The largest discrepancy in the log flat risks was 8.6e−11. These are numerical cross-checks alongside the analytic proof. [All seven cases](family_results.json) · [Cross-check values](crosscheck.json)

Run from the project root using the existing environment.

~~~bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
.venv/bin/python research/continuation_20261120/chain/partition_study.py
.venv/bin/python research/continuation_20261120/chain/partition_study.py --family
.venv/bin/python research/continuation_20261120/chain/verify_family.py
~~~
