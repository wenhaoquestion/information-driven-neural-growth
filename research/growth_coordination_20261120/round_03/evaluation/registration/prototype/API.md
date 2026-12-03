# Commission and use a detector

Add this directory to the Python module path and import `make_policy` from `epoch`. The factory accepts a fitted original `branch.CalibratedGrowth` and one of `"lifetime"`, `"reset_once"`, or `"epoch"`. It clones the fitted state. All three use the existing shared-prior serving backend with a frozen/hard/local prior of 1/4, 1/4, 1/2.

```python
from epoch import make_policy

policy = make_policy(warm_tree, "epoch")
probability, visit = policy.forecast(base, bits)
hard_probability = visit.hard_probability
frozen_probability = visit.frozen_probability
local_probability = visit.local_probability
# Score using the observed label, then learn.
policy.update(base, bits, y, visit)
```

`policy.local.hard` exposes the original `nodes`, `seen` and `events`, plus the following post-commissioning diagnostics.

| Attribute | Meaning |
|---|---|
| `policy_mode` | Detector name |
| `epoch_index` | Active leaf ID to current 1-based epoch for recurring search. Empty for the other modes. |
| `cut_resets` | Number of pre-existing leaf search banks cleared at commissioning |
| `epoch_resets` | Number of unsplit banks cleared after their final eligible label |
| `candidate_side_updates` | Number of candidate sides updated below the cap since commissioning |

All modes preserve warm records. New event records carry the original `sample` (absolute 1-based observed label number), `feature`, `depth`, `visits`, `log_evidence` and `threshold`, plus `node_id` and `epoch` (1-based for recurring search, otherwise null). The `visits` field counts labels since the current search bank began. A promoting endpoint leaves the parent gate and inherited child posteriors available on the next visit. Use `len(policy.local.gates)` for retained parent states, `len(visit.route.steps)` for extra calibrator visits on a forecast. The annual or calendar time between observations does not advance any clock.

`epoch_length(e)` gives the bank length for epoch e. The epoch search retests each current address against its own new allocation. Any combined warm-plus-deployment false-promotion claim must include the warm allocation separately. [Round-three contract](../BRIEF.md)
