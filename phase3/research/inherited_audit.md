# Phase III inherited-result audit and adversarial experiment critique

Auditor: independent Phase III subagent. Date: 2026-09-13.

## Material actually inspected

Both Phase III instruction documents were read in full. The Phase II source manuscript (`main.tex`, the complete observation theorem, and the complete experimental section), the two actual NumPy neural learners, derivative checks, prior independent audit, learning exploration notes, and seed-level raw results are available in this workspace. Thus the neural checks below are original-code reproductions, not reconstructions. PDF hash identity was separately checked by the lead investigator against the handoff; this audit does not re-certify the complete PDFs or the singular-path proof. No inherited theorem about a singular split is needed by the proposed Phase III repeated controller.

Only Phase III files were written. The executable `phase3/research/inherited_audit_checks.py` records hashes of four relied-upon Phase II files before and after execution and verifies equality. Imports may create ordinary Python bytecode cache files, but no Phase I or Phase II evidence/code file is modified.

## Decisive checks actually executed

Command: `.venv/bin/python phase3/research/inherited_audit_checks.py`.

Raw evidence: `phase3/results/inherited_audit.json`.

1. Replayed seed 27100, 256 training examples, 30 post-split updates in all five bridge regimes. Sixteen compared scalar outputs per regime (including immediate gains, fitted risks, holdout gains, continuation and fixed-width risks) reproduce exactly to the stored floating-point values.
2. Reconstructed one Adam update from central finite differences of an independent direct-logit `logaddexp` risk, at a fresh width-two random network. Maximum parameter discrepancy was `1.55e-13`.
3. Checked zero-radius cloning against directly evaluated logits, maximum discrepancy `5.55e-17`.
4. Independently recomputed paired means and Student-t intervals from raw bridge and aligned-CMI runs. The inherited short-budget advantage, later erosion, ordinary-start failure, information-score nulls, and favorable localized entropy result are all supported by their actual raw values.

Selected inherited estimates (nats, spectral minus random): designed four-state start at 1024 labels, 30 updates, `-0.012033 ± 0.003104` (95% paired t half-width); 300 updates, `-0.000001954 ± 0.000002929`. At ordinary random start, 30 updates, `+0.0002363 ± 0.0001804`; its small adverse difference is resolved in this descriptive comparison. This does not imply universal harm because the task and optimization are restricted.

Aligned CMI minus random on fresh 32-seed data: teacher `+0.000999 ± 0.001588`, localized `+0.002634 ± 0.009912`, linear null `-0.000666 ± 0.002350`. The specified entropy proxy minus random on localized data is `-0.022459 ± 0.011681`; omitting this favorable inherited result would bias the historical account. On linear null, continuation minus aligned growth is `-0.005841 ± 0.002235`.

## Load-bearing interpretation checks

The Phase II observation theorem is mathematically consistent with the inspected source. Its local-minimum proof works in coordinates `(r,a,b,w)` with `r=c+a tanh(b)` and uniform positive transverse Hessian, while the equivalent-constant manifold remains flat. The finite-operation identity averages complementary task risks to a nonnegative log-cosh quantity. Its passive activation-summary observation restriction excludes input-residual geometry, and cannot be extended to ordinary local synapses or later gradient updates.

The inherited empirical estimator `S` uses input/residual/parameter access, and is the established splitting-steepest-descent statistic. The code resets Adam on both continuation and split branches, which is disclosed. The split halves the original output weight and creates two opposite incoming perturbations; all parameters subsequently train. It is a realizable neural operation, but the finite partition theorem from Phase I does not govern the resulting trajectories.

Phase II's 1.96-standard-error gate is correctly labelled heuristic. It compares one fitted continuation and one fitted candidate on a disjoint sample at one event. Even its one-event description does not provide a distribution-free certificate. Repeating it on a fixed audit sample would introduce additional adaptive dependence. Merely applying a Bonferroni multiplier to ordinary per-round intervals does not cure an adaptively reused sample when future fitted predictors depend on earlier audit outcomes.

## Independent alternatives and initial critique

The original curiosity permits several credible mechanisms: residual fitting by constructive basis addition; curvature-based splitting; training-conditioned operation probes; information gain under exact decoder refitting; and reversible model selection that holds the current predictor if evidence is weak. No result inspected makes curvature, splitting, or CMI the preferred scientific principle. The stronger operational abstraction may be **evidence for an action's useful prediction change**, with unit information being one possible proposal generator. This shifts attention from a scalar neuron importance score to the relationship among observable residuals, reachable functions, and evidence spent on committing a change.

For a serious repeated neural study, use ordinary starts; at least one smooth nonlinear teacher, interaction task, simple/linear task, and no-signal task; and save every structural opportunity, branch training, accepted continuation, rejected growth, accepted growth, and width trajectory. Include more than one post-event training budget. An apparent benefit that disappears with longer optimization is a speed/init effect, not a durable capacity advantage. An inability to reject on simple/no-signal tasks is a failure of the structural process even if average nonlinear risk improves.

Core comparisons should share the exact opportunity/gate/fitting machinery while varying the proposal statistic: learned residual direction, random direction, and shuffled-residual direction. The shuffled control should repeat the same candidate optimization and score-selection workload where feasible, otherwise it does not isolate extra candidate trials. Add ordinary no-growth training, appropriately trained fixed capacity, and the closest established constructive method (or identify the new candidate procedure itself as an implementation of that family). If fitting K candidates before selecting one, account for all K fits. If scoring K raw features before fitting only one, record that cheaper but nonzero search cost separately.

Capacity matching and resource matching answer different questions. A fixed network initialized at the adaptive run's observed final width is a retrospective capacity diagnostic, not a deployable rule with advance knowledge of the final width. Training its alternative for the adaptive controller's branch-inclusive update proxy tests a different resource allocation. Neither comparison alone matches compute, labels, final width, optimizer history, and candidate search simultaneously. Report the mismatches directly.

The labels used only for growth decisions are still training-system information. A controller receiving 8 fresh audits of 8192 labels each plus 2048 fitting labels consumes 67,584 labels. A fixed network trained only on 2048 labels is useful for measuring structure at fixed fitting-data size, but cannot establish total-data efficiency. A secondary baseline allowed to train on a comparable total label budget is needed before that claim. Exact teacher probabilities belong only to evaluator diagnostics and must not determine deployable proposal choices.

## Review of lead's proposed fresh-audit gate (pre-code)

The stated implementation proposal compares a held incumbent, a continued fit, and one growth fit from the same checkpoint on fresh per-round audit data. For a bounded Brier loss, a paired improvement `D` lies in `[-1,1]`. The empirical-Bernstein one-sided radius

`sqrt(2 * sample_variance(D) * log(2/delta_c) / n) + 14 * log(2/delta_c) / (3*(n-1))`

has the correct range-two scaling of the usual bounded-variable form. A union bound over three comparisons at each of eight rounds is valid when candidates and sample size are fixed conditional on history before revealing the fresh audit block. Reusing each block for those three frozen comparisons is allowed; selecting/refitting candidates on that same block without additional justification is not. Allocating predictable errors with total at most delta extends the argument to a countable sequence. Independence must be stated conditional on all earlier data, model selection, and controller randomness.

Accepting a growth model only when it beats both incumbent and continuation by the stated margin, and accepting continuation only when it demonstrably beats incumbent, yields monotonic population risk along deployed checkpoints on the simultaneous good event. It does **not** show that these checkpoints outperform an independently progressing fixed-width baseline or that eventual useful changes will be accepted.

The gate may be expensive or conservative: with overall delta=.05, three comparisons and eight opportunities, `log(2/delta_c)=log(960)`. Its additive radius alone is approximately `.03132` at n=1024 and `.003912` at n=8192, before the variance term and growth margin. This is a substantive prediction to test, not a reason to quietly loosen a certified gate after inspecting evaluation risks. Contrasting the finite guarantee with a clearly labelled heuristic gate is scientifically useful. All unsuccessful certified trajectories should remain in the raw outputs.

## Unresolved obligations

- Review actual Phase III code against this conditional-independence contract once available.
- Check Brier-loss gradients, parameter count, all training/reset rules, and resource attribution.
- Search counterexamples to any claim that a low residual score certifies no need for growth; interactions and inadequate candidate families are obvious risks.
- Inspect the precise theorem and nearest sources before allowing novelty claims; generic fresh-holdout union bounds and greedy residual fitting are established building blocks.
- Audit whether confirmation comparisons and seeds are frozen before final evaluation is observed.
