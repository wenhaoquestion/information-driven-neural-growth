# What did the displaced nominee cost on its first possible field issue?

The four-cell nominee passed the review that the domain nominee failed once in 22 openings. This happened at Fremont on the prompt clock. Serving the already fitted four-cell nominee in September 2015 would have saved **3.556586 nats** on 216 withheld readings, or 0.016466 nat per reached reading and 0.000745 nat per valid reading across Fremont’s original 24-month audit. Each comparison uses the actual domain-direct history and the first month the decision could affect. Later forecasts under a two-nominee deployment are unknown. [Registered diagnostic](displaced_protocol.md) · [Full opening-level results](displaced_field.json)

| Site and clock | Openings | Different nominees | Different, with future service | Backup qualified with service | Reached / original valid | First-service gain, nats |
|---|---:|---:|---:|---:|---:|---:|
| Broadway delayed | 5 | 3 | 3 | 0 | 0 / 4,150 | 0 |
| Broadway prompt | 6 | 6 | 5 | 0 | 0 / 4,150 | 0 |
| Fremont delayed | 5 | 0 | 0 | 0 | 0 / 4,775 | 0 |
| Fremont prompt | 6 | 3 | 2 | 1 | 216 / 4,775 | +3.556586 |

Every review received its four releases. Each path’s last review had no subsequent service month. None of the four terminal reviews qualified for backup. Broadway retained its incumbent throughout. Delayed Fremont accepted its shared first nominee and had no later structural nominee. On both Broadway clocks all 87 busy, 4,063 quiet and one unknown audit reading fell outside the trigger. All 2,574 busy and 2,201 quiet Fremont readings fell outside it on delayed. On prompt Fremont, 2,435 busy and 2,124 quiet readings fell outside it. The gain per reached reading is undefined for the three empty cohorts. Assigning either possible label to Broadway’s missing reading leaves its first-service gain exactly zero on both clocks. [Source census](../evaluation/source/CENSUS.md) · [Audit and bounds](displaced_field.json)

### The May 2015 Fremont review

The domain nominee used two hour thresholds, 7 and 10. The four-cell nominee used hour ≥ 7 and weekday. Both were fitted on the same January–April releases. On May–August released labels, the domain nominee’s gains against the incumbent, refit, first stump and second stump were −59.376, −59.376, −58.259 and −36.092 nats. The four-cell nominee’s gains against its corresponding four comparators were +24.519, +24.519, +25.635 and +37.842. The factual arm kept its incumbent. In September the incumbent incurred 41.760286 nats and the skipped nominee 38.203700. Gains were +2.529044 on 139 busy readings and +1.027541 on 77 quiet readings. All 216 reached labels were known. [Fremont original issues](../evaluation/fremont/issues.jsonl.gz) · [Per-stage losses and closure decisions](displaced_field.json)

### Extra work

Each distinct extra fitted function needs one probability per intended hour in each forward review issue and a score on each released, known A label. Identical functions shared by the two nominees are counted once. The table charges all exposed reviews, including terminal reviews and failed gates. The one extra first-service forecast required a further 720 probabilities to price the September comparison.

| Site and clock | Displaced review issues | Extra function vectors | Extra probabilities | Extra known-label scores |
|---|---:|---:|---:|---:|
| Broadway delayed | 12 | 24 | 17,372 | 13,054 |
| Broadway prompt | 24 | 44 | 32,153 | 24,666 |
| Fremont delayed | 0 | 0 | 0 | 0 |
| Fremont prompt | 12 | 24 | 17,612 | 12,814 |
| Total | 48 | 92 | 67,137 | 50,534 |

Restricting the charge to displaced reviews with possible service gives 76 extra vectors, 55,429 probabilities and 41,850 released-label scores. The checker reads frozen fits from the original opening ranks, verifies the source hashes, first-due feedback, factual role and served forecasts, per-stage losses and factual closure decisions, then scores the alternative. The JSON includes the executable digest and per-opening cost and coverage. [Checker](displaced_field.py) · [Verification and costs](displaced_field.json) · [Original field contract](../evaluation/CONTRACT.md)
