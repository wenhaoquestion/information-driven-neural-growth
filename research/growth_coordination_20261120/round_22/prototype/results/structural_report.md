# Testing a split against its fitted parent

Service is the original issued forecast. A fallback is a refit of the existing leaf to P, and counts as a refit in the first table. All 24 seeds enter the denominators. The primary law has a common correction in phase one and a subgroup correction in phase two. A signal predicate counts only if changing it actually changes the fitted function.

## Service under the primary alternating law, delayed clock

| Phase | Actual policy | New split / refit / merge | Parent fallbacks | Effective signal / nuisance issues | Exact A issues | First signal delay, attained mean (seeds) |
|---|---|---:|---:|---:|---:|---:|
| phase_one | unguarded | 42 / 20 / 24 | 13 | 0 / 596 | 826 | — (0/24) |
| phase_one | guarded | 4 / 48 / 3 | 47 | 0 / 101 | 1211 | — (0/24) |
| phase_one | unguarded_no_fallback | 49 / 9 / 26 | 0 | 0 / 866 | 550 | — (0/24) |
| phase_one | guarded_no_fallback | 8 / 8 / 7 | 0 | 0 / 267 | 308 | — (0/24) |
| phase_one | original | 53 / 8 / 31 | 0 | 0 / 1091 | 349 | — (0/24) |
| phase_one | root | 0 / 66 / 0 | 0 | 0 / 0 | 1286 | — (0/24) |
| phase_one | bank | 0 / 0 / 0 | 0 | — | 0 | — (0/24) |
| phase_two | unguarded | 42 / 26 / 7 | 3 | 2069 / 1717 | 162 | 9.58 (24/24) |
| phase_two | guarded | 31 / 20 / 4 | 14 | 2104 / 335 | 396 | 8.33 (24/24) |
| phase_two | unguarded_no_fallback | 42 / 24 / 11 | 0 | 2073 / 1867 | 3 | 9.62 (24/24) |
| phase_two | guarded_no_fallback | 32 / 9 / 3 | 0 | 2095 / 465 | 227 | 8.71 (24/24) |
| phase_two | original | 48 / 35 / 15 | 0 | 2003 / 1823 | 79 | 12.17 (24/24) |
| phase_two | root | 0 / 62 / 0 | 0 | 0 / 0 | 0 | — (0/24) |
| phase_two | bank | 0 / 0 / 0 | 0 | — | 0 | — (0/24) |

The first signal delay counts from the start of the phase and is conditional on attaining a function that depends effectively on X. The generating function has no varying predicate in phase one. The window CSV also records nuisance-branch delays and censored seed paths. The bank has no single served tree.

## Alternate decisions on identical confirmation evidence

Each row begins at an actual split nomination. A difference compares the guarded and unguarded fallback-enabled roles at the same authoritative matched closure. The next-panel comparison uses identical original q, m, features and held-out A readings for both roles. Positive nats favor the extra hurdle. A negative result means the whole-nominee winner was better on that single next panel. Changing the policy can also change later nominations, so these totals describe only the matched decisions.

| Law | Actual history | Split reviews | Authoritative | Different roles / functions | Next panel | Guard better / tied / worse | Held-out gain, nats | Expected held-out gain |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| common_subgroup | unguarded | 647 | 645 | 50 / 50 | 50 | 26 / 0 / 24 | -3.66 | -1.02 |
| common_subgroup | guarded | 987 | 979 | 57 / 57 | 57 | 36 / 0 / 21 | +6.51 | +2.87 |
| common | unguarded | 941 | 923 | 45 / 45 | 45 | 24 / 0 / 21 | +1.06 | +0.80 |
| common | guarded | 1058 | 1043 | 55 / 55 | 55 | 34 / 0 / 21 | +5.86 | +4.39 |
| persistent | unguarded | 749 | 743 | 21 / 21 | 21 | 9 / 0 / 12 | -1.04 | +0.53 |
| persistent | guarded | 951 | 938 | 27 / 27 | 27 | 16 / 0 / 11 | +2.34 | +1.58 |
| transient | unguarded | 892 | 879 | 37 / 37 | 37 | 15 / 0 / 22 | -6.58 | +1.40 |
| transient | guarded | 1039 | 1026 | 47 / 47 | 47 | 27 / 0 / 20 | +8.65 | +3.20 |
| stationary | unguarded | 935 | 921 | 20 / 20 | 19 | 8 / 0 / 11 | +0.76 | +2.06 |
| stationary | guarded | 1027 | 1011 | 19 / 19 | 19 | 9 / 0 / 10 | +2.10 | +2.86 |

## Early cost during the primary change

Group by nomination origin. The early part of phase two is also included in the full phase-two line. Among differing roles, a switch to P retains a historical recalibration and a switch to I leaves the coefficient in place. The observed comparison is paired on the same first eligible next panel.

| Origin phase | Actual history | Assessed differences | Guard chooses P / I | Avoided worse split / lost better split / tied | Guarded next held-out gain | Expected gain |
|---|---|---:|---:|---:|---:|---:|
| phase_one | unguarded | 35 | 30 / 5 | 20 / 15 / 0 | +0.40 | +0.48 |
| phase_one | guarded | 40 | 37 / 3 | 25 / 15 / 0 | +3.58 | +3.06 |
| early_phase_two | unguarded | 3 | 3 / 0 | 2 / 1 / 0 | -0.45 | -0.11 |
| early_phase_two | guarded | 5 | 4 / 1 | 3 / 2 / 0 | -0.79 | -0.78 |
| phase_two | unguarded | 8 | 3 / 5 | 4 / 4 / 0 | -3.93 | -1.59 |
| phase_two | guarded | 10 | 6 / 4 | 7 / 3 / 0 | +1.06 | -0.56 |

## Coincident alternatives, fallback and censoring

These are all delayed split reviews from the five laws. Equality means identical predictions over the entire feature cube. An earlier original stop uses the actually consumed evidence and the old log(10) boundary. Pending means an original closure did not yet authorize a matched disposition; censored means the administrative tail ended comparison. Terminal T/P qualifications yield zero future service.

| Actual policy | Split reviews | P=I / T=P functions | Matched pending / censored | Earlier original stop | Fallback on horizon / lower close | Terminal T / P | Discarded shadow panels |
|---|---:|---:|---:|---:|---:|---:|---:|
| original | 4063 | 1512 / 0 | 847 / 39 | 0 | 0 / 0 | 1 / 0 | 1863 |
| unguarded | 4164 | 1625 / 0 | 0 / 53 | 919 | 70 / 0 | 1 / 0 | 1350 |
| guarded | 5062 | 2117 / 0 | 0 / 65 | 1151 | 81 / 7 | 0 / 0 | 1693 |
| unguarded_no_fallback | 4077 | 1517 / 0 | 0 / 49 | 928 | 0 / 0 | 1 / 0 | 1346 |
| guarded_no_fallback | 5398 | 1345 / 0 | 0 / 72 | 1186 | 0 / 0 | 0 / 0 | 2412 |

## What was ready to serve after closure

The columns compare the historical incumbent I, fitted parent P and split T on the next original panel. The next label release cannot alter this comparison. Each gain is the indicated contender’s improvement over its comparator. For retained and fallback decisions, T is an assessor-only alternative. Terminal decisions have no such panel.

| Law | Actual policy | Served role | Panels | T over I, audit nats | P over I | T over P | T vs P replaced hours / busy-hit gain |
|---|---|---|---:|---:|---:|---:|---:|
| common_subgroup | unguarded | T | 92 | +55.40 | +40.33 | +15.06 | 275 / +8 |
| common_subgroup | unguarded | P | 17 | +2.75 | +2.58 | +0.17 | 57 / -1 |
| common_subgroup | unguarded | I | 533 | -93.45 | -10.92 | -82.54 | 1469 / -10 |
| common_subgroup | guarded | T | 38 | +26.49 | +2.60 | +23.90 | 106 / +17 |
| common_subgroup | guarded | P | 66 | +33.52 | +45.35 | -11.83 | 165 / +11 |
| common_subgroup | guarded | I | 862 | -152.36 | -9.21 | -143.15 | 1670 / +13 |
| common | unguarded | T | 59 | +28.58 | +36.59 | -8.01 | 189 / +1 |
| common | unguarded | P | 17 | -0.26 | -0.62 | +0.36 | 53 / +0 |
| common | unguarded | I | 842 | -173.65 | -34.97 | -138.68 | 2817 / -46 |
| common | guarded | T | 15 | -3.77 | +0.75 | -4.52 | 41 / +0 |
| common | guarded | P | 61 | +32.07 | +45.25 | -13.17 | 182 / +9 |
| common | guarded | I | 958 | -211.65 | -36.10 | -175.55 | 2935 / -27 |
| persistent | unguarded | T | 59 | +12.34 | -9.95 | +22.29 | 155 / +32 |
| persistent | unguarded | P | 13 | +4.75 | +3.08 | +1.67 | 17 / -1 |
| persistent | unguarded | I | 663 | -114.39 | -13.74 | -100.65 | 1216 / -33 |
| persistent | guarded | T | 37 | +13.30 | +0.96 | +12.34 | 108 / +39 |
| persistent | guarded | P | 43 | -4.15 | -8.32 | +4.16 | 83 / +0 |
| persistent | guarded | I | 849 | -149.67 | -16.40 | -133.28 | 1487 / -42 |
| transient | unguarded | T | 74 | +33.75 | +10.33 | +23.43 | 190 / +21 |
| transient | unguarded | P | 17 | -1.58 | +2.09 | -3.67 | 55 / +0 |
| transient | unguarded | I | 781 | -177.97 | -23.51 | -154.47 | 2443 / -85 |
| transient | guarded | T | 32 | +17.72 | +0.13 | +17.60 | 96 / +38 |
| transient | guarded | P | 47 | -2.30 | +0.61 | -2.91 | 123 / -4 |
| transient | guarded | I | 936 | -232.61 | -24.17 | -208.43 | 2875 / -51 |
| stationary | unguarded | T | 29 | +2.51 | +4.94 | -2.43 | 101 / -21 |
| stationary | unguarded | P | 6 | -2.55 | +0.05 | -2.60 | 18 / +2 |
| stationary | unguarded | I | 879 | -194.92 | -20.97 | -173.96 | 2743 / -105 |
| stationary | guarded | T | 10 | -3.61 | -0.45 | -3.16 | 21 / -3 |
| stationary | guarded | P | 23 | -7.36 | -1.34 | -6.01 | 82 / -3 |
| stationary | guarded | I | 970 | -225.12 | -24.66 | -200.45 | 3061 / -115 |

The two clocks, eight windows, four matched deployment paths, original gate and controls are in the CSV archives. All three gains are available on known, held-out positive, held-out negative, all A, expected and full joint outcomes. Decisions on incomplete terminal reviews are censored. A threshold-matched rule can still be pending when the original log(10) gate closes. [Window service](structure_service.csv) · [Search and deployed edits](structure_search.csv) · [All rankings](structure_rankings.csv.gz) · [Every shadow stage](structure_stages.csv.gz) · [All decisions and matched next-panel role contrasts](structure_reviews.csv.gz) · [All actual next-panel triplets](structure_first_service.csv.gz)
