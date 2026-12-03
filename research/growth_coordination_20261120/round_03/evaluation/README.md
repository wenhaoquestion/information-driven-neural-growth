# Fresh search epochs cost 0.4142 nats on Jersey City in 2020

Across **8,782 eligible deployment hours**, the recurring-epoch shared-prior policy incurred **1,693.4299 nats**, versus **1,693.0157** for the lifetime policy. The registered epoch-minus-lifetime difference was **+0.414202 nats**, or +0.00004716 per hour. Resetting once and freezing routing both achieved 1,692.7368. The fixed candidate bank specified in the common brief achieved the lowest loss, 1,660.5532. [Preregistered protocol](PROTOCOL.md) · [Shared brief at registration](registration/BRIEF.md) · [Full results](results.json)

The target was at least 40 recorded starts in the Jersey City archive during the next hour. All three detectors shared the 2019 commissioning tree, the live FTRL base, a 32-leaf cap and 45 search candidates. Their shared-prior forecasts weighted frozen, hard and local paths with prior masses 1/4, 1/4 and 1/2. Only search memory and the epoch spending rule varied. [Model contract](../prototype/API.md)

| Search policy | Hard loss | Local loss | Global loss | Shared-prior loss | Mean shared-prior loss | Leaves at cut → end |
|---|---:|---:|---:|---:|---:|---|
| Lifetime | 1,721.6786 | 1,692.7237 | 1,693.4299 | 1,693.0157 | 0.192782 | 4 → 7 |
| Reset once | 1,692.7368 | 1,692.7368 | 1,692.7368 | 1,692.7368 | 0.192751 | 4 → 4 |
| Recurring epoch | 1,713.0449 | 1,693.4299 | 1,693.4299 | 1,693.4299 | 0.192830 | 4 → 5 |

| Continuously learning baseline | Cumulative loss | Mean loss |
|---|---:|---:|
| Frozen routing and leaf calibration | 1,692.7368 | 0.192751 |
| Fixed-architecture online logistic (FTRL) | 1,675.3500 | 0.190771 |
| Fixed candidate bank (secondary) | 1,660.5532 | 0.189086 |

Epoch search saved 8.6337 nats on the hard component relative to lifetime search. The shared-prior comparison went the other way. Epoch shared-prior cost 0.6931 nats over frozen or reset-once, 18.0800 over FTRL and 32.8767 over the fixed candidate bank. The latter evaluates all 45 one-step partitions already warmed at each deployment leaf. Its lower loss required 403,972 component forecasts but no new routing leaves. [Per-hour probabilities for all 15 paths](predictions.csv.gz)

## Promotions, calendar timing and cost

| Detector | Triggering local date/time | Deployment leaf / promoted node | New predicate | Search visits | Log evidence / threshold | Final child weight |
|---|---|---|---|---:|---:|---:|
| Lifetime | Mar 7 09:00 | 4 / 4 | Hour ≥18 | 1,377 | 10.745 / 10.674 | 0.753248 |
| Lifetime | Jun 6 22:00 | 5 / 5 | Hour ≥18 | 1,764 | 10.787 / 10.674 | 1.75 × 10⁻⁷ |
| Lifetime | Jun 25 13:00 | 5 / 9 (nested) | Hour ≥10 | 115 | 11.916 / 11.878 | 2.53 × 10⁻⁷ |
| Epoch | Jun 25 10:00 | 5 / 5 | Hour ≥10, epoch 4 | 282 | 13.762 / 13.669 | 1.51 × 10⁻⁹ |

The reset-once detector opened zero splits. The four trained routes accounted for the entire primary difference. Leaf 4 (fewer than 30 prior starts or missing lag, hour ≥6) contributed +0.8445 nats. Leaf 5 (30–59 prior starts) contributed −0.4303; the other two leaves tied. The first lifetime split preceded the March 21 order. Epoch shared-prior lost 0.1728 nats versus lifetime over the 1,940 hours before the order took effect and 0.2414 over the remaining 6,842. Those periods describe forecast history and cannot identify a physical change onset or its cause. [New Jersey order, paragraph 26](https://www.nj.gov/infobank/eo/056murphy/pdf/EO-107.pdf) · [Monthly and disjoint route results](results.json)

| Detector | Candidate-side updates | Cut / recurring clears | Search bytes zeroed | Extra parent forecast/update pairs | Final counted numeric bytes |
|---|---:|---:|---:|---:|---:|
| Lifetime | 395,190 | 0 / 0 | 0 | 4,421 | 32,888 |
| Reset once | 395,190 | 4 / 0 | 18,336 | 0 | 18,872 |
| Epoch | 395,190 | 4 / 29 | 151,272 | 1,187 | 23,544 |

Every search engine processed 45 candidate sides on every eligible deployment label. The byte counts cover hard-tree NumPy buffers, retained-parent offsets and gate/shared-prior log odds. They exclude Python objects, FTRL, epoch-index integers and transient arrays. The fixed bank processed 395,190 predictive candidate-side updates and held 16,032 bytes of per-leaf bank arrays plus 400 bytes for common indices/offsets. Its operations are serving work. Frozen routing performed zero candidate searches. [Counters and score checks](score.py)

## Coverage and verification

All 24 official files are accounted for. A pre-scoring audit found 13,451 repeated October 2020 records in the September archive, verified identical field for field with exactly one native October copy. The registered source amendment kept the native copies. After that correction there were 728,298 native-month starts over both years. Sixteen fell in ambiguous fall-back hours. The 8,758 eligible 2019 hours contained 404,939 starts. The 8,782 eligible 2020 hours contained 323,343 starts, including 510 hours with zero starts and 3,077 positive target hours. The two ambiguous fall-back physical hours were excluded per year. The previous-hour count was missing once in 2020. [Provenance](PROVENANCE.md) · [Source correction](SOURCE_AMENDMENT.md)

The evaluation assumes the previous hour's finalized count is available at forecast time. On a completion-only feed, 91,708 qualifying 2020 trips were still open at the end of their start hour, and 4,022 of the 8,781 available previous-hour categories would differ. The lead's simultaneous interval for the cumulative conditional expected epoch-minus-lifetime loss covers both signs. The registered loss difference is exact for the offline replay. [Availability and uncertainty audit](../checks/DATA_AUDIT.md)

The independent verifier reaggregated all 24 ZIPs, reconstructed the proposal schedules and all 15 hourly probability paths, and matched every prediction within 7.75 × 10⁻¹³. A separate run reproduced the compressed prediction ledger and JSON scores byte for byte. [Verification receipt](verification.json) · [Source manifest](data/source_manifest.json)

```sh
r=research/growth_coordination_20261120/round_03/evaluation
.venv/bin/python -B "$r/source.py" --cache /tmp/growth-jersey-city-2019-2020
.venv/bin/python -B "$r/run.py"
.venv/bin/python -B "$r/verify.py" --raw-dir /tmp/growth-jersey-city-2019-2020
```

The cached operator archives can be rebuilt by the first command. The second and third commands can use the shipped hourly counts offline; omit the verifier's `--raw-dir` for an aggregate-only reconstruction. [Driver](run.py) · [Verifier](verify.py)
