# What four expert slots buy after commissioning

A bank that enlarged its served set from one to as many as three experts used four candidate forecasts and four candidate updates per case, including every shadow. Its loss came within the registered tolerance of the full 45-expert bank on each of the three reused deployments. It missed on the Italian CO stream, a historical archive registered before download. The original vectorized full bank ran faster on all four. Growing the served set reduced the number of candidate calculations and the amount of model state, while adding search work. These results support retaining the full bank for the current trial. [Frozen evaluation](evaluation/PROTOCOL.md) · [Complete score ledger](evaluation/results.json) · [Timing](evaluation/timing.json)

## Forecast loss

Each entry is cumulative binary prequential log loss in nats. Lower is better. “Rotate” serves three candidates and uses the fourth slot exclusively for challengers. “Grow” starts with one served and three challengers, converts slots to serving until three are served, then permits replacements. “Admit once” serves three, retains their entire mixture on first admission, and stops searching on that route. All three pay for four reached candidate forecasts and four updates on every case. The tree partition stays fixed. The additive head selects four complementary bits using warm labels and fits their joint logit correction. Its four slopes have different computational costs from the five-offset bank experts. [Serving rules](prototype/API.md) · [One-time admission](checks/lead_protocol.md) · [Additive comparator](checks/fixed_protocol.md)

| Deployment | Cases | Bare FTRL | Full 45 | Warm fixed four | Fixed additive | Rotate | Grow | Admit once | Grow minus full, nats/1,000 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| I‑94 | 23,084 | 1,867.574 | 1,862.954 | 1,863.494 | **1,849.778** | 1,861.184 | 1,854.171 | 1,863.706 | −0.380 |
| Beijing | 39,724 | 7,083.099 | 7,049.338 | 7,071.237 | 7,051.185 | 7,037.165 | **7,032.176** | 7,045.878 | −0.432 |
| Jersey City | 17,516 | 2,295.469 | **2,284.267** | 2,313.276 | 2,310.422 | 2,290.314 | 2,285.259 | 2,296.484 | +0.057 |
| Italian CO | 4,414 | 1,292.067 | **1,269.104** | 1,284.379 | 1,294.938 | 1,284.137 | 1,286.823 | 1,283.094 | +4.014 |

The threshold was +1 nat per 1,000 cases. The strongest fixed candidate differed by stream. On I‑94 the four-bit additive head beat grow by 4.393 nats, or 0.190 per 1,000, and was cheaper to serve. In Beijing grow beat the best fixed candidate, the full bank, by 17.162 nats. On Jersey City grow trailed full by 0.992 nat. On Italian CO grow trailed full by 17.718 nats and also lost to warm fixed four. Rotation beat the warm fixed four on all four streams, with only a 0.242-nat gain on Italian CO. These are four chronological paths. The first three were known to the project, and the Italian replay assumes timely access to last hour's CO observation. [Comparator scores](checks/fixed_results.json) · [Italian data and exclusions](evaluation/FRESH_SOURCE.md)

## Search, updates, memory and latency

The full bank uses 45 candidate pairs per case and performs no deployment search. Grow uses four pairs, allocating between one and three to shadow work. All heads share an additional incumbent where applicable, the already-fitted router, and the FTRL feature processing. The full 45-feature warm search was still paid. Counting both commissioning history and deployment cuts the candidate-update saving from 91.1% during deployment alone to 51.8% on I‑94, 86.7% on Beijing, 45.5% on Jersey City and 52.4% on Italian CO. [Work and memory audit](checks/resource_audit.md)

| Deployment | Grow shadow forecasts and updates, each | Reviews | Actual width increases / later replacements | Grow / full peak numerical bytes | Grow / native full µs per forecast plus update |
|---|---:|---:|---:|---:|---:|
| I‑94 | 44,458 | 357 | 6 / 12 | 2,760 / 24,448 | 25.77 / 22.55 |
| Beijing | 51,120 | 619 | 8 / 12 | 2,336 / 20,440 | 25.84 / 22.73 |
| Jersey City | 38,604 | 271 | 11 / 7 | 3,240 / 28,456 | 26.31 / 23.08 |
| Italian CO | 11,726 | 66 | 4 / 0 | 2,744 / 24,448 | 25.58 / 22.43 |

Peak bytes cover retained numerical arrays. Wall time covers the head's forecast and update calls, excluding shared feature creation and FTRL. Each latency is the median of three summed per-pass means on this runtime. The full bank's audited wrapper ran at 39–40 µs per case; removing its Python validation and counter overhead produced identical probabilities at 22–23 µs. This reverses the apparent speed ranking. The additive comparator also requires warm supervised selection and access to past rows. [Per-phase timing samples](evaluation/timing.json) · [Additive commissioning and timing](checks/fixed_results.json)

## What was independently verified

I integrated the actual block likelihoods and reconstructed the work counts on all four deployments. On I‑94, rotation incurred 1,861.183691 nats using 92,336 candidate forecasts and the same number of candidate updates. Full incurred 1,862.953983 with 1,038,780 of each. I also rescored all four main ledgers from their issued probabilities and labels. Two effectively tied Beijing eviction decisions depended on floating-point summation order. Using the production tie choices reconciled the batch loss; the conclusion was unchanged. The once-admitted mixture has a pathwise bound of ln 2 per opened route versus continuing its original three residents, with the fourth slot charged throughout. [Independent check and bound](checks/lead_verification.md)

In the 16-seed controlled study, a concentrated new signal made rotating save 521.50 cumulative nats per 3,072 visits against warm fixed four. It still trailed the full synthetic 16-candidate bank by 27.71. With no new signal, rotation lost 35.02 against warm fixed four, and it evicted the true warm feature on 15 of 16 paths. A hidden-feature calculation explains one limit: on a particular fair-bit construction the delayed admission rule has at least 33.98 nats of expected excess over full across 3,072 visits. That bound has specific information-access assumptions. [Synthetic results](prototype/README.md) · [Assumptions and proof](theory/OBSTRUCTION.md)

The two December prospective forecast files retain their issuance SHA-256 fingerprints. No December outcome was used here. The next independent experiment varies how frequently the learner pays to examine an inactive expert, with a recurring signal to measure the cost of missing it between searches. [Round seven](../round_07/BRIEF.md)
