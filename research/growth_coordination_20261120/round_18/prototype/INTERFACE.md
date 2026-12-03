# Using the same predictor in the controlled and public evaluations

Extract `shared_model.zip` into an empty directory and keep the project-relative layout. The runtime exposes `protection_head.py` in `research/growth_coordination_20261120/round_18/prototype` and locates the two previous-round modules by their paths in the archive. The SHA-256 list in `model_lock.json` pins all three modules and the two numerical test suites. Run `python -B test_protection_native.py` and `python -B test_budget_head.py` from the extracted prototype directory. [API and receipt fields](API.md) · [Independent boundary cases](FIXTURE.md)

Use `GrowthPair` to commission and serve the two endpoint forecasts once for all wrappers. Each issue receives the original base probabilities and a ±1 feature matrix. Release the due original labels into both endpoints and every active wrapper before computing the next issue. Keep the last warm issues in the queue at commissioning. Drain the last d original issues with `terminal=True`. A missing row is an intended issue row with an unavailable label. It still participates in the original price.

```python
from protection_head import GrowthPair, WrapperHead

pair = GrowthPair(width, delay, warm_blocks, allowed_pairs=pairs, allowed_triples=triples)
guard = WrapperHead("protected", delay, warm_blocks, max_cases)
for t, (q, signs) in enumerate(panels):
    if t >= delay:
        origin = t - delay
        y = first_release_labels[origin]
        pair.release(origin, y)
        guard.release(origin, y)
    raw = pair.issue(t, q, signs)
    issued = guard.issue(t, raw.reference.probabilities, raw.proposal.probabilities)
    save_original(t, raw, issued)
for origin in range(max(0, len(panels) - delay), len(panels)):
    pair.release(origin, first_release_labels[origin], terminal=True)
    guard.release(origin, first_release_labels[origin], terminal=True)
```

The synthetic denominator M is 64 and the public denominator is 1,488. Keep that fixed denominator for every Bayesian update even on a short or partly missing issue. Each operational wrapper pays for the independent fixed reference, unrestricted proposal and its own emitted mixture and pending state. A standalone `ProtectionHead` constructs these ingredients directly. Public evaluation can also instantiate `AmplitudeHead("warm_fitted")` using its native constructor and `WarmStartHead` separately. Both paths use the same implementation as `GrowthPair`. In the public calendar, release the original month only at the registered first-release date and charge any permanently missing row then. [Complete model signatures](API.md) · [Controlled original ledgers](STUDY_API.md)
