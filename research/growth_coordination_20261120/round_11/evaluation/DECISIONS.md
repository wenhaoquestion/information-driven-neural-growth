# Hourly threshold decisions on the Seattle continuation

The event was at least 100 combined Fremont Bridge passages during the hour. There were 6,867 event hours and 10,662 non-event hours among 17,529 eligible forecasts. A probability at or above the threshold produced an alert. At threshold t the illustrative cost weights are t for a false alarm and 1−t for a missed event. These costs describe three operating points under immediate feedback.

## Targeted birth versus fixed dense rank two

| Threshold | Alerts, targeted / fixed | False alarms, targeted / fixed | Misses, targeted / fixed | Decisions changed | Corrected / introduced by targeted | Targeted minus fixed cost |
|---:|---:|---:|---:|---:|---:|---:|
| 0.20 | 7,700 / 7,715 | 1,008 / 1,018 | 175 / 170 | 51 | 28 / 23 | +2.00 |
| 0.50 | 6,887 / 6,866 | 491 / 482 | 471 / 483 | 57 | 30 / 27 | -1.50 |
| 0.80 | 5,981 / 5,986 | 185 / 186 | 1,071 / 1,067 | 65 | 31 / 34 | +0.00 |

## Matched interventions and fixed controls

Each column gives the number of decisions changed and the change in weighted cost when using targeted birth in place of that comparator. Negative cost differences favor targeted birth.

| Comparator | 0.20 changes / cost | 0.50 changes / cost | 0.80 changes / cost |
|---|---:|---:|---:|
| Blind matched birth | 0 / +0.00 | 0 / +0.00 | 0 / +0.00 |
| One explicit pair | 1 / -0.20 | 0 / +0.00 | 3 / +1.40 |
| Fixed rank one | 0 / +0.00 | 2 / +1.00 | 3 / +1.40 |
| Fixed dense rank two | 51 / +2.00 | 57 / -1.50 | 65 / +0.00 |
| Blind factor at the cut | 42 / +0.20 | 74 / -5.00 | 97 / -4.60 |
| Four-slot exact grower | 47 / +3.20 | 35 / +5.50 | 40 / +3.60 |
| Fixed main effects | 47 / +3.20 | 35 / +5.50 | 40 / +3.60 |
| Normalized all pairs | 434 / -50.20 | 397 / -40.50 | 436 / -31.60 |
| FTRL | 446 / -1.00 | 360 / -10.00 | 432 / +8.60 |
| Fixed four-feature additive | 318 / +11.20 | 296 / +1.00 | 356 / +1.40 |
| Full bank with sharing | 428 / -2.40 | 330 / -4.00 | 401 / +10.20 |

## First observed disagreement with fixed dense rank two

| Threshold | Seattle timestamp | Route | Targeted probability | Fixed probability | Observed event |
|---:|---|---:|---:|---:|---:|
| 0.20 | 2023-01-07T13:00:00-08:00 | 19 | 0.137556 | 0.213753 | 0 |
| 0.50 | 2023-01-01T15:00:00-08:00 | 20 | 0.523175 | 0.463186 | 0 |
| 0.80 | 2023-01-12T17:00:00-08:00 | 18 | 0.805252 | 0.784626 | 1 |

[All 36 operating points](decisions.csv) · [Hourly forecast ledger](ledgers/seattle.csv.gz) · [Monthly and route-specific outcomes](results.json) · [Separate monthly-release study](monthly/RESULTS.md)
