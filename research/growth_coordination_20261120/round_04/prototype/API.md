# Bank growth for a chronological deployment

Add this directory to the import path. Pass the original fitted shared-offset hard tree to the constructor at the deployment cut. The model takes an independent copy for the lifetime proposal process. Its predictive banks reuse the round-three FixedBank implementation.

```python
from bank_growth import BankGrowth

model = BankGrowth(warm_tree)
local, visit = model.forecast(base, bits)
fixed = visit.fixed_probability
hard = visit.hard_probability
global_guard = visit.global_probability
# Score the pre-label probabilities, then learn once.
model.update(base, bits, y, visit)
```

The local forecast also appears as `visit.local_probability`. `visit.deployment_leaf` is the original warm leaf selected on this input. `visit.leaf_id` is the hard proposal tree's active leaf. `visit.bank_ids` lists the banks evaluated from original deployment leaf through active hard leaf. `visit.steps` lists post-cut gates from root to leaf as `(node_id, parent_probability, child_probability)` attributes. A step's child probability includes all deeper local gates. With no new gate on the path, fixed, hard and local coincide. The global posterior is shared across all routes.

| Attribute | State or work |
|---|---|
| `model.tree` | Original lifetime `CalibratedGrowth` clone, with routing tuples, leaves, `seen` and `events`. New events add `node_id` to the original fields. |
| `model.banks` | Map from node ID to the original `Bank(incumbent, sides, log_odds)`. Includes retained banks at every post-cut fork. |
| `model.gate_odds` | Map from promoted node ID to log child/parent likelihood odds, initialized at zero after the triggering label. |
| `model.global_log_odds` | Log hard/fixed likelihood odds across the whole deployment. |
| `model.candidate_side_updates` | Lifetime proposal candidate-side updates since deployment, one per candidate per label below the cap. |

Use `len(visit.bank_ids)` to count bank forecast/update pairs. Each bank evaluates the incumbent and the selected side of each of J candidates, then updates those J+1 five-offset learners and their model weights. The first and last bank probabilities supply the fixed and hard controls. The model performs one proposal update per row. Use one chronological writer and the original base and bits with the ticket. An opening changes the next visit's forecast.

## Which state is inherited?

At the cut, each predictive bank takes an independent copy of its detector leaf's incumbent offset weights and the J pairs of side weights accumulated by the leaf's lifetime search. Its model weights restart at 1/2 on the incumbent and 1/(2J) per candidate, as in the original fixed bank. A post-cut child gets the original detector's just-initialized leaf. That leaf has the selected side's posterior for its incumbent and zero log weights in every new side search. The predictive bank copies these arrays and starts the same model prior. The old predictive bank continues learning all its components on every visit to that node, including the triggering observation.

Each bank is an actual instance of the [original FixedBank](../../round_03/checks/fixed_bank.py) on a one-leaf view. Its constructor, forecast and update are reused directly. Its predictor arrays are distinct from the [proposal tree's arrays](../../../continuation_20261120/application/shared_offset/branch.py). The heads share a read-only-by-convention offset grid and candidate index. A search can stop at the cap while predictive banks and their gates continue learning.

For C original leaves and G new promotions, the joint model owns C+G active search leaves and C+2G predictive banks, including G retained parents. A bank holds (6+11J) float64 values for incumbent weights, side weights and model odds. The proposal leaf separately carries 40 bytes of served offsets and (264+96J) bytes of search likelihoods and counts on the project runtime. A forecast through d post-cut gates evaluates d+1 banks and records d local parent/child likelihood comparisons. A standalone global guard can use the original-route and terminal banks alone on an affected path. These numeric payloads exclude Python objects, ticket temporaries, global and local gate scalars, and separately shared constants and base-model state.
