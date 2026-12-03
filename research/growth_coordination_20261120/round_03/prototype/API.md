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

All modes preserve warm event records. New events carry the original `sample` (absolute 1-based observed label number), `feature`, `depth`, `visits`, `log_evidence` and `threshold`, plus `node_id` and `epoch` (1-based for recurring search, otherwise null). The `visits` field counts labels since the current search bank began. A promoting endpoint leaves the parent gate and inherited child posteriors available on the next visit. Use `len(policy.local.gates)` for retained parent states and `len(visit.route.steps)` for extra calibrator visits on a forecast. Only calls to update advance a clock. Use one chronological writer per policy, as in the original tree.

`epoch_length(e)` gives the bank length for epoch e. The epoch search retests each current address against its own new allocation. Any combined warm-plus-deployment false-promotion claim must include the warm allocation separately. [Round-three contract](../BRIEF.md)

## Error allocation and retained state

At depth $d$ the original allocation to one binary address is $a_v=\alpha/[2^d(d+1)(d+2)]$. For $J$ candidates, epoch $e$ compares its best eligible log evidence with $\ln(J/a_v)+\ln(e(e+1))$. Calling the original test with $\alpha/[e(e+1)]$ gives exactly that threshold. Under a fixed common offset in $[-2,2]$ on the visits in a bank and predictable inputs, the original likelihood-ratio bound controls an erroneous crossing during that bank. The allocation over $E$ consecutive epochs sums to $a_v(1-1/(E+1))$. Summing over all possible addresses and all epochs costs at most $\alpha$ for newly commissioned monitoring. Earlier warm-up monitoring with its own $\alpha$ gives a conservative combined upper bound of $2\alpha$ under the relevant nulls. An uninterrupted lifetime detector uses its original single allocation. These bounds concern each specified monitoring policy. [Original conditional-null argument](../../../continuation_20261120/application/shared_offset/THEORY.md)

The recurring policy clears the five scores on each side of each candidate, two side counts per candidate, the 33 null-grid scores, and the visit count. Its served offset weights stay live. The original update scores the endpoint, including eligibility and the threshold, before the wrapper decides whether to clear an unsuccessful bank. A new split inherits only the current bank's winning side weights. Its retained parent still contains the whole served training history. After the cap stops further search, labels continue updating served predictors.

On the project runtime a leaf holds $304+96J$ bytes of NumPy array data, of which $264+96J$ bytes belong to search. The tree also retains its $8J$-byte candidate index. Resetting reuses the arrays. In addition to the hard tree, a local gate retains 40 bytes of offset weights and one log odds with 8 numeric payload bytes. The shared prior adds two scalar log odds. The recurring detector keeps one epoch ordinal per live leaf and three instrumented work counters per policy (the other modes use the same work counters). Python containers, variable-width integers, event records, temporary arrays and the shared FTRL state are outside these numeric payloads. See the footprint and boundary fixtures in the [unit checks](test_epoch.py).
