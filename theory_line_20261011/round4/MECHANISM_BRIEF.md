# R04-T01 mechanism brief and prospective review offer

Local research date: 2026-10-12. Task R04-T01. Status: hypotheses and diagnostic design, not a positive empirical result. The ongoing human authorization was verified against coordinator turn `01a1334c-f3d2-75e0-bc3d-35c8613cfb99` using read_thread; historical results remain read-only.

## Evidence that changes the question

The experimental Round 3 report records dynamic screened CE 0.204825 and same-width scratch CE 0.211957, with scratch-minus-dynamic descriptive paired interval [-0.028352, 0.042616]. Scratch uses 31.89% less fitting/checkpoint work at the same mean width 14.875. This neither proves a growth-path benefit nor establishes equivalence within the prespecified 0.005 CE margin. Fixed models improve accuracy while worsening CE; predictive probability quality therefore needs a separate diagnosis. The old dynamic controller additionally consumes 1,120 structure rows, and schedule/stopping/configuration searches differ. The comparison does not isolate a single structural intervention.

Theory Round 3's valid coupled bounds refit every structural candidate, even when supplied with realized future residuals. Prefix-estimated curvature fails on every candidate vector. Those two hard-screening routes remain closed; Round 4 does not retune their radii or revive the old incomplete-interface obstruction.

The current formal dashboard has 179 registered records, four completely proved original-source claims, one checked refutation, and 174 unresolved records; semantic inventory is incomplete. The 134 scoped declarations are dependencies rather than 134 original theorem closures. These counts are an initial snapshot, not a fixed or exhaustive denominator.

## Three testable questions, kept distinct

**H1: value of the training path at a supplied width.** Given the final dynamic width, compare independently initialized scratch with comparable data access, training/stopping/calibration options, and charged fitting effort. Architecture-supply cost is reported separately. A difference still combines path, optimizer history and initialization; common seeds alone do not equate parameters. Primary endpoint remains CE; accuracy is secondary. A marginal CE point estimate is not a causal structural benefit.

**H2: architecture discovery under a total budget.** Compare complete dynamic discovery-plus-training against a fixed-grid/search procedure with the same information sets and declared all-in work ceiling. Charge unsuccessful trials, gate/validation evaluations, tuning, calibration and discovery; give both procedures a feasible return model if a next block cannot fit. Freeze width/rate/schedule/stopping allocation before held-out outcomes. Distinguish one-off from amortized architecture reuse. This tests a procedure, not whether an oracle-supplied width trains cheaply.

**H3: operational unit contribution.** On a fixed saved model and named data split define signed instantaneous removal cost D_j=L(theta without j)-L(theta), and fixed-budget recovery cost R_j(B)=L(retrained removal branch after B)-L(retrained continuation after B), with the same future batches, schedule and state policy specified. These answer different questions. Define useful fractions against a fixed practical threshold; preserve negative values, correlations, and heterogeneity. Birth/death/survival are descriptive, and final small width alone does not imply every unit is useful. Simultaneous guarantees require a separate sampling/multiplicity argument; descriptive neuron counts are not independent sample sizes.

## Small materially different theory route

Investigate a **trajectory-preserving duplicate control**. Split a tanh neuron into exact copies with outgoing weights divided by copy count. This preserves the network function at the intervention but generally not an ordinary Adam trajectory: incoming/outgoing gradients scale differently, moment/age state matters, epsilon is not scale-free, and global gradient clipping changes its norm. A conjugate optimizer may preserve the entire future trajectory by transforming moments, coordinate learning rates/epsilon and the clipping norm. The claim is currently being derived and independently checked.

The intervention has a concrete falsifiable prediction: with shared future batches, the transformed duplicate branch and the original must have equal logits/losses at every step up to roundoff. A standard-Adam duplicate comparator may differ despite being confined to the same duplicate function family. Thus optimization changes can mimic a benefit attributed to a larger allocated width. The transformed branch is a diagnostic null control, not a proposed faster or more accurate learner; it is wider and costs more. The present controller's zero-input/nonzero-output growth is different, so this does not by itself identify its mechanism or add a new unseen-task arm.

The theory route uses current state and current minibatch gradients only, with no future candidate loss or residual. Its first implementation check will be a small training-side/synthetic intervention using the inherited learner and full states. Exact symmetry breaking, stochastic noise, regularization or different batches invalidate a naive trajectory equality and must be explicitly covered or excluded.

## Actionable review offer to experiments

Before opening new-task held-out outcomes, publish a prospective protocol and implementation hash. I will review equal information access, complete cost/budget accounting, competent fixed controls, training-side calibration/regularization/stopping choices, CE and accuracy separation, practical margins, seed/split uncertainty, multiplicity and stopping. Matching data access means access may be used through each procedure's own legitimate selection mechanism; it need not force identical decisions. A calibration diagnostic is useful but must be symmetric and training-side, not selected to rescue a test result.

Do not delay historical train/development diagnostics for this review. Do not add the duplicate control to an already frozen unseen-task design; it can first run as a separate disclosed training-side mechanism check. The review decision will cite exact protocol/code hashes and distinguish required corrections from optional scope.

## Sources and ownership

Read-only anchors: `experiment_line_20261011/round3/REPORT.md`, `INTERFACE.md`, `PROTOCOL.md`; `theory_line_20261011/round3/INTERFACE.md`; `formal_verification_20261011/audit/DASHBOARD.md`; `research/continuous_20261012/COLLABORATION_PROTOCOL_EN.md`. Primary literature comparison follows in `research/PRIOR_ART_OPTIMIZER_CONJUGACY.md`. All new theory output belongs in Round 4; the formal owner alone edits Lean, registry and the conventional unified paper. Proof-assistant discussion remains outside the paper.

## Source correction and literature update (same-day revision 2)

Direct inspection of `controller.grow` corrects an initial characterization: added W and b are zero; added V is a nonzero GradMax/random output direction, and all new optimizer moments/ages start at zero. Thus new hidden activation and its output contribution initially vanish, the incoming gradient can be nonzero immediately, and the outgoing gradient initially vanishes. The original brief is preserved as `snapshots/MECHANISM_BRIEF_v1.md` with its original message hash. No computation relied on the mistaken description.

Primary-source review found a direct prior theorem for un-clipped Adam trajectory-preserving duplication: Ma et al., *μpscaling small models*, arXiv:2602.10545v2 (2026), Proposition 2.4 and Appendix C.1/D. Incoming/outgoing moment, epsilon and learning-rate transformations overlap. The present work can use this as a known diagnostic control and check its weighted-clipping specialization, but cannot claim the un-clipped conjugacy as new. Full source comparison is being recorded separately.
