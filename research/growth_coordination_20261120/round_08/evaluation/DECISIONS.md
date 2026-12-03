# What changed at a 50% alert threshold?

An alert predicts the archive event at an issued probability of at least 0.5. A corrected decision is a case where only growth was correct. An added error is a case where only the comparator was correct. The net counts give false alarms and misses equal weight. A common threshold makes the decisions comparable within each archive. Domain-specific costs could produce a different ordering.

| Archive | Comparison with growth | Corrected decisions | Added errors | Net extra errors |
|---|---|---:|---:|---:|
| I-94 traffic | Main | 0 | 3 | +3 |
| I-94 traffic | Supervised fixed four | 53 | 75 | +22 |
| I-94 traffic | All 990 pairs | 346 | 156 | -190 |
| I-94 traffic | Prior four-bit additive | 87 | 85 | -2 |
| Beijing PM2.5 | Main | 1 | 2 | +1 |
| Beijing PM2.5 | Supervised fixed four | 48 | 40 | -8 |
| Beijing PM2.5 | All 990 pairs | 1,458 | 411 | -1,047 |
| Beijing PM2.5 | Prior dense common-clock | 81 | 187 | +106 |
| Jersey City trips | Main | 1 | 2 | +1 |
| Jersey City trips | Supervised fixed four | 19 | 22 | +3 |
| Jersey City trips | All 990 pairs | 456 | 212 | -244 |
| Jersey City trips | Prior full bank with sharing | 145 | 161 | +16 |
| Italian CO | Main | 0 | 0 | +0 |
| Italian CO | Supervised fixed four | 27 | 23 | -4 |
| Italian CO | All 990 pairs | 223 | 124 | -99 |
| Italian CO | Prior full bank with sharing | 114 | 114 | +0 |

## First changed alert relative to the fitted main head

These are the earliest disagreements in chronological order. A small change in probability can precede the first changed alert. The two heads each continued training on every observed label.

| Archive | Source timestamp | Route | Route visit | Main probability | Growth probability | Observed event |
|---|---|---:|---:|---:|---:|---:|
| I-94 traffic | 2017-12-26 12:00:00 | 8 | 5,392 | 0.506519 | 0.499461 | 1 |
| Beijing PM2.5 | 2012-05-22 03:00:00 | 7 | 4,045 | 0.484329 | 0.505159 | 0 |
| Jersey City trips | 2022-03-12 00:00:00-05:00 | 11 | 530 | 0.514995 | 0.491804 | 0 |
| Italian CO | No decision differed | — | — | — | — | — |

The primary outcome remains cumulative log loss over every issued forecast. [Registered outcomes](PROTOCOL.md) · [Threshold selection](registration/OUTPUT_NOTES.md) · [Archive results](RESULTS.md)
