# Three-path replacement confirmation

`gate_head.GateHead(width, mode, delay, warm_blocks, *, allowed_pairs=None)` uses the Round 14 issue and release clock. The primary `separate` policy may install the challenger T, the common subset K, or keep the served incumbent S. `separate_no_fallback` applies the same incremental test and can keep S or install T. `joint` and `strict_joint` use two different evidence thresholds for accepting the complete replacement. The comparator modes are `mutable_one`, `protected_two`, `immediate`, `mixture`, `warm_anchor`, `warm_two` and `base`.

```python
from gate_head import GateHead

model = GateHead(width, "separate", delay, n_warm, allowed_pairs=pairs)
for t, (base, signs, _) in enumerate(blocks):
    if t >= delay:
        release = model.release(t - delay, blocks[t - delay][2])
    panel = model.issue(t, base, signs)
    forecasts[t] = panel.probabilities
for t in range(max(0, len(blocks) - delay), len(blocks)):
    model.release(t, blocks[t][2], terminal=True)
```

An issue exposes the original served, challenger and shared-state probability vectors. Canonical states are sorted nonempty full-catalog IDs. A missing nominee is None. An empty tuple is a valid proposed state. The shared state K is the intersection of signed IDs, including when a replacement changes the coefficient on the same pair. At release the evidence is computed from the original issue. A terminal qualification has zero subsequent service.

The small worked example uses one eligible pair and changes its signed coefficient from +1 to −1. On a trial with 28 ones and 36 zeros, the joint replacement gains 8 nats. Removing the old coefficient gains 11.687 nats, and adding the proposed coefficient costs 3.687. Both joint gates install T, separate confirmation with fallback installs K, and separate confirmation without fallback retains S. The fixture includes ordinary and terminal versions, both lags, a threshold-straddling trial and a fully missing trial. [Numerical fixture](branch_fixture.json) · [Fixture generator](branch_fixture.py) · [Field reference](API.md)
