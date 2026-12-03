# Claim-to-evidence ledger

The manuscript is an internally reviewed research report, not external peer review or a worldwide novelty certificate. The central novelty claim is a bounded composition/specialization, not invention of residual growth, concentration, betting, or sequential testing.

| Claim | Evidence type | Exact support | Unsupported extension |
|---|---|---|---|
| Phase I representation hierarchy obstruction and Phase II one-event limits | Inherited findings; selected original-code reproduction | Supplied hash-matched PDFs; research/inherited_audit.md; results/inherited_audit.json | No identification of encoder states with neurons; no repeated Phase II controller |
| Prior residual growth and empirical no-grow stopping | Verified prior result | Cascade-Correlation original PDF; AdaNet §5.2, Fig.3 lines9–11; research/independent_prior_art.md | Repeated growth and rejection alone are not Phase III novelty |
| Tangent/expressivity deficiency and optimal local candidate geometry | Verified prior result | Growing Tiny Networks Definition3.1, Propositions3.1–3.3; AppendixE.5 costs | No new general projection-growth principle claimed |
| Brier gain/movement/variance identities and nested Bayes Delta=S | Established identity with complete derivation | manuscript/theory.tex Proposition movement; exact diagnostic checks | Neural all-parameter retraining does not generally satisfy Delta=S |
| Worst-case pairwise testing cost proportional to S/Delta² | Project-derived explicit specialization of established sequential KL testing | theorem movement-lower, complete stopped-transcript proof and Bernstein sufficient bound | Not every pair with given S/Delta has this difficulty; no prior distinguishing information is assumed |
| Signed stationary ReLU modules need order K²/D0 fresh labels under powered paired-loss-only auditing | New within this project, exact restricted sequence theorem; broad priority unclaimed | theorem reset-cost, complete proof; evidence_diagnostic.py; signed raw records | No generic neural sample lower bound; supplied signs/knots/amplitudes; raw training information excluded; conditional power required |
| Precommitted shared evidence saves a factor K in same module population | Constructive project theorem with complete finite-sample proof | theorem shared-evidence, exact sampling diagnostic | Does not license arbitrary adaptive holdout reuse after learned candidate fitting |
| Fresh EB gate protects every deployed checkpoint of implemented model with probability at least .95 | Application/composition of established empirical Bernstein inequality | manuscript main Proposition gate; code/comparison; audit_sequential.py | Per trajectory, not all methods/runs jointly; not warmup/trial branches/tails; no power or global adequacy guarantee |
| Repeated learned structural decisions in ordinary-start nonlinear tasks | Empirical; frozen new-seed main confirmation | confirm_eb4096.json, confirm_eb16384.json; all event/branch parameters; events.csv | Small synthetic stationary study; no real-world/deep/continual-learning evidence |
| Residual score fails to beat random reliably, sometimes loses | Empirical adverse attribution | paired_effects.csv; interaction EB16384 residual-random +.003168±.002128 | Not evidence that all information-informed proposal mechanisms fail |
| Full-label-pool width10 has lower risk at matched training/probe proxy | Empirical resource-allocation comparison | saved baseline parameters/costs/unique labels; main findings | Larger inference model, offline label timing, different optimizer; not global Pareto dominance |
| EB4096 rejections are substantially caused by its sufficient-bound linear floor | Empirical diagnosis of this gate | results/confirmation_audit.json; events.csv; lower linear floor .007825 | Does not numerically establish minimax evidence hardness or optimality of EB constants |
| Less conservative fixed-mixture betting gate | Established statistical construction, new controlled implementation | code/betting_growth.py; manuscript/betting_theory.tex; FOLLOWUP_PROTOCOL.md; fresh paired follow-up outputs | Not a new e-value theorem or a new neural score; fixed lambdas/mixture penalty required |
| Singleton no-growth can miss useful joint actions | Known complementarity mechanism with complete specific proof; exploratory auxiliary experiment | Appendix complementarity; Das–Kempe/Elenberg sources; 256 diagnostic configurations | Frozen deliberately complementary features; more trials, large output norms, heuristic unbounded-loss gate |
| Semantically specialized neurons, architectural optimality, universally useful entropy/CMI rule | Unsupported | No such claim is made | Requires a new operational definition and independent evidence |

## Adversarial corrections retained

1. Later candidate random streams initially diverged across methods because different operations consumed different random numbers. Preserve the first pilot/code; fix per-event initialization before confirmation.
2. Initial sampled-pool baseline did not actually expose every available label and reset Adam per chunk. Preserve it; add persistent minibatch cycling with actual unique-label tracking. It is an offline comparator with an explicitly different optimization schedule.
3. Do not mix SSD matrix arithmetic into parameter-example updates; separate proxies.
4. The first sequence witness had a constant all-positive target, removable by an intercept update. Preserve the unsigned files, then replace with known alternating signs. Label reflection proves the same testing law while the target is nonconstant. No minimal architecture claim follows.
5. Paired-loss-only means the entire observable interface, not merely inability to retain raw labels afterward; otherwise raw labels could be encoded into decisions/timing.
6. Distinguish the restricted lower-bound interface from the actual trained controller's historical supervised information and the stronger conditional-power premise.
7. Handle zero variance explicitly in the Bernstein proof; make the exact {0,epsilon} adequacy subfamily explicit.
8. An empirical-Bernstein stall need not be intrinsic. Run a separately frozen, new-seed betting follow-up with matched EB trajectories.
9. Fixed10 data-pool risk improvement does not dominate a smaller adaptive model in inference capacity. Add explicit caveat and post-hoc fixed-final-width pool diagnostic.
10. Warmup and ungated tails are outside deployed-checkpoint monotonicity; all such risk increases remain visible.

## Primary-source verification

Exact inspected locations/versions: research/independent_prior_art.md, independent_theory.md, implementation_review.md, and manuscript bibliography. The recent Huang (2026) fixed-representation certification framework is acknowledged; it already uses sequential KL/task-loss costs, so the project claims no first representation-certification framework. The narrower signed local-module comparison has not been externally certified novel.

## Independent checks

Independent inherited replay, gradient and structural-action checks, candidate-ascent finite differences, regenerated data/gate checks, evaluator-separation tests, complete main trajectory auditing and scalar-risk reconstruction are saved in results/. Agent agreement is not treated as proof. Complete theorem arguments, explicit assumptions and original raw outputs are the evidence.

## Completed follow-ups and their conclusions

- `betting_followup4096.json` and `eb_followup4096.json`:128 fresh task/seed/gate configurations,256 trajectories,2048 opportunities. Independent `audit_betting.py` reconstructs all1024 betting events and3072 product comparisons, and checks the paired EB arm. Residual betting-minus-EB risk is−.00861 on additive and−.02349 on interaction, with paired intervals excluding zero. Random also improves and remains better on interaction; accepted wider models cost more subsequent training. This is a controlled application of a known statistical method.
- `pool_capacity_diagnostic.json`:64 explicitly post-hoc fixed-final-width, full-label-pool runs. All133120 labels consumed in each, final width and update proxy matched to the original residual run. Offline pooled optimization has lower mean risk in every task. It retains retrospective-width, offline-data-timing and different-optimizer caveats.
- Default end-to-end reproduction completed successfully: full saved-result audits, independent re-training of complete main and betting interaction histories, figures, LaTeX,195 prior-file hashes. Numerical outputs match; elapsed times are not expected to reproduce.
