# Thomas Street Overpass residual admissions and service

With delayed feedback, the direct policy installed hour≥12 × Sunday from 2024-11. Its held-out gain was -45.98 nats against the global correction, -11.22 against staged growth and -45.98 against the original bank.

With prompt feedback, the direct policy installed no structural expansion. Its held-out gain was +0.00 nats against the global correction, +48.82 against staged growth and -24.79 against the original bank.

On delayed feedback the pair exceeded its Sunday-only comparison by 2.355 nats against a ln(10) hurdle of 2.303. It lost 6.08 nats to the previous state on the first 215 withheld readings and served the remaining 14 issues. Under prompt feedback, the May 2024 proposal gained 12.11 nats against both the incumbent and its refit. Its 1.73-nat gain over the hour-only stump fell below the component hurdle, so it stayed out of service. [Original four-stage evidence and held service](review_decisions.csv)

Each policy saw the original evolving bank, 26 calendar predicates and available A on the same first-due clock. All residuals started at zero. These comparisons use the original published field windows. [Site scores and controls](RESULTS.md) · [Frozen input definitions and source counts](../source/README.md)

## Decisions that reached a later issue

| Clock | Policy | Openings | Completed / censored | T growth installs | R refit installs | Full terminal qualifications | Global / stump / pair months |
|---|---|---:|---:|---:|---:|---:|---:|
| delayed | direct | 5 | 5 / 0 | 1 | 0 | 0 | 10 / 0 / 14 |
| delayed | global | 5 | 5 / 0 | 0 | 0 | 0 | 24 / 0 / 0 |
| delayed | staged | 5 | 5 / 0 | 1 | 0 | 0 | 10 / 14 / 0 |
| delayed | fixed_stump | 5 | — | — | — | — | 0 / 24 / 0 |
| delayed | fixed_pair | 5 | — | — | — | — | 0 / 0 / 24 |
| prompt | direct | 6 | 6 / 0 | 0 | 1 | 0 | 24 / 0 / 0 |
| prompt | global | 6 | 6 / 0 | 0 | 1 | 0 | 24 / 0 / 0 |
| prompt | staged | 6 | 6 / 0 | 1 | 2 | 1 | 8 / 16 / 0 |
| prompt | fixed_stump | 6 | — | — | — | — | 0 / 24 / 0 |
| prompt | fixed_pair | 6 | — | — | — | — | 0 / 0 / 24 |

The immediate stump and pair controls can choose a new eligible fixed-size topology at every opening. Their month counts show the topology actually served. Completed terminal reviews record a decision and zero later service. The stage ledger preserves each opening's forward probabilities and available A denominator. [Review stages](review_stages.csv) · [All served states, offsets and intervals](state_service.csv)

## Every direct admission opportunity

The table gives the proposed features, the original support count of each fitted leaf and unpenalized confirmation gains. A positive gain favors the challenger named first. Structural admission requires T over incumbent I by at least ln(20), T over current-topology refit R by ln(10), and, for a global-to-pair proposal, T over each component stump S₀ and S₁ by ln(10). A refit can enter when R beats I by ln(20). The last column compares the newly served state with the previous one on the next issue's held readings. Blank entries have no applicable challenger or future service. Every failed hurdle is stored by name. [Exact gains, hurdle outcomes, roles and service denominators](review_decisions.csv)

| Clock | Opened | T features | Fitted leaf counts | Known A | T vs I | T vs R | T vs S₀ | T vs S₁ | R vs I | Decision | First held N | First held gain |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| delayed | 2024-01 | hour≥18 | 2195,732 | 2232 | -124.92 | -98.10 | — | — | -26.81 | I | 0 | — |
| delayed | 2024-06 | hour≥12 × Sunday | 960,156,960,156 | 2280 | +9.21 | +9.21 | +3.69 | +2.36 | +0.00 | T | 215 | -6.08 |
| delayed | 2024-11 | — | — | 2112 | — | — | — | — | -12.65 | I | 0 | — |
| delayed | 2025-04 | — | — | 2352 | — | — | — | — | -228.44 | I | 0 | — |
| delayed | 2025-09 | — | — | 2184 | — | — | — | — | -379.98 | I (terminal) | 0 | — |
| prompt | 2024-01 | hour≥17 × weekday | 611,1462,252,602 | 2232 | -107.01 | -120.96 | -6.00 | -119.23 | +13.95 | R | 168 | +2.76 |
| prompt | 2024-05 | hour≥15 × weekday | 405,990,243,594 | 2304 | +12.11 | +12.11 | +1.73 | +9.03 | +0.00 | I | 0 | — |
| prompt | 2024-09 | hour≥18 × Sunday | 1440,288,480,96 | 2184 | -46.06 | -46.06 | +4.39 | -35.69 | +0.00 | I | 0 | — |
| prompt | 2025-01 | hour≥17 × weekday | 476,1071,196,441 | 2207 | -87.64 | +12.07 | +43.96 | +54.73 | -99.71 | I | 0 | — |
| prompt | 2025-05 | hour≥10 × weekday | 269,650,378,910 | 2304 | -4.29 | -4.29 | -3.95 | -4.29 | +0.00 | I | 0 | — |
| prompt | 2025-09 | hour≥8 × weekday | 248,520,496,1040 | 2184 | -22.59 | -22.59 | +27.88 | -28.62 | +0.00 | I (terminal) | 0 | — |

At nomination each role fixed its topology and offsets. Each of the four review issues applied that state to its contemporaneous bank. Only released A values contributed to the decisions. The reader checked every original stage against its signed role probabilities and recomputed the total, quiet and busy gains on released A. Each opening checked historical counts for every candidate topology, including rejected low-support candidates, and checked the fitted objective for the selected nominee, nested components and refit. [All opening histories, candidate counts and support](review_openings.csv) · [Model and threshold registration](../CONTRACT.md)

## What happened after installation

| Clock | Policy | Installed at | Role | Served features | Served months | First held N | First held gain | Held gain over this interval |
|---|---|---|---|---|---:|---:|---:|---:|
| delayed | direct | 2024-11 | T | hour≥12 × Sunday | 14 | 215 | -6.08 | -45.98 |
| delayed | staged | 2024-11 | T | hour≥12 | 14 | 215 | -6.69 | -34.76 |
| prompt | direct | 2024-05 | R | global | 20 | 168 | +2.76 | -24.79 |
| prompt | global | 2024-05 | R | global | 20 | 168 | +2.76 | -24.79 |
| prompt | staged | 2024-05 | R | global | 4 | 168 | +2.76 | +0.18 |
| prompt | staged | 2024-09 | T | hour≥15 | 12 | 168 | -4.99 | -42.41 |
| prompt | staged | 2025-09 | R | hour≥15 | 4 | 120 | +3.23 | +12.58 |

Each interval compares two fixed states, the selected state and its predecessor, on the original evolving bank until the next actual edit. The full-suffix column of the underlying ledger extends each comparison over the same remaining terminal horizon. Summing these full-suffix differences reproduces each native arm’s gain over the original bank separately on released, held and all-valid A. The gate’s four forward releases, a subsequent first issue and a full adaptive deployment have different time spans and denominators. [Native service totals and original hashes](mechanism.json) · [Reader implementation](../mechanism.py) · [Pre-read fixture seal](../service_analysis_lock.json)
