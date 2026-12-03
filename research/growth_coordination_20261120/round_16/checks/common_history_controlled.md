# Controlled nominations on the same released history

At every eligible issue of the archived flat gated policy, all four libraries rank the same incumbent on the same four released blocks. The independent ranking first chooses a candidate, then scores it on the subsequently observed labels for that issue. Each comparison below is **flat minus the served-parent candidate**, summed on these issue panels and averaged across all 24 seeds. Negative values favor flat nomination. Intervals are paired mean ±1.96 seed standard errors.

| Law | Delay | Flat opportunities | Settled cases | Flat strictly lower historical loss | Different issued panels | Forward difference, nats/seed [95% interval] | Flat seed wins / ties / losses |
|---|---:|---:|---:|---:|---:|---:|---:|
| shared | 2 | 3,958 | 253,312 | 415 | 415 | +12.146 [+7.821, +16.470] | 3 / 0 / 21 |
| shared | 1 | 4,608 | 294,912 | 777 | 777 | +26.441 [+21.451, +31.430] | 0 / 0 / 24 |
| one_overlap | 2 | 3,973 | 254,272 | 620 | 620 | +6.642 [+1.895, +11.388] | 9 / 0 / 15 |
| one_overlap | 1 | 4,608 | 294,912 | 1,078 | 1,078 | +23.357 [+16.762, +29.952] | 1 / 0 / 23 |
| disjoint | 2 | 3,953 | 252,992 | 639 | 639 | +6.353 [+0.637, +12.070] | 9 / 0 / 15 |
| disjoint | 1 | 4,608 | 294,912 | 1,035 | 1,035 | +22.863 [+17.372, +28.354] | 2 / 0 / 22 |
| pair | 2 | 2,325 | 148,800 | 2,202 | 2,202 | +45.146 [+36.501, +53.790] | 0 / 0 / 24 |
| pair | 1 | 4,608 | 294,912 | 4,114 | 4,114 | +72.590 [+59.368, +85.813] | 0 / 0 / 24 |
| stationary | 2 | 2,334 | 149,376 | 2,193 | 2,193 | +52.844 [+41.005, +64.684] | 1 / 0 / 23 |
| stationary | 1 | 4,608 | 294,912 | 4,075 | 4,075 | +87.040 [+74.284, +99.796] | 0 / 0 / 24 |

On the primary delayed law, 415 actual flat nominees fell outside the parent's generated library. Of those, 0 issued exactly the same probabilities as the parent's selected candidate and 0 matched any generated option on that issue grid. The restricted ranker retained an out-of-library incumbent 13 times in 43 eligible comparisons with one available.

The JSON gives each other library, all 24 seed totals, stable and changed phases, flat no-change, deletion and nonempty proposals, including zero-effect issues. Every issue record includes the history block IDs, frozen anchor, generator, incumbent, chosen and canonical candidate IDs, counts and rounded objectives. The full-support ID and equality on the issued input grid are tracked separately.

The diagnostic checked 39,583 unique law/seed/clock/issue panels across the five laws. All subsequent observations in this controlled release settled. On this dataset the unknown-outcome lower and upper bounds equal the observed signed totals. Current outcomes enter only after all four choices are made. A different candidate could fail fresh confirmation, and installing it could change future nominations. These scores describe unconstrained issuance of a candidate on its nomination panel. [Registered question](common_history.md) · [All comparisons, seed intervals, input digests and work](common_history_controlled.json) · [All issues](common_history_controlled.issues.csv.gz) · [Fixture](common_history_controlled.fixture.json)

The delayed shared-law forward difference comprised +9.21 nats per seed in the stable prefix and +2.94 after onset. After onset, flat minus served-parent was -2.57 on the one-overlap law and -2.85 on the disjoint law. A restricted candidate in this audit can keep a flat incumbent outside its own library. An independently evolving served-parent policy starting empty cannot acquire that incumbent through its parent library.

All archived flat canonical winners, holds, opens, release histories and incumbent/nominee probabilities matched. The largest raw historical loss discrepancy was 3.7e-13 nats. At ten decimal places 30 winner values and 33 incumbent values differed from the native value by one rounding unit. No candidate ID or strict decision changed. The independent calculation ranked 34,872,623 flat candidates and 1,645,678 served-parent candidates, including the incumbent where required. Preparing released blocks took 1.83 s, ranking the four libraries took 3.53 s and verifying and scoring issue panels took 5.00 s in this run. These are audit timings.
