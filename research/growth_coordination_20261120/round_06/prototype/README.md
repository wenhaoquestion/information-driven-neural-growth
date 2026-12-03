# What four candidate slots bought

Reserving one of four slots for discovery saved **521.50 nats per 3,072 visits** against a warm-selected fixed bank when one new feature became strongly predictive. The same rule cost **35.02 nats** when the warm relationship persisted unchanged. The 16-candidate full bank had lower mean loss than the adaptive bank in all three cases. The adaptive bank came within the registered 0.001 nat/visit tolerance only in the diffuse case. [Frozen protocol](PROTOCOL.md) · [Full results and seed-level forecasts' hashes](results.json)

## Forecast comparison

Each cell is the mean across 16 prespecified seeds. Each seed supplied 384 warm observations and 3,072 scored visits. All arms saw the same bits and exogenous base probability before each label. The unit is cumulative binary log loss in nats. In the signed differences, a negative value favors the adaptive bank.

| New signal | Adaptive | Warm-fixed | Full | Bare base | Adaptive − fixed | Adaptive − full | Adaptive − full per 1,000 visits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Selective | 1,529.77 | 2,051.27 | 1,502.06 | 2,127.11 | −521.50 | +27.71 | +9.019 |
| Diffuse | 2,111.92 | 2,111.26 | 2,111.32 | 2,113.68 | +0.66 | +0.60 | +0.195 |
| No new signal | 2,011.11 | 1,976.09 | 1,977.48 | 2,080.01 | +35.02 | +33.63 | +10.948 |

The adaptive-minus-fixed differences per 1,000 visits were −169.759, +0.216 and +11.399, respectively. The approximate paired 95% intervals for the **cumulative** differences were [−646.62, −396.37], [−4.09, +5.42] and [+20.82, +49.22] nats. They describe variation across synthetic seeds. The descriptive full-bank tolerance applies to the mean difference. [Results for all 48 seed and condition pairs](results.json)

The fixed selection retained the genuinely predictive warm feature on all 16 seeds. In the selective case, it also happened to include the emerging feature twice and won both of those runs. The adaptive bank admitted the emerging feature on every seed, first doing so after 192 to 960 labels (median 672), and beat fixed on the other 14 seeds. In the diffuse case it won four seeds. In the stationary case it won one, evicted the genuine warm feature at least once on 15 seeds, and finished with it on ten. The simulated stationary process retained a genuine relationship throughout. [Per-seed membership and admission histories](results.json)

## Selection and work

Each warmed leaf ranks all candidates by the integrated likelihood of their two side-specific offset tables using warm labels. Both sparse arms select from this ranking before deployment. Fixed serves four warm-selected experts. Adaptive initially serves the first three and tests the fourth outside the forecast mixture. Every 64 visits to a route, a challenger can replace its weakest served expert with a log-likelihood advantage of at least ln(10). Its side posteriors carry over, the served mixture prior restarts, and the search slot rotates to a freshly initialized challenger. The adaptive bank keeps three served experts and one search slot regardless of how many replacements occur. Each change can first affect the following visit. [Public interface and reset rules](API.md) · [Implementation](cost_bank.py)

| Measured per 3,072-visit, one-route run | Adaptive | Warm-fixed | Full |
| --- | ---: | ---: | ---: |
| Candidate component forecasts | 12,288 | 12,288 | 49,152 |
| Candidate selected-side updates | 12,288 | 12,288 | 49,152 |
| Of these, shadow-only forecasts / updates | 3,072 / 3,072 | 0 / 0 | 0 / 0 |
| Incumbent forecasts / updates | 3,072 / 3,072 | 3,072 / 3,072 | 3,072 / 3,072 |
| Mixture terms evaluated / updated | 12,288 / 12,288 | 15,360 / 15,360 | 52,224 / 52,224 |
| Reviews | 48 | 0 | 0 |
| Retained NumPy array bytes | 528 | 504 | 1,624 |

The shared warm fit made 6,144 candidate and 384 incumbent updates and retained 1,320 bytes of sufficient statistics. At commissioning each sparse policy read 160 warm offset entries and made four selection scans across 16 candidates. During deployment adaptive also made 12,288 block-score additions and 48 reviews per run. The mean numbers of admissions were 2.19 selective, 3.63 diffuse and 2.06 stationary. The results include membership checks, score resets, admission writes and route decisions. The fixed bank spends its entire four-slot budget serving candidates. A fifth served feature would require a fifth forecast and a fifth update on every visit. [Operation counts](results.json)

The independent two-route audit timed 2,048 visits with 12 candidate features. Median forecast/update times in microseconds per visit were 14.98/10.01 for adaptive, 15.08/9.52 for fixed and 16.88/11.03 for the full bank through the common interface. The original full bank called directly took 11.99/5.56 and was fastest on this fixture. The interface checks inputs and tickets and records work. Times apply to this Python/NumPy runtime and dictionary size. The audit also distinguishes retained NumPy buffers from reachable Python-object bytes. [Timing samples, memory scope and runtime](audit.json)

## Reproduction

The freeze records the model, public interface, shared brief, protocol, study driver and original full-bank source before scoring the registered seeds. All 48 seed and condition pairs replayed twice with identical forecast digests, memberships, work and losses. Eight unit tests include saturated-arm parity against the original bank and the first admission after 64 labels. An independent batch likelihood calculation reproduced the full-bank loss on the two-route fixture to 4.55 × 10⁻¹³ nat. [Source freeze](freeze.json) · [Unit checks](unit_checks.json) · [Independent audit](audit.json)

From the project root:

```sh
d=research/growth_coordination_20261120/round_06/prototype
.venv/bin/python -B "$d/test_cost_bank.py"
.venv/bin/python -B "$d/study.py"
.venv/bin/python -B "$d/audit.py"
```

The study verifies the source hashes and checks the reproduced deterministic result against the stored file. The audit records new machine timings each time it runs.
