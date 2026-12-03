# Fremont monthly-issue calendar baseline

Lock this secondary protocol before computing its calendar-baseline scores. Use only the round-nine pinned Fremont Bridge 2017–2020 edition, its target (registered combined hourly count ≥100) and validity rules. Warm from January 2017. Score all 24 target months from January 2019 through December 2020. This is a retrospective release-clock sensitivity study. Contemporary versions, publication dates and original forecast receipts are unavailable.

Issue one whole panel at 00:00 America/Los_Angeles on the first day of each target month, before any outcomes from that month. Enumerate all unambiguous, existent hourly wall times independently of the source records. Score valid archived targets and count missing or invalid eligible targets separately. Month-start issuance enables an explicit optimistic zero-delay boundary, unlike the previous-day-noon proposal. For the target month m assume either (0) all valid records through the end of m−1 arrived at or before this boundary or (1) only through m−2. Release entire months as blocks. No within-month labels, preceding-hour counts, revised forecasts, partial batches or intra-month updates enter the panels.

The single model has 72 cells, local hour times weekday/Saturday/Sunday. Let n and s be valid training observations and positives in a cell. Forecast (s+0.5)/(n+1) in every target hour of that cell. Include the following predeclared scenarios, all using identical cells and pseudocounts.

| Release and training policy | First issue | Later panels |
|---|---|---|
| End of prior month, rolling | Through December 2018 | Through m−1 |
| One extra whole month, rolling | Through November 2018 | Through m−2 |
| Frozen at delayed commissioning | Through November 2018 | Same November cutoff throughout |
| Frozen at prompt commissioning, matched check | Through December 2018 | Same December cutoff throughout |

Holding each initial history fixed separates subsequent learning from the different first-issue training sets. The two rolling clocks have the same training set as their matched freeze on the first issue. Report summed pre-label Bernoulli log loss in nats per scenario, nats per 1,000 scored hours and a monthly/annual breakdown. Compare all six scenario pairs on identical hours and specifically report delayed rolling minus prompt rolling and matched frozen minus rolling. At p≥0.5 record alerts, false alarms and misses, including alert-on/off switches and positive/negative label counts among switches. This is an equal-unit descriptive action threshold.

Preserve per-month intended and settled coverage, history cutoff and counts, a deterministic panel digest and the source, protocol and code hashes. Independently rebuild panel probabilities and cutoff counts directly from the original CSV using grouped outcomes and check cumulative scores and action flips. The observed source acquisition time is the round-nine receipt in 2026. All issue and arrival times in this comparison are assumed.
