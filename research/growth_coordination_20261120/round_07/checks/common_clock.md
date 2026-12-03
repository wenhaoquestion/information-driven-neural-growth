# Searching less while updating mixture weights equally often

All three served experts retain their offset posteriors. The bank replaces a resident under the registered evidence rule. Each policy mixes 5% prior weight back into its ensemble after every 64 visits to a route. This fixes the transition frequency across the two search schedules while allowing their memberships to diverge. It removes one source of ambiguity in comparing loss and search work. [Design recorded before the main ledgers](common_clock_protocol.md) · [Executable control](common_clock.py)

| Reused deployment | Dense / square loss, nats | Square minus dense, nats | Dense / square challenger pairs | Pairs saved | Common weight transitions |
|---|---:|---:|---:|---:|---:|
| I‑94 | 1,851.651 / 1,851.658 | +0.007 | 21,868 / 18,424 | 3,444 | 357 |
| Beijing | 7,015.496 / 7,015.837 | +0.342 | 37,612 / 24,736 | 12,876 | 619 |
| Jersey City | 2,279.163 / 2,279.146 | −0.017 | 16,812 / 13,926 | 2,886 | 271 |
| Italian CO | 1,282.932 / 1,282.932 | 0.000 | 3,786 / 3,786 | 0 | 66 |

One challenger pair means one forecast and one reached-side update. Each arm also pays three resident pairs plus an incumbent at every visit. On Beijing the loss premium was 0.00002652 nat per avoided challenger pair. The four replays give no conversion from these units to deployment money or latency. On Italian CO the two forecast digests, memberships, and cost ledgers were identical, as predicted by the route lengths. [Full precision, events and code fingerprints](common_clock.json)

The primary ledgers are now available. Their square-minus-dense gaps were +0.478, +7.613, −0.460 and 0 nats on I‑94, Beijing, Jersey City and Italian CO. Every admission feature, eviction, time and shadow count matched the corresponding common-clock arm. On Beijing, equalizing weight transitions reduced the gap from 7.613 to 0.342 nats at the same 12,876 saved pairs. This establishes sensitivity to the weight-update rule on this trajectory. The fixed-membership experiment answers a separate question, since a changed roster changes which predictions receive those weights. [Independent ledger reconciliation](lead_reconciliation.json)
