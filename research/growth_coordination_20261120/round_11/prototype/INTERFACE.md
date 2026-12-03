# Round 11 integration surface

Import `commission` from the sibling `birth_head.py`. The nine head names are `selected`, `blind`, `explicit`, `rank1`, `rank2`, `cut`, `exact`, `linear` and `full_scaled`. The exogenous base is the supplied probability itself. The shared numerical release is identified by `model_lock.json`; its standalone archive is `shared_model.zip`.

```python
head = commission(width, routes, warm_rows, mode, allowed_pairs=allowed)
for route, q, bits, label in scored_rows:
    p, ticket = head.forecast(route, q, bits)
    beta_ij = head.effective_pair(route, i, j)
    head.update(route, q, bits, label, ticket)
work = head.accounting()
```

Supply a public per-route eligible pair dictionary for the three gated heads, the deployment-cut singleton and the inherited exact search head. Supply `None` for the native fixed rank-one, dense rank-two, linear and exhaustive controls. Warm and scored rows each contain the route ID, exogenous baseline probability, binary feature vector and label. The effective coefficient is the sum of the products of the active factor coordinates at i and j, plus any explicit coefficient on that pair. Inspect it on the served state before passing the label to update.

The gated heads expose a retained `last_birth` record, keyed by global `step` and local `route_visit`, with the confirmed `pair` and the singleton `coordinate` (`None` for the explicit-edge head). Align the event against the actual route's subsequent visits. The closing forecast and the first following local forecast coincide with the common rank-one predictor. The latter's label first trains the new parameters. Between these visits other routes can forecast and update independently. Search windows and their cold-evidence tickets follow the Round 10 interface. The matched intervention, licensed trigger, all fixed controls, seed dates, stream lengths and report denominators are specified in the [round brief](../BRIEF.md).
