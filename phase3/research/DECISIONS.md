# Scientific decision record

## Initial question (before pilot)
Can operation-specific information about training residuals produce repeated useful neural growth under honest acceptance evidence, and how much of any benefit survives accounting for capacity, training, candidate trials, and labels?

Competing initial directions were developed independently: learned residual features/greedy approximation; tangent-space expressivity deficiency (already close to Growing Tiny Networks); fresh-audit lifetime evidence costs; and complementary action blocks (already close to weak submodularity). Residual candidate training is a probe mechanism, not claimed new. The substantive theoretical candidate is an operation-movement/evidence relation explaining why serial small improvements may be expensive to verify.

## Pilot fixed before execution
`code/sequential_growth.py --seeds 3 --output pilot_4096.json`, seeds 51000--51002, four stationary Gaussian tasks, ordinary width-two random starts. Eight structural opportunities. Binary sampled labels; Brier loss. Four candidate units trained 60 steps, selected using training residuals only; train one growth branch and one no-growth continuation 100 steps. Incumbent retained unless a fresh-data empirical-Bernstein gate certifies improvement. Grow additionally requires improvement over the continuation. Audit n=4096 per opportunity, alpha=.05/24, tau=.0005. Methods: normalized residual, shuffled residual same probe optimization, untrained random, covariance (Cascade-inspired), splitting steepest descent.

This is exploratory. Hyperparameters and method definitions may change only with the change and reason recorded here. Confirmation will use new seeds and a saved pre-run protocol. Final evaluation uses independent inputs and known conditional probabilities solely in evaluator functions; no candidate selection consumes it.

## Falsifiers / attribution questions
If learned residual additions fail against shuffled/random additions with shared fit and gate machinery, no proposal principle is established. If trained fixed capacity wins at comparable update proxy or longer training, do not claim adaptive efficiency. If honest gates stall but empirical-mean gates progress, distinguish weak evidence from weak proposals. If all available singleton proposals fail, do not claim globally sufficient capacity: complementary multi-unit actions can evade this stopping interpretation.

## Pilot audit and second pilot
The first pilot is preserved with its exact code in `research/sequential_growth_pilot_v1.py`. Review found that per-method RNG consumption gave different later candidate starts; corrected to independent event-index streams. SSD matrix arithmetic was mixed into parameter-example updates; corrected to a separate geometry arithmetic proxy. The old sampled-pool control remains explicitly named/documented as a reset/chunk diagnostic, and new persistent-minibatch small/large controls use the whole pool with exact budget/unique-label accounting. Neither change uses evaluator values to tune a selector.

Initial n_audit=4096 pilot mostly retained width two. This is compatible with conservative gate constants and insufficient signal, not evidence of globally adequate capacity. Second exploratory pilot uses new seeds 52000--52002, n_train=2048, n_audit=16384, all other method/gate settings unchanged. Movement between each audited predictor pair is now logged to test the theoretical variance/movement interpretation. Increasing both train and audit data means this pilot cannot identify the effect of either alone; confirmation must compare audit budgets at fixed training size.
