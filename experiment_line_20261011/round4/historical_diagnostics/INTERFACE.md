# Historical diagnostic interface

Evidence status: executed retrospective development diagnostics of eight archived optimization seeds on one fixed Pendigits training/development split. No official test file/metrics accessed. No new independent benchmark evidence, new growth rule, parameter tuning, or confirmatory inference.

HB01 identity correction: 48 saved checkpoint paths carry 64 method labels and contain 40 distinct parameter/full numerical states. Path aliases were evaluated once; identical states at different method paths were evaluated as originally planned. The 812 performed physical-deletion evaluations correspond to 694 distinct source-state/unit pairs. Equal states across methods do not add independent evidence, and all 812 actual evaluations remain charged. Per-method denominators, including screened119 units, remain unchanged. See `IDENTITY_ADDENDUM_HB01.md` and `identity_audit/identity_audit_v2.json`; v1 documents/manifest and all frozen numerical artifacts are preserved.

Model: `f(X)=tanh(XW+b)V+c`, float64, dense physical width. Single deletion slices column j of W, entry j of b, row j of V, and corresponding Adam moments/variances/ages and unit metadata; c and its state persist.

Immediate empirical contribution: `Delta_j=mean_dev CE(delete_j(s))-mean_dev CE(s)`. Recovery contribution: `Delta_j^(2)=mean_dev CE(T_2(delete_j(s)))-mean_dev CE(T_2(s))`, where T_2 uses identical source-specific fit minibatches, fixed last-applied source LR, clip5 and preserved optimizer state. No population or monotonicity guarantee. Source-specific RNG epochs differ across previously trained methods, so only within-source paired interventions are controlled. Continuation is charged once; all deletion copies/refits/evaluations are charged. No unit is screened out.

Survival is reconstructed from accepted event IDs, excluding rejected proposals. Birth event, death event, selected-epoch marker and survivor-age association are observations and do not establish causal usefulness. Dead units lack a final-checkpoint contribution. Joint deletion cannot be inferred by adding marginal losses.

Probability metrics: natural-log CE, accuracy, unnormalized multiclass Brier, fixed10-bin descriptive ECE, correct/error conditional CE and confidence, top-two predicted and true-vs-other logit margins. Same-width scratch has lower mean development CE/Brier/ECE in these retained outcomes. Do not infer the cause of old test behavior from them.

Results and limitations: all119 final screened units across eight seeds have immediate Delta_j>.002; among32 screened units in two predeclared checkpoints, one meets Delta_j^(2)<=.002. Same-width scratch has three of32 under that threshold, including two negative values. Units are dependent; two recovery seeds do not establish a method-level utility difference. No claim that every neuron is necessary.

No new theorem is requested from the formal line. The algebraic definitions are implementation interfaces; measured counts/quality/runtime are empirical. Next question: whether future algorithms attain better quality/size/total-cost with matched information and schedule opportunities, while preserving similarly explicit immediate/recovery diagnostics.
