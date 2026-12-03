# A fixed predictor using every bit reverses the synthetic ranking

A single fixed logistic head using all 16 bits achieved lower mean loss than either search schedule in each synthetic regime. On the four historical streams, its 45-bit counterpart lost to both schedules every time. We chose this comparator after seeing the round-seven primary results, fixed its update rule before its first forecast, and used one configuration throughout. [Exploratory protocol](all_bits_protocol.md) · [Dated model freeze](all_bits_lock.json)

### Three synthetic regimes

Values are mean cumulative nats over 32 seeds, each with 16,384 scored visits. Differences are all-bits loss minus the named predictor's loss. Negative values favor all bits.

| Regime | All bits | Δ vs warm fixed four | Δ vs dense search | Δ vs intermittent search | Δ vs realized true-law predictor |
|---|---:|---:|---:|---:|---:|
| Lasting change | 7,529.62 | −2,705.27 | −589.13 | −897.03 | +177.36 |
| Recurring changes | 8,668.53 | −1,857.30 | −247.03 | −2,405.37 | +1,317.25 |
| Stationary | 10,401.51 | +65.72 | −456.82 | −475.29 | +93.30 |

All bits beat dense search on 32/32 lasting seeds, 22/32 recurring seeds and 32/32 stationary seeds. The recurring difference averaged −247.03 nats with a paired Monte Carlo interval of [−374.52, −119.54]. The four-bit head beat all bits on every stationary seed and on the seven lasting seeds in which warm selection had included the later signal. The simulator makes the underlying conditional log odds additive. Every new signal is already among this wider head's inputs, and its learning rate decreases as squared residuals accumulate. Its largest gap to the true law occurs under recurrence. [All seed-level losses and paired intervals](all_bits_synthetic.json)

The true-law predictor knows the active feature, switch time and coefficients. On the actual releases its mean losses were 7,352.26 nats for lasting, 7,351.28 for recurring and 10,308.21 for stationary. Enumerating the independent fair signs gives exact expected conditional-entropy totals of 7,370.95 for each changing regime and 10,302.59 for stationary. The changing regimes have the same number of active visits and the same distribution of effect sizes. [Oracle and per-seed values](all_bits_synthetic.json)

### Four historical streams

Every issued probability uses the original chronological FTRL base and fixed warm routing. The input, label and time checks pair each case with its registered round-seven forecast. These historical replays have immediate feedback.

| Stream | Scored hours | All 45 bits | Δ vs warm fixed four | Δ vs dense search | Δ vs intermittent search |
|---|---:|---:|---:|---:|---:|
| I-94 | 23,084 | 1,865.54 | +15.77 | +13.59 | +13.12 |
| Beijing | 39,724 | 7,261.57 | +210.38 | +245.74 | +238.13 |
| Jersey City | 17,516 | 2,302.27 | −8.15 | +23.13 | +23.59 |
| Italian CO | 4,414 | 1,317.33 | +22.39 | +34.33 | +34.33 |

The same 45-slope update underperformed both search policies on every real stream. The registered historical dictionaries differ from the simulator's independent fair bits. These results evaluate the one locked update rule and do not establish how tuning or regularization would affect a full logistic model. [Paired results and forecast hashes](all_bits_real.json)

### What the wider head costs

One synthetic route stores 16 slopes, one intercept and an accumulator in 144 numeric bytes. Every scored case reads 16 bits for forecasting, rereads 16 for ticket validation and updates 16 slopes, the intercept and the accumulator. Each seed-regime therefore uses 262,144 forecast bit reads and an equal number of validation reads. The analogous four-bit head uses 65,536 in each pass and 64 numeric bytes including its four feature IDs. The all-bits head uses implicit ordered indices, one sigmoid and no candidate selection. The synthetic harness materializes 16 source bits per case in either case. The 384 common warm visits supply 6,144 reads per pass for the full head. Candidate-bank experts with five-offset tables perform different numerical work per input bit.

On historical data, every warm leaf stores 376 bytes for 45 slopes, an intercept and the accumulator. Across the four datasets this is 1,880–2,632 numeric bytes excluding the shared router, FTRL state, Python objects and tickets. A forecast and its validating update each read 45 feature values. Commissioning routes and replays every warm case using the final warm tree, with no subset selection. The extra pass took 0.025–0.211 s for 2,033–17,540 warm visits. Single-pass mean forecast/update times after common routing were 6.20–6.24 / 5.71–5.73 µs per case. Shared warm tree fitting still scored the original 45 candidates. [Detailed warm and deployment charges](all_bits_real.json)

The generalized update exactly reproduced the original four-coordinate head on a held-out deterministic fixture. An independent vector implementation checked all 96 synthetic totals, all four real totals and the realized-oracle losses. [Verification receipt](all_bits_verification.json) · [Scoring implementation](all_bits_study.py)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_07/checks/all_bits_study.py synthetic
.venv/bin/python -B research/growth_coordination_20261120/round_07/checks/all_bits_study.py real
.venv/bin/python -B research/growth_coordination_20261120/round_07/checks/all_bits_verify.py
```
