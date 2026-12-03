# R04-E02-R1: paired selection and norm-domain correction

This source-only amendment supersedes the corresponding selector and norm descriptions in the frozen v1 contract. It preserves the candidate, margins, costs unless explicitly recorded in `COST_DETERMINATION_R1.md`, and every other v1 obligation. It is not a numerical adapter or permission to fit data.

Baseline: `../../MANIFEST_v1.json`, SHA256 `02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7`. The corrected scalar implementation is `contract.py`; `SOURCE_DIFF.patch` records the exact source change. The original 30 files remain immutable. The inherited selector is `experiment_line_20261011/round2/code/controller.py:125`, SHA256 `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe`.

## Paired caller interface

The future caller supplies independent continuation and challenger mean CE, **paired mean gain**, and **paired ddof=1 standard error** to:

`accept_challenger(kind, h, hp, continuation_ce, challenger_ce, paired_mean_gain, paired_se)`.

The four scalar statistics must be finite and `paired_se >= 0`. Invalid statistics cause whole-trial failure through the future durable failure machinery, not ordinary rejection. Growth eligibility remains `paired_mean_gain > .002 + .5 * paired_se`; deletion eligibility remains `-paired_mean_gain <= .002`. No tolerance, rounding repair or changed margin is allowed.

After eligibility, rank the original tuples: challenger `(challenger_ce + .001 * hp, hp, 1)` versus continuation `(continuation_ce + .001 * h, h, 0)`. Independent CE means remain necessary here. A better penalized score cannot override failed eligibility. Exact score ties prefer lower width; exact score and width ties prefer continuation. The future caller uses only the fixed `grow` or `delete` kinds determined before fitting.

The following is a **non-executed numerical caller specification**, not new adapter code:

```python
# Same ordered gate rows, one-dimensional float64 loss vectors; ordinarily G=662.
# Keep the inherited NumPy subtraction, mean and std reduction semantics.
gain = continuation_losses - challenger_losses
paired_mean_gain = float(gain.mean())
paired_se = float(gain.std(ddof=1) / np.sqrt(len(gain)))
continuation_ce = float(continuation_losses.mean())
challenger_ce = float(challenger_losses.mean())
```

Require matching ordered vectors with at least two rows and the actual configured gate size in the future adapter. Retain the inherited float64 dtype and NumPy reduction behavior, and bind the runtime version in that adapter's reviewed environment. Do not replace the mean of paired differences by the difference of separate means, or replace the reductions with `fsum`, compensated, widened, reordered, accelerated or reassociated sums while claiming exact inherited behavior. This task does not establish binary equivalence for any 662-row numerical gate.

The required two-value witness is continuation `(.1, .1)` and challenger `(.08, .10400000000000001)`. Paired mean is `.008`, paired SE `.012000000000000004`, and the strict growth threshold `.008000000000000002`. The separate-CE difference is `.008000000000000007`. At widths 8/12, frozen v1 accepts growth and R1 rejects it; the coordinator's prior original-source execution rejects it. Preserve both outcomes. This is a synthetic length-two interface counterexample, not a reconstruction of the fixed 662-row gate, a reachable learned model pair, or evidence of a historical pilot error.

## Norm computation and failure domain

After metadata legality and budget admission, compute **all h current pre-refit outgoing-row squared norms**, using the shared parent before either two-epoch branch. Pin the intended calculation to float64 elementwise `V * V`, followed by NumPy sum over the class axis in the stored row order (`sum(axis=1)` with float64 input/output). Do not substitute a square root followed by squaring, reduced precision, reassociated summation, post-refit weights, future losses or a retrospective winning action.

Every actually computed row norm must be finite and nonnegative **before filtering by birth eligibility**, including computed ineligible rows. On the first detected invalid norm, fail the trial and retain the partial-call reservation. The scalar helper receives these current computed norms; its checks do not make norm computation free. A legal-budget skip performs no norms and does not call this post-admission chooser. Metadata-only legality stays in `challenger_shape`.

Among eligible rows, choose minimum `(norm2, stable_ID)`, independent of stored-list tie order. Physical IDs survive deletion and are not renumbered. At this candidate's reachable deletion opportunities, event clocks are 8,16,24; preceding growth clocks are 4,12,20. Every retained unit has age at least four clock ticks, exceeding the unchanged two-tick probation. Rejections or budget skips cannot introduce younger units. Thus the expanded invalid-row check clarifies the interface beyond reachable default paths; it does not change the norm heuristic or valid default-path choices.

## Unchanged boundaries

All other v1 state, Adam, global clipping, absolute streams, learning-rate, checkpoint, full-tail reservation, failure/durability and discovery-cost requirements remain binding. The fixed six slots, growth size, unit bounds, seeds, four-seed/three-arm plan, .003 LR, .005/1.15 objective and stopping rules are not retuned. `DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md` resolves only the complete-cohort utility trigger. No numerical learner, optimizer, arrays, raw data, official test or saved prediction is accessed in this revision.
