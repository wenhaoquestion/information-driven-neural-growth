# Shared executable model

The frozen portable release contains the joint tree engine, a deterministic oracle fixture, tests and a hash manifest. The public and controlled evaluations import the same `tree_head.py`. The caller supplies a joint probability vector from its own issue-time base and a matrix of known binary predicates for each physical hour. Keep northbound and southbound observations on the same row. Supply unavailable components as NaN or −1. The base and every refitted leaf preserve the intended row order. [Complete API, ordering and counters](API.md) · [Pre-outcome registration](PROTOCOL.md)

```python
from tree_head import JointTreeHead

head = JointTreeHead(width, "conditional", delay, warm_blocks)
for t, (joint_base, features) in enumerate(issues):
    if t >= delay:
        origin = t - delay
        archive_release(head.release(origin, first_release[origin]))
    panel = head.issue(t, joint_base, features)
    archive_original(panel)
for origin in range(max(0, len(issues) - delay), len(issues)):
    archive_release(head.release(origin, first_release[origin], terminal=True))
```

The origin and each following shadow issue receive immutable forecasts from the frozen incumbent and proposed tree. Release records distinguish evidence used in the active review from retired stages. A complete-pair conditional gain equals the joint gain of the same predictors when they share both the discordance mass and the concordant outcome probabilities. Use the original per-hour joint vector for every schedule and proper score, including the products of the independent-marginal baseline. [Target-specific public design](../evaluation/PROTOCOL.md) · [Controlled output schema](ANALYSIS_API.md)
