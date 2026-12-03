# Scheduled search on a frozen warm router

```python
from search_bank import ARMS, SearchBank, warm_root, window_id

warm = warm_root(16, warm_rows)  # chronological (base probability, binary features, label)
arm = SearchBank(warm, "square_share")
for base, bits, label in deployment_rows:
    probability, ticket = arm.forecast(base, bits)
    arm.update(base, bits, label, ticket)
    event = arm.last_event  # latest admission, or None
work = arm.accounting()
```

The constructor also accepts an original fitted tree with `j`, `nodes`, router tuples and five-offset leaf `weights` and `searches`. At least four candidate features are required. Each route starts with its own warm supervised ranking (two-sided integrated likelihood, lower feature ID first on a tie). Preserve the original routing. Forecasts take an interior base probability and an indexable feature vector of length J. A ticket belongs to the issuing model, baseline, reached features and current update step. Repeated forecasts charge their own work. Each successful update invalidates older tickets.

## Opportunities and transitions

The two primary modes are `dense_share` and `square_share`. Both start with the best three warm candidates, their warm side tables and the warm incumbent. Each route has its own one-based visit clock. With block length B=64 and C=J×B, dense sweeps start at 1+Cr and square sweeps at 1+Cr² for integer r≥0. Each sweep assigns visits 1–B to feature 0, B+1–2B to feature 1, and so on. A resident's window is skipped in full. Outside an eligible window there is no challenger forecast, feature access, score, update, review or share. `window_id(j, block, visits_before, schedule)` returns the calendar slot (or None); the learner then checks current membership. `schedule` is `"dense"` or `"square"`.

Each eligible window starts its challenger cold with uniform priors on both five-offset tables. The challenger stays outside the served mixture. After the closing label, compare its cumulative window log likelihood with the weakest resident on those *same* visits. Resolve numerical ties by choosing the first resident slot whose score is within 10⁻¹² nat of the minimum. Compare the challenger to that selected resident at the unrounded margin ≥ln(10). Replacement copies both learned challenger tables into that slot and discards the evicted tables. A new feature can first affect the next forecast. Window scores and any unadmitted challenger state are discarded at the boundary.

The primary transition follows **every completed actual challenger review**, including rejection. After using the closing label, normalize the served posterior, transfer each surviving slot's mass to itself and an evicted slot's mass to its replacement. Then set weights to 0.95 times those masses plus 0.05 times the roster prior. The prior puts half on the incumbent and divides half equally among served features. Retain all survivor offset posteriors. The paired reset modes (`dense_reset`, `square_reset`) instead restore that prior on an admission and make no transition on rejection.

## Controls

| Modes | Served occupancy and transition |
| --- | --- |
| `dense_append_once`, `square_append_once` | Start at three. At the first qualifying review on a route keep all three and append its challenger. On this admission, retained slots keep their posterior mass, the new slot starts with zero transferred mass and receives its share of the updated prior. Search and review transitions cease permanently on that route. Occupancy then stays four. Earlier rejected reviews share normally. |
| `dense_append_all`, `square_append_all` | The turnover proposal's additional append-only control. Apply the same append transition at every qualifying review and keep each admitted feature. Search and review transitions cease when all J are resident. |
| `three_share`, `four_share`, `full_share` | Serve warm top three, top four, or all J, with a 0.05 share to the corresponding prior every 64th local label. |
| `three_bayes`, `four_bayes`, `full_bayes` | Same fixed rosters with uninterrupted Bayesian mixture updates. |
| `legacy` | Original round-six adaptive CostBank with its warm fourth-ranked first challenger, consecutive nonresident probes, scratch reinitialization and reset on admission. |

Fixed full policies use feature-index order. All bank policies use the original offsets −2, −1, 0, 1, 2. `SearchBank(warm_tree, mode, block=64)` also permits smaller positive block lengths for technical tests. The study separately evaluates the bare, shared exogenous forecast and the round-six four-bit joint additive head, with its own warm selection and cost units. [Additive implementation](../../round_06/checks/fixed_additive.py)

`accounting()` returns a fresh JSON-compatible dictionary with `forecast_calls`, `update_calls`, `candidate_forecasts`, `candidate_updates`, `served_candidate_forecasts`, `served_candidate_updates`, `proposal_forecasts`, `proposal_updates`, `proposal_reviews`, `promotions`, `share_transitions`, `selected` (feature IDs by string route ID), `state_array_bytes`, `peak_state_array_bytes`, route visits and feature accesses. Candidate totals include resident and challenger work. `last_event` contains `step` (global closing label, one-based), `route`, `route_visit`, `incoming` and `outgoing` (None for append). Store events externally when the step matches the current update. Record warm selection, construction of the input dictionary, and model accesses as separate costs.

For row logging, `ticket.route` identifies the reached route. Immediately before its update, `accounting()["challengers"][str(ticket.route)]` is the actual shadow feature ID or None, and `accounting()["route_visits"][str(ticket.route)] + 1` gives the current visit. In an unscheduled gap the calendar ID is also None. In a skipped resident window only the calendar has an ID. Record a review on a positive change in `proposal_reviews`. Arrays reported as retained state include the serving tables, resident IDs, mixture and allocated challenger arrays. Fixed shared numerical constants, Python metadata, input arrays and temporary workspace are outside this count. [Deployable implementation](search_bank.py) · [Registered study](PROTOCOL.md)
