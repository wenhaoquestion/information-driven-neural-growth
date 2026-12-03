# Four-candidate specialist banks on chronological deployments

**Searching one of four slots reduced cumulative loss against the warm-selected four on all four deployments.** The gain on the fresh Italian CO series was 0.24 nat over 4,414 hours. The exhaustive bank still won there by 15.03 nats, or 3.41 nats per 1,000 cases, outside the registered tolerance of one. The literal width-growth policy lost to both fixed controls on that fresh stream. [All comparisons and work tables](RESULTS.md)

The candidate count fell from 45 to four per forecast and per update. Across 84,738 scored cases the three-served/one-shadow arm conducted 1,313 proposal reviews and made 62 replacements. It used 2,352–3,264 bytes of retained numerical arrays across the four deployments; the full bank used 20,440–28,456. The original vectorized full bank was faster in direct calls. Median forecast plus update took 22.43–23.08 μs per case, compared with 25.73–26.35 μs for the instrumented adaptive policy. [Work counters](results.json) · [Matched implementation timings](timing.json)

The registered primary comparison gives two route-level banks four candidate forecasts and four candidate updates per observed case. The adaptive bank initially serves the best three warm candidates and uses the fourth slot to search. The fixed comparator serves the best four warm candidates throughout. The exhaustive bank serves all 45. A second sparse arm starts by serving one warm expert, can expand to three and continues to search within the same four slots. All predictions use the same evolving FTRL baseline and the same router learned before deployment. [Protocol and cutoffs](PROTOCOL.md) · [Model interface and costs](INTERFACE.md)

| Stream | Evaluation status | Warm cases | Scored cases |
|---|---|---:|---:|
| I-94 traffic volume | Previously evaluated archive | 17,491 | 23,084 |
| Beijing PM2.5 | Previously evaluated archive | 2,033 | 39,724 |
| Jersey City trip starts | Previously evaluated archive | 17,540 | 17,516 |
| Italian hourly CO | Fresh retrospective archive registered before download | 3,257 | 4,414 |

The Italian data came from UCI dataset 360. The locked cut was September 1, 2004, and the outcome was CO ≥2.0 mg/m³. Its 4,414 cases extend through April 4, 2005. Timely access to the preceding hour's measurement is an assumption of this chronological replay. [Source, exclusions and independent workbook check](FRESH_SOURCE.md) · [Registration receipt](protocol_lock.json)

## Reading the results

The signed comparison in nats per 1,000 cases is 1,000 times the sum of paired log-loss differences divided by the number of scored cases. Negative values favor the named arm. The common brief defines approaching the full bank as an average excess of at most one nat per 1,000 cases. Each of the four deployments has its own denominator and outcome. [Loss, workload and latency tables](RESULTS.md) · [All months, route memberships and events](results.json)

Beijing's replacement path is sensitive to how the block likelihoods are summed. At two reviews on route 7, the outgoing specialists' scores agreed within 1.8 × 10⁻¹³ nat. The online policy recorded 7,037.1654 nats. An alternative reduction recorded 7,037.0074. Both beat the fixed four and the exhaustive bank. An independent reconstruction with the registered arithmetic order reproduced all 423,690 forecasts across the four streams within 2.41 × 10⁻¹². The fresh Italian result was unaffected. [Forecast and work audit](verification.json) · [Clean-process byte comparison](replay_receipt.json)

Candidate-work counts include shadow forecasts and reached-side updates. The incumbent is additional. Selection scans, proposals, mixture terms and numeric array bytes appear in each policy's accounting dictionary. Counts across different operation types and wall time are reported separately. The shared FTRL only receives one update per case. The acquisition of the warm tree and its search over 45 candidates is counted in each stream's shared warm-up record.

The timer encloses the actual forecast and update calls in the evaluator's process, including the head's input checks, routing, counter maintenance and reviews. It excludes common feature construction, loss accounting and disk I/O. Three sequential passes rotate call order and compare every prediction, structural event and work total. The `full_native` timing measures direct use of the original vectorized bank, with exact per-case forecast equality to the instrumented full arm. Retained bytes cover persistent NumPy buffers owned by each bank. Python objects, transient tickets and process overhead are outside that measure. [Timing results](timing.json) · [Scoring implementation](run.py)

## Reproduce

From the project root, use the existing environment. The first command rebuilds the four-stream results in a separate output directory. The frozen files include the numerical code, data editions and compressed Italian hourly inputs. With the raw Italian ZIP absent, the replay uses the verified hourly bundle. The second command independently checks the official ledgers. It uses the original Italian ZIP in the temporary cache; its download and verification commands are in the [source notes](FRESH_SOURCE.md).

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_06/evaluation/run.py --output-dir /tmp/growth-r06-replay
.venv/bin/python -B research/growth_coordination_20261120/round_06/evaluation/verify.py
```

Compare `results.json` and the four compressed ledgers byte for byte. Timing measurements vary across invocations and are stored separately. A ledger contains the original sample number, timestamp, label, fixed warm route, all five pre-update probabilities and the two adaptive policies' served widths before the label. The result file also records each scored month's loss, warm rankings, starting/final inventories and every admission's before/after sets.

The three replays of each deployment use immediate label feedback. All work described here is local to round six. [Implementation lock](implementation_lock.json) · [Reused-source validation](source_validation.json) · [Verification receipt](verification.json)
