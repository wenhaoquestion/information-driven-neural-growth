# Finite-refit deletion diagnostic — fixed before outcomes

2026-10-11. This is retrospective development analysis on already-trained checkpoints, not benchmark confirmation or a new adaptive learner trial.

## Question and current decision

For saved all-parameter tanh/CE/local-age-Adam states, predict the structure-split mean CE difference between deleting q units then executing K common minibatches and continuing the full model on those minibatches. The actual reference code is copied verbatim as code/reference_adaptive.py; hash it with the output. Rates/default clipping/Adam eps are inherited, not tuned. Candidate deletion physically slices all tensors and retained optimizer states.

## Cases chosen without new outcomes

Use four final DEVELOPMENT states from the original experiment:
- adaptive_full, seeds10111000 and10111001, lr0.003;
- fixed32, seeds10111000 and10111001, lr0.003.

Use original fit and structure IDs from split.json, loading only optdigits.tra. Do not import the old run_benchmark loader because it also hashes/extracts official test data. Do not read optdigits.tes, test metrics, contribution/test arrays or pilot models. Saved development models may already reflect earlier adaptive selection; this is development, not fresh evidence.

For each state consider all single-unit deletions and one four-unit deletion selected by the lowest immediate FIT ablation scores (stable unit index ties). Ignore maturity for this diagnostic; these are final-checkpoint questions, not reconstructed controller opportunity decisions. The four-unit block is a single interacting candidate, not the sum of single scores.

Construct exactly two fit epochs using reference batches(seed,epoch60 or61,nfit,128):42 updates. Every continuation/deletion branch gets the identical IDs in the same order. Retain inherited p,m,v,age for all survivors. No reset or retuning. Record K=0,1,5,21,42 checkpoints. K=42 is the main finite-refit endpoint; the other K values diagnose bound/forecast behavior and do not replace it after inspection.

## Primary mathematical diagnostic

Compute a future-gradient-independent coordinate movement envelope from initial Adam state, age, lr, eps and clip5. Propagate parameter intervals through tanh and bilinear output products to lower/upper CE. Subtract the actually trained continuation CE. Check containment for every realized endpoint. A candidate can be safely rejected relative to continuation if its lower difference exceeds min(.002,.001*q), since continuation is always eligible. Report the fraction of candidates rejected and bound width; correctness alone is not usefulness. Report envelope computation time/work separately and never call it a population confidence interval.

## Substantive alternative if universal envelope is uninformative

The cheap proxy is 'train then delete': delete the same resident IDs from the already-paid continuation endpoint with no candidate backward pass. Compare its CE difference to the realized 'delete then train' outcome. Also record immediate deletion and one-/five-update paired differences as diagnostic forecasts. No threshold fitting: use existing q-specific necessary-beat-continuation threshold min(.002,.001*q), eligibility tolerance .002, and report continuous absolute errors. Count false rejection (screen rejects an actually competitive candidate) and false retention. No claim that a candidate beating continuation necessarily beats every other structural candidate.

## Costs and acceptance

Charge all candidate training, exact diagnostics, state copies and validations in saved work ledgers. Compare proposed screen cost separately to the reference candidate-refit work it would replace; full exhaustive diagnostic cost is not algorithm savings. Measured time is descriptive shared-host time, with small kernels susceptible to overhead. A screen with missed useful candidates or negligible safe rejection is not adopted merely because it is cheaper. Preserve negative outcomes. Independent review should verify the movement envelope, loss bounds, optimizer-state semantics, candidate streams and test-file isolation.
