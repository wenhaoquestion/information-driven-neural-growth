# Which interaction should get the next 64 labels?

On the independent 12-bit cube, choosing a pair from past forecast errors reduced subsequent log loss on all 24 seeds in each of three interaction regimes. The exact residual table had the lowest mean loss in all three. Both residual rankers found every generating interaction before the horizon. Blind schedules took longer and sometimes missed an interaction entirely. With a linear change or stationary data, the adapting main-effects model had the lowest mean loss. [Full comparison tables](results/tables.md)

## Registered result

Each seed supplied 384 warm rows and 12,288 scored visits to each of ten policies. The change began at scored visit 2,049. Entries below are mean cumulative natural-log loss per stream. The paired difference is compressed minus the inherited fixed 64-visit lexicographic schedule. A negative value favors compressed. The approximate 95% interval uses 24 independent seed differences within each law. The five laws reuse each seed's inputs, baseline probabilities and label uniforms.

| Generating change | Compressed | Lex64 | Paired difference [95% interval] | Compressed wins / ties / losses | Exact |
| --- | ---: | ---: | ---: | ---: | ---: |
| One pair, +1.8 | 5,722.06 | 6,282.57 | −560.50 [−694.32, −426.69] | 24 / 0 / 0 | 5,710.84 |
| One pair, +0.75 | 7,370.05 | 7,675.28 | −305.23 [−380.86, −229.59] | 24 / 0 / 0 | 7,361.18 |
| Two disjoint pairs, +1.2 and −1.2 | 6,281.98 | 7,044.58 | −762.60 [−899.68, −625.52] | 24 / 0 / 0 | 6,269.65 |
| Linear, +1.8 | 5,698.36 | 5,697.72 | +0.64 [−0.41, +1.69] | 10 / 2 / 12 | 5,697.77 |
| Stationary | 7,785.34 | 7,784.87 | +0.47 [−1.30, +2.24] | 9 / 3 / 12 | 7,784.73 |

The independently shuffled cyclic schedule incurred 530.2, 351.5 and 626.1 more nats than compressed on the strong, weak and two-pair laws. Its own contrasts with lex64 included zero on all five laws. The exact table improved on compressed by 11.2, 8.9 and 12.3 nats on the interaction laws. The three paired intervals for those improvements exclude zero. These comparisons distinguish the value of ranking past residuals from the value of the particular four-column projection. [Paired comparisons and absolute losses for every control](results/tables.md)

## Discovery and false admissions

A trained-use delay measures visits from onset until the first forecast served a generating pair with a nonzero coefficient. For two pairs, the clock stops when both have had such a forecast. Lines below divide by all 24 seeds. A stream that never reached that outcome stays below the endpoint. [Per-seed discoveries, admission clocks and censoring](results/seed_discoveries.csv)

![Cumulative share of seeds reaching trained use after signal onset, including misses at the horizon](results/discovery.png)

| Change | Compressed reached / 24, median delay | Exact | Permutation | Inherited lex64 | Inherited early |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strong pair | 24, 193 | 24, 129 | 24, 1,889 | 24, 2,017 | 24, 1,347 |
| Weak pair | 24, 481 | 24, 353 | 14, 4,033 | 19, 4,801 | 23, 2,290 |
| Both pairs | 24, 417 | 24, 385 | 22, 3,681 | 21, 4,161 | 23, 2,578 |

Medians in the table use only seeds that reached the outcome. On the two-pair law, lex64 admitted AB in 22 seeds and CD in 23, with both in 21. Compressed and exact admitted both in every seed. Fresh confirmation still allowed false admissions. On stationary streams compressed admitted 29 pairs across 24 seeds, compared with 21 each for exact and lex64, 19 for permutation, and 44 for early. Its mean loss was 2.23 nats above main effects alone; its penalty on the linear-change law was 1.69 nats. [Seed outcomes](results/seed_outcomes.csv)

Across all laws the inherited calendars spent 12,864 (lex64) and 32,535 (early) scored visits revisiting resident pairs. The three new schedules skipped ineligible pairs within the nomination computation and consumed zero visits in that state. The early policy ended 91 streams with unfinished active probes totaling 1,780 labels. The 12,288-visit horizon aligned exactly with the full 64-visit windows of the other schedules. The archive retains any new candidate nominated at the final update with no exposure. Candidate-count histograms include the common opener. On the strong-pair law the compressed counts were 24 openings at 66 available candidates, then 723 nominations at 65, 2,035 at 64, 1,314 at 63 and 475 at 62. [Full events, eligible pools and partial windows](results/controlled.json)

## Fixed alternatives and decisions

On the strong-pair law the fixed rank-one model averaged 5,847.73 nats, compared with 5,936.57 for all 66 explicit pairs and 5,722.06 for compressed. One edge has an exact rank-one representation, so its observed shortfall depends on the frozen initialization, warm exposure, optimizer and finite horizon. On two disjoint edges the factor averaged 7,425.42 nats, compared with 6,501.78 for exhaustive pairs and 6,281.98 for compressed. Four nonzero endpoint factors also create cross-pair coefficients, so rank one cannot represent the specified two-edge logit exactly on the full cube. All ten alternatives, including the adapting linear model, warm-selected four and supplied base, appear in the absolute-loss table. [Factor optimizer](FACTOR.md) · [All absolute losses](results/tables.md)

Changes in log loss also changed actions. On the two-pair law the mean absolute probability difference between compressed and lex64 was 0.0911. At threshold 0.50, compressed triggered 147,242 alarms and lex64 triggered 147,357 among 294,912 forecasts with 147,367 positive outcomes. Compressed crossed upward relative to lex64 on 18,999 visits and downward on 19,114. False alarms fell from 45,622 to 38,188, and misses fell from 45,632 to 38,313. The exported action tables retain both outcome denominators and the 0.20, 0.50 and 0.80 decisions for every arm. [Seed-level action tables](results/seed_actions.csv)

## Computation and storage

At width 12 the actual compressed implementation used more persistent array storage than the exact table. It stored 384 bytes of fixed sketch signs and 384 bytes of running sketch values. Exact stored 528 bytes of residual scores. Both stored 1,056 bytes of explicit pair IDs and a 66-byte eligibility mask. On the strong-pair streams their mean peak numeric array footprints, including the served model and evidence, were 2,090 and 1,844 bytes. All four growth seats are permanent. The inherited synthetic calendars use their implicit full-cube order for the registered timing and memory measurement. The filtered dictionary on the independent cube contains exactly the same 66 pair IDs. [Lifetime work by seed and arm](results/lifetime.json)

A supplemental replay materialized the allowed table for lex64 and early on every stream. All 2,949,120 probabilities, both evidence paths, candidate IDs, 61,861 closures and unfinished windows matched the registered runs exactly. The explicit table added 1,056 bytes per head. Strong-pair mean peak bytes became 1,252 for lex64 and 1,259 for early. All other native work counts agreed. The receipt records both analysis pins. The supplemental checker initially compared early closure records before the archived counterfactual annotations were reconstructed, then applied the original frozen evidence scorer and reran all paths. [Filtered replay, per-seed work and timings](results/explicit_filter_replay.json)

Strong-pair means per seed include 582,144 sketch projection terms, 582,144 outer products and 582,144 sketch coordinate updates for compressed, plus 96,489 dot-product terms for decoding. Exact updated 776,512 pair scores and computed the corresponding signed feature products. Warm-selected four incurred 126,720 pair-offset evidence additions in its warm selection pass, followed by an independent warm fit. The exhaustive control computed 836,352 served pair products and coefficient updates over its lifetime. The factor accumulated 152,064 coordinate updates and an equal number of terms in each of its two factor dot products. Its 304 persistent bytes include 104 bytes of optimizer state. The work ledger keeps these operation families separate.

On a separate constrained two-route, 12-bit fixture with 384 warm and 1,536 scored rows, the median forecast/update times were 14.87/15.84 µs for compressed, 18.39/18.99 µs for exact, 17.28/13.90 µs for lex64, 9.52/8.95 µs for exhaustive, and 8.73/13.30 µs for the factor. The maximum traced temporary allocation above both call endpoints during a nomination update was 7,852 bytes for compressed, 996 bytes for exact and 210 bytes for permutation. Three rotated serial passes and a separate memory run reproduced identical forecasts and counts. Fixture timings include ticket validation and host load. Each scored seed has separate warm, forecast and update measurements. [Timing and allocation scope](timing.json)

## Reproduction

The numerical model, two independent fixtures and their source were locked first. The full controlled generator, protocol, arms, timing code and analysis plan were then hashed before scoring. Both reference suites also passed from a freshly extracted copy of the portable archive. The separate historical evaluation's implementation lock has identical hashes for both new forecasting modules and the nomination fixture. Its archived API text is the exact prefix of the final API before the bundle-instructions section. [Portable numerical package](shared_model.zip) · [API and fixture instructions](API.md) · [Model lock](model_lock.json) · [Study freeze](freeze.json) · [Study protocol](PROTOCOL.md)

The independent checker rebuilt all 120 input streams and all 600 search paths. All nominated IDs and admissions agreed. It recomputed losses and actions for 14,745,600 issued probabilities and independently refit each of the nine learned policies on seed 91000 under all five laws. The largest refit probability difference was 7.78×10⁻¹⁶. The largest absolute discrepancy in an arm's cumulative loss was 3.64×10⁻¹² nats. Blockwise and streaming arithmetic occasionally differed by one unit in the twelfth decimal of a winning score and always selected the same pair. [Independent verification receipt](ledger_verification.json)

Use the project layout from a separate copy to replay the full result. The registered driver writes artifacts to its local results directory. The original run used Python 3.12.14, NumPy 2.3.5 and six workers. From this directory, run the following using the project Python environment.

```sh
python -B study.py 6
python -B check_ledgers.py
python -B lifetime.py
python -B report_tables.py
python -B plot_discovery.py
```

To recheck the explicit-dictionary supplement, run `python -B explicit_filter_replay.py run` in a fresh copy of the published results. Its pin includes the exact original JSON bytes, including the original wall-clock measurements.

The five NPZ files in `results/` store the warm and scored inputs, all served probabilities, search logits, nominees, prelabel shadow probabilities and per-label evidence. Seed-level test and nomination events, elapsed times and open final windows accompany those arrays in the controlled JSON. It also stores each array archive's SHA-256 digest. The [delivery manifest](delivery.json) covers the final report, portable API, ledgers, derived exports and independent receipts. [Strong pair](results/parity18.npz) · [Weak pair](results/parity075.npz) · [Two pairs](results/two_edges.npz) · [Linear change](results/linear18.npz) · [Stationary](results/stationary.npz)
