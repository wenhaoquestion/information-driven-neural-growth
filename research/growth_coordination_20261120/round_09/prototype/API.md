# Early rejection and route-specific pair dictionaries

```python
from pair_dictionary import build_dictionary
from stop_head import commission

# Input grids come from the known predicate map and frozen warm router.
allowed, filter_receipt = build_dictionary(width, feasible_by_route)
head = commission(width, routes, warm_rows, mode="early", allowed_pairs=allowed)
for route, base, bits, label in deployment_rows:
    probability, ticket = head.forecast(route, base, bits)
    head.update(route, base, bits, label, ticket)
    test = head.last_test       # newest completed candidate test
    admission = head.last_event
report = head.accounting()
```

`stop_head.commission(width, routes, warm_rows, mode, *, allowed_pairs=None)` accepts the round-eight chronological warm tuples (route, pre-label base, binary features, label). Both search arms start with the same warm main-effects-only fit and zero pair coefficients. Set `mode="fixed64"` to reproduce the original 64-visit growing search, or `mode="early"` to enable early rejection. Omit `allowed_pairs` for the implicit full lexicographic dictionary. For an explicit dictionary supply exactly one ordered list of unique lexicographically increasing (i,j) pairs per route, 0≤i<j<J. An empty list disables search on its route. Once admitted, pairs remain resident. The capacity is the smaller of four and the route's number of eligible pairs. The baseline, served predictor, scalar AdaGrad update and warm initialization are those of round eight. Modes `"linear"`, `"fixed4"` (warm-supervised selection plus joint warm replay) and `"full"` use the original fixed comparators and the raw dictionary. [Warm selection and optimizer](../../round_08/prototype/API.md)

## Route clock and evidence

Local visit numbers begin at one. Start the first eligible slot cold on the first deployment visit. The candidate's age counts observed labels in its current slot. Each screened label updates the incumbent once and then adds five individual log likelihood ratios for d=−2,−1,0,+1,+2 relative to the probability issued before that label. The null coordinate is identically zero. Use the existing five-offset shadow prediction. Define log E₄ by log-sum-exp over the four nonzero-offset scores minus ln(4); log E₅ uses all five scores minus ln(5).

- On ages 1–7, both policies continue.
- On ages 8–63 inclusive, the early policy closes the probe as **abandoned** at its first log E₄ ≤ −ln(16). The fixed64 policy keeps observing the same candidate.
- At age 64 both arms use only the terminal rule. Admit at log E₅ ≥ ln(10), otherwise close as **rejected**. Append a zero coefficient after the incumbent's update. The first later forecast agrees with the post-update parent, its label first trains the new coefficient, and the following forecast can first reflect that training.
- Advance to the next lexicographic slot immediately after any closure and wrap at the end of the route's dictionary. After an early rejection, the next local visit has age one in that next slot. A slot whose pair is already resident still occupies exactly 64 local visits, with zero shadow work and zero stopping checks. When capacity is reached, subsequent visits train the served predictor with no search. Interleaved routes have independent clocks.

For each search head, the forecast ticket has the round-eight fields `route`, `step`, `candidate_pair`, `probability`, `eta` and `shadow_probability`. A repeated forecast charges work without advancing the clock. A successful update invalidates earlier tickets. After a closure, `last_test` supplies `step` (global closing label), `route`, `start_route_visit`, `route_visit` (inclusive final local label), `pair`, `age`, `status` (`"abandoned"`, `"rejected"`, `"admitted"`), `log_e4`, `log_e5`, `log_lr` (log E₅) and `admitted`. `last_event` holds the latest admission. Store a closure or admission externally only when its step matches the update just completed.

`window(route)` returns the current `kind` (`"probe"`, `"resident_skip"`, `"stopped"`), `age` already observed, `slot`, `candidate_pair`, and the live log E₄/log E₅ for probes. `accounting()` returns the round-eight model counters plus `stop_checks`, `abandoned`, `closed_tests`, `partial_windows`, `eligible_pair_counts` and `dictionary_id_bytes`. The inherited `reviews` counts actual 64-label terminal reviews. `closed_tests` adds early abandonments. Count an unfinished last probe's actual forecasts, updates and stopping checks; it has no closure. Per-route numerical state bytes include retained explicit dictionary buffers. Implicit raw traversal needs no pair-ID table. Timed numerical calls exclude optional snapshots.

## Building a filtered dictionary

`pair_dictionary.build_dictionary(width, feasible_by_route)` accepts one complete feasible grid per warm route. Its rows can be binary or signed features. It returns the allowed pairs and a JSON-compatible construction receipt. The filter projects each product onto the span of the intercept and signed main effects. A normalized residual below 10⁻¹⁰ is a redundancy candidate; above 10⁻⁸ it is novel. Exclude a candidate only after an exact check over the entire supplied grid. Preserve and mark ambiguous cases. Keep the original pair order. Use `independent_cube(width,routes)` for independent fair bits, where orthogonality certifies all pairs. Use `incremental_rank(bits, served_pairs)` to recheck the rank after each admission relative to the preceding roster. Construction uses the final warm router and known feature semantics and consumes no deployment labels or realized future rows. [Common brief](../BRIEF.md)
