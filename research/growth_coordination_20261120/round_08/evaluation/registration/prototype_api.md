# Pairwise logistic corrections on warm routes

```python
from pair_head import MODES, commission

# warm_rows contains chronological (route_id, prelabel_base, binary_bits, y) tuples.
head = commission(width, route_ids, warm_rows, mode="growing")
for route, base, bits, y in deployment_rows:
    p, ticket = head.forecast(route, base, bits)
    candidate = ticket.candidate_pair  # (i,j), or None
    head.update(route, base, bits, y, ticket)
    event = head.last_event            # latest admission, initially None
work = head.accounting()
```

`MODES = ("growing","fixed4","full","linear")`. Each call to `commission(width, routes, warm_rows, mode, block=64)` returns a separate fitted `PairHead`. The caller computes the final warm route and a pre-label baseline for every row, and supplies the same chronology to each head. Route IDs are distinct integers, J≥2, bits are length-J binary vectors and bases lie strictly between zero and one. An empty warm route starts from the original zero coefficients and accumulator one. All four policies use the same fit, forecast and update kernels. The baseline passes through unchanged in definition as the heads learn corrections. [Round-eight brief](../BRIEF.md) · [Original all-bits head](../../round_07/checks/all_bits_model.py)

## Warm selection and fitting

Use all signed main effects in dictionary order. All unordered pairs (i,j), i<j, are in lexicographic order, with feature 0 first. Constants are α=0.2, offsets (−2,−1,0,1,2), prior probability 1/5 on each offset, threshold ln(10), and capacity min(4,J(J−1)/2). Normalize all per-route coefficients to the same initialization rule: intercept and coefficients zero, shared squared-gradient accumulator one.

- **Growing and linear.** Replay the entire warm stream once through the all-main-effects head. Both start deployment with precisely that learned state and zero served interactions. Growing starts its first cold probe at deployment visit one.
- **Full.** Allocate all pair coefficients at zero before warm visit one. Replay the entire warm stream once, training all main and pair coefficients jointly. This control gets a full warm history for every pair.
- **Fixed four.** On a first pass through the warm rows, train a temporary linear backbone. For each route and pair, score all five *fixed* offset alternatives against the pre-update linear forecast on every warm label. Sum each alternative's log likelihood ratio over that route's **complete** warm history. Rank pairs by log-mean-exp over the five sums (descending), comparing scores rounded to 12 decimal places and breaking ties in lexicographic order. Select the best four, or all if fewer exist. Store the selected roster in lexicographic order. Discard the selection backbone and scores. Start a new jointly trained head at zero and replay the identical warm rows with the selected roster. Warm selection and parameter fitting may use the same historical labels. Charge both passes. All selected coefficients keep learning during deployment.

## Served prediction and charged admission

With signs z=2x−1, serve the sigmoid of baseline logit + intercept + dot(main,z) + sum(pair coefficient × z_i z_j). Given the issued probability p and observed label y, add (y−p)² to the route's shared accumulator G, let Δ=0.2(y−p)/√G, then add Δ times the corresponding signed design value to every **previously served** coefficient, including the intercept.

Each route independently assigns its one-based visits to consecutive blocks of 64, with candidate IDs cycling in fixed lexicographic slots. The first 64 visits belong to pair (0,1). Skip a resident pair's entire slot. A partial final block incurs work for the visits observed and has no closing review. At capacity, stop all further shadow work. An eligible block starts with five zero log likelihood ratios. On each visit form the candidate product v=z_i z_j and evaluate each Bernoulli alternative at logit(p)+d v. Weight these probabilities by normalized past block evidence for the shadow prediction. The served forecast excludes the shadow. After the label, add log P_d(y)−log P_parent(y) to each of the five block sums. At the final label compute log-mean-exp of those five sums. Admit if that value is at least the unrounded ln(10). Reinitialize evidence for the next eligible block; dormant pairs carry no trained state.

An admission appends a zero coefficient **after** the closing label has updated the existing served model. No shadow offset or accumulator transfers. The first subsequent visit to this route therefore has exactly the same probability as the post-update parent evaluated on those inputs. Its new loss-gradient coordinate is (p−y)v; that visit's label can first move the new coefficient. Its contribution can first change a served probability on the following route visit. With a frozen copy taken at the admission boundary this statement can be checked for every input, independently of the upcoming labels.

## Tickets, events and costs

Forecast tickets carry `route`, `step` (global number of updates already applied), `candidate_pair`, `shadow_probability` and `probability`. Repeated forecasts charge work but do not advance the route clock or evidence. Only a valid current ticket can update its issuing model. `last_event` exposes `step` (one-based global closing label), `route`, `route_visit`, `pair` and `log_lr`. `last_review` records the latest completed candidate review with the same fields and `admitted`. Record them externally when their step equals the new global update count.

`accounting()` returns a JSON-compatible copy, including `selected` (lists of [i,j] by string route), `route_visits`, `forecast_calls`, `update_calls`, `served_pair_products`, `served_pair_coefficient_updates`, `shadow_pair_products`, `shadow_component_forecasts`, `shadow_evidence_updates`, `reviews`, `admissions`, `state_array_bytes`, `peak_state_array_bytes`, `parameter_count` and separate `warm` work. Each actual probe charges one pair product and five component probabilities and updates. Tickets cache products for the label update, which revalidates the original input bits. An already materialized dictionary, live numerical model state, transient warm workspace and process memory have different scopes.
