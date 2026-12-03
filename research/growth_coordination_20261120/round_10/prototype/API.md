# Round 10 shared numerical interface

Import `commission` from `nomination_head.py` after putting this directory on `sys.path`. It uses the checked-in Round 7–9 numerical dependencies listed in the model lock. Python and NumPy suffice. The independent fixture and the model lock live alongside this document.

```python
head = commission(width, routes, warm_rows, mode, allowed_pairs=allowed)
for route, q, bits, y in scored_rows:
    probability, ticket = head.forecast(route, q, bits)
    head.update(route, q, bits, y, ticket)
work = head.accounting()
```

`width` is an integer of at least two. Route IDs are distinct integers, `q` is the interior parent probability, `bits` are a length-width vector of 0/1, and `y` is 0 or 1. Warm rows have the same four fields. The caller owns routing, transforms, row order and label latency. Each ticket binds this head, global update step, route, base and signed features. Consume the issued probability prior to passing its label to `update`.

`compressed`, `exact`, `permutation`, `lex64` and `early` take an optional route-to-pairs mapping containing exactly the supplied routes. Each list consists of distinct lexicographically increasing zero-based `(i,j)` with `i<j`. An empty list is representable. Without a mapping the full pair universe is used. `linear`, `fixed4`, `full` and `factor` use their native full inputs, with `allowed_pairs=None`. The untrained base control uses `q` directly.

Each search ticket exposes `eta`, `probability`, `candidate_pair`, `shadow_probability` and `alternative_logits`. `window(route)` gives current age, candidate, cumulative log evidence and route visits. `last_test`, `last_review` and `last_event` retain the most recent closure, non-abandoned closure and admission respectively. Match `step` to the just-completed global update before logging. The three new modes also expose `last_nomination` with global `step`, `route`, `route_visit`, `pair`, `eligible_count` after the prior-pair exclusion, and `score` (the rounded absolute ranking value, absent as `None` for a blind choice). Commission openings occur at step zero on every nonempty route and are available via the route's window. A closure at the final observed label may nominate a fresh candidate with zero exposure. `partial_windows` counts only windows with positive exposure.

## Frozen chronology and arithmetic

The three new schedules start with the first eligible lexicographic ID. Each tests exactly 64 fresh local labels. Each forecast serves the current coefficients. Each update first trains those coefficients with the original joint scalar AdaGrad step, then incorporates the label into its own nomination statistic using its served pre-label residual and into the current five-component cold evidence. Admission at `log E₅ >= log(10)` appends a zero coefficient after the 64th incumbent update. The next local forecast may use the new ID with weight zero. Its label first trains that coefficient. Evidence for any next nominee starts at zero irrespective of the ranking score. Each new schedule stops after four admissions or exhaustion of its allowed list.

The compressed route matrix has four float64 sign columns, using Python `Random(910271+route)` in row-major order and `2*getrandbits(1)-1`. From zero `H`, apply `H ← (1−ρ)H + ρ(y−p)[z(zᵀS)−S]` with float64 `ρ = -expm1(-log(2)/256)`. Decode a pair by the absolute value of `(Hᵢ·Sⱼ+Hⱼ·Sᵢ)/8`. Exact follows the same decay with target `(y−p)zᵢzⱼ` and retains and updates every entry of the fixed allowed table on every active local label, including the last one. Each arm uses its own issued probabilities. Rank magnitudes after NumPy rounding to 12 decimal places, then take the first maximum in lexicographic ID order.

Permutation uses Python `Random(912271+route).shuffle` on the lexicographic table indices. After the common opener, scanning starts at position zero of that fixed permutation. The cursor resumes after each selected entry and wraps. All three new modes remove residents and omit the previous nominee whenever another unserved pair exists. These exclusions cost computation without consuming extra labels. The inherited `lex64` and `early` keep their Round 9 resident-skip blocks, thresholds and evidence resets. Main-only, warm-selected four and exhaustive controls call the Round 8 numerics directly. The rank-one factor fits from the first warm row using its own served residual and simultaneous updates. Its initialization and exact optimizer are given in [FACTOR.md](FACTOR.md).

## Evaluation fixtures

`shared_model.zip` preserves the project-relative import layout and contains the numerical dependencies, this contract, a SHA-256 manifest and both reference tests. Extract to an empty directory, then run the following from its root with Python 3.11+ and NumPy.

```sh
python -B research/growth_coordination_20261120/round_10/prototype/test_nomination.py
python -B research/growth_coordination_20261120/round_10/prototype/test_factor.py
```

`nomination_fixture.json` gives the independent reference paths and closure checkpoints for a deterministic interleaved stream. The `reference_fixture` object in `factor_verification.json` gives the initial vector and the prelabel predictions and postlabel parameter/optimizer arrays for three labeled examples. `model_lock.json` identifies the exact numerical sources and fixtures. The synthetic study protocol and full benchmark source have their own freeze.
