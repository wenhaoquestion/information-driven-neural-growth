# Round-six cost-capped bank API

Add this directory to the Python path and import `cost_bank`. Commission each policy on the same original fitted tree. Warm leaf `searches[j, side, :]` must contain the five-offset log evidence accumulated for candidate `j` on that leaf. The tree supplies a fixed router throughout deployment. For a single unsplit warm route, `warm_root(feature_count, rows)` fits the same five-offset likelihoods from ordered `(base, bits, y)` triples and returns a compatible tree.

```python
from cost_bank import CostBank, warm_root

warm = warm_root(feature_count, warm_rows)
arms = {mode: CostBank(warm, mode=mode, budget=4) for mode in ("adaptive", "fixed", "full")}
for base, bits, y in deployment_rows:
    for bank in arms.values():
        probability, ticket = bank.forecast(base, bits)
        bank.update(base, bits, y, ticket)
reports = {name: bank.accounting() for name, bank in arms.items()}
```

`CostBank(warm_tree, mode, budget=4, block=64, margin=log(10))` accepts a candidate budget from two through the dictionary size. Each warm route ranks candidates by their two sides' integrated warm likelihood, breaking ties by feature index. The fixed policy serves the best `budget` features throughout. The adaptive policy serves the best `budget - 1` initially and spends the remaining slot forecasting and updating one challenger. After each block of visits to that route, promote the challenger if its block log likelihood beats the weakest served feature by at least `margin`. Reset the mixture prior on promotion. Rotate the challenger in feature-index order, dropping its two five-offset posteriors when it leaves. New challengers start with uniform offset priors. A saturated budget serves the entire dictionary. The full policy wraps the original `FixedBank`.

Each forecast accepts a strictly interior baseline probability and an indexable binary feature vector of dictionary length. It returns an opaque single-use update ticket. Repeating a forecast counts its computation but leaves predictions and learned state unchanged. A valid update consumes the ticket and invalidates outstanding tickets for the previous step.

Admission replaces one served expert. With four slots and a larger dictionary, the adaptive bank always serves exactly three candidates and spends the fourth slot on one shadow-only challenger. Its first challenger is the fourth-best warm expert and starts with its warm side weights. On admission, the incoming expert carries its learned side weights into the vacated serving slot. Every served side posterior and the incumbent offset posterior survive unless that candidate is evicted. The served mixture weights restart at one half on the incumbent and the other half divided equally among the three served experts. After every review (accepted or rejected), reset the block scores and use the fourth slot for the next unserved feature in cyclic index order, starting with two uniform offset posteriors. Predictions use the new membership starting at the next visit. Routing and the number of served experts stay fixed.

The latest admission is also exposed as `bank.last_promotion` (initially `None`, then a dict with `step`, `route`, `outgoing`, `incoming`). The driver can log changes as they occur. `warm_root(...).warm_accounting` reports acquisition of warm sufficient statistics. `accounting()["commission"]` reports the distinct cost of ranking and initializing the deployment bank.

`accounting()` returns a fresh JSON-compatible dictionary. Its stable keys include `forecast_calls`, `update_calls`, `candidate_forecasts`, `candidate_updates`, `incumbent_forecasts`, `incumbent_updates`, `proposal_forecasts`, `proposal_updates`, `proposal_reviews`, `promotions`, `state_array_bytes`, and `selected` (served feature IDs by route). Candidate totals include the challenger, and the proposal counters identify that subset. Additional counters record selection, routing, mixture work and admission. A common resource ceiling limits scored and updated candidate experts per visit. Actual proposal overhead, storage and warm-up costs are reported separately.
