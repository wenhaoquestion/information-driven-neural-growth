# Phase II resumable checkpoint

Updated: 2026-09-13. The companion study and release are complete at this checkpoint. All launched calculations and training runs have finished; no continued background execution is implied.

## Authoritative outputs
- `output/realizable_neural_growth.pdf`: 18-page English companion manuscript, four result figures and two result tables; complete LaTeX under `manuscript/`.
- `中文贡献说明.md`, `EVIDENCE_LEDGER.md`, `README.md`: Chinese contribution account, claim/proof/data mapping, exact commands.
- `output/phase2_research_bundle.zip`: portable research package; file hashes in `output/artifact_manifest.json`.
- Phase I remains unchanged; `baseline/phase1_snapshot.zip` and `baseline/sha256.json` preserve 63 starting files.

## Completed scientific work
- Audited load-bearing Phase I proofs; original-code and independently enumerated joint-risk calculations agree at L=16,64,256,2048. No material core error found.
- Proved an actual tanh local-minimum task pair with identical passive activation/label/residual observations, exact immediate-operation obstruction, context-informed descent, and matching necessary/sufficient sample order.
- Proved a same-width positive normalized split separation: fixed proportions harm even-parity tasks locally; p(t) proportional to t^(d−4) yields order t^(2d−4) descent with preserved weighted incoming mean. Fixed intercept, oracle direction/coefficient, singular zero-output boundary and tiny effects remain explicit.
- Ran 66 high-precision population operation cases; independently checked 40 cases by full hypercube enumeration, including adverse coefficients. Added independent d10 checks and saved finite-radius failure.
- Ran 20,000 finite-iid raw-score tests; supplied-parity comparison has privileged feature knowledge. This estimates a particular score's difficulty, not minimax parity sample complexity.
- Ran 1,280 finite-sample neural bridge configurations and two separate 96-configuration information-score studies, plus preserved pilots. Every actual trained neural parameter is explicit; oracle data, candidate fits, validation labels and compute proxies are separated.
- Audited code independently, found and corrected antisymmetric-proxy/actual-operation mismatch through a fresh aligned-score run. Preserved the localized entropy proxy's positive result as well as CMI nulls and overfitting failures.
- Inspected closest primary papers beyond abstracts. SSD/signed splitting/Firefly are prior; Ding–Li–Sun 2026 already covers general boundary-weight escape. Novelty is restricted to the exact constrained witnesses/rates and evidence package.

## Verification at release
- `.venv/bin/python phase2/code/reproduce.py --full` passed: all three principal neural ensembles rerun into separate replay files, compared against saved runs (relative 1e−9 / absolute 1e−11), independent checks and figure generation passed.
- Complete replay/check/build wall time: 153.97 seconds on the recorded local CPU environment.
- Phase I hash checks: 63 unchanged files. LaTeX: no undefined references, missing characters or overfull boxes.
- All 18 rendered PDF pages inspected; figure/table pages also inspected at full rendering size. QA report: `results/pdf_qa.json`.

## Actual conclusions and remaining gaps
- Empirical curvature direction helps at the designed stationary checkpoint under 30 updates; at 300 updates its four-state advantage essentially disappears. Ordinary pretraining/random starts weaken or remove the effect.
- Fresh aligned quantized CMI has no resolved advantage over random in three tasks. This is neither an equivalence claim nor a rejection of all information-driven methods. Entropy-contrast helps one task; fixed width often wins.
- Validation gate can reject poor growth but costs another fitted branch and extra labels, with no proved coverage guarantee.
- No learned high-order boundary path, repeated lifetime adaptation, real-data/deep-network validation, general entropy trigger, or neural-cost interpretation of Phase I reassignment mass has been established.

## Most meaningful next work
1. Investigate a controller that jointly estimates operation benefit and decoder adaptation, with fresh-data or reusable-holdout guarantees; test beyond a single growth event.
2. Test whether the singular positive path remains useful under intercept refitting and practical parameter/norm/compute budgets; do not hide its vanishing absolute gain.
3. Extend independent novelty comparison specifically against Ding2026's boundary proof and local-learning information-channel results before claiming publication-level originality.
4. Address real-data and checkpoint-selection robustness only with controls that preserve capacity/data/training accounting.

Deferred alternatives: Phase I source-mass rate gap and the existing IB onset draft remain separate unresolved projects; neither was passed off as the new trainable advance. No access or resource blocker prevented the completed scoped study. Broader scientific claims require new evidence, not permission to reuse existing results.
