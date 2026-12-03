# Phase III resumable status

Completed research checkpoint: 2026-09-13 local / 2026-09-14 UTC. All launched experiments and reviews have finished. No background computation or automatic continuation is implied.

## Authoritative deliverables
- `output/repeated_neural_growth.pdf`:23-page English manuscript, complete proofs,8 figures and3 tables; all LaTeX and bibliography in `manuscript/`.
- `中文研究说明.md`:Chinese explanation of the question, new results, strongest positive/negative evidence, costs and remaining gaps.
- `README.md`, `EVIDENCE_LEDGER.md`:commands, source/evidence distinctions, limitations and corrections.
- `output/phase3_research_bundle.zip`, `output/artifact_manifest.json`:portable project/evidence package with hashes, including prior-phase reproducibility dependencies.
- `results/pdf_qa.json`:final PDF build/render checks.

## What was actually completed
1. Read PHASE_III_RESEARCH_BRIEF_EN.md and PHASE_III_HANDOFF_EN.md in full. Existing project was already extracted; local ZIPs were prior release archives. Source PDFs found at root `output/pdf/irreversible_representation_growth.pdf` and `phase2/output/realizable_neural_growth.pdf`; both hashes match the handoff exactly.
2. Isolated new work in phase3/. Preservation manifest covers195 original evidence/code/source files. No earlier-phase evidence was changed. Selected original Phase II numerical replays match exactly.
3. Used three independent investigators for mathematical formulation, alternative action-horizon/prior-art research, and adversarial theory/code/result review. Full reviews and counterexamples are retained.
4. Implemented ordinary-start repeated neural fitting with learned residual, shuffled residual, random, covariance and SSD proposals. The controller can grow, continue or retain parameters; every branch and rejection is logged.
5. Ran two exploratory pilots and three frozen main confirmation batches:192 task/seed/protocol configurations,832 controller trajectories,6656 opportunities. All saved histories passed independent audits; maximum reconstructed risk error1.11e-16.
6. Proved Brier gain/movement/variance identities, explicit worst-case testing cost, a signed nonconstant stationary neural-module fresh-audit lower/upper bound, and a constructive shared-evidence escape. Prior testing tools are credited. The lower bound has a restricted paired-loss-only observation channel and conditional power requirement; it does not lower-bound the trained learner.
7. Preserved the initial unsigned constant-target witness after a reviewer noted that an intercept solves it. The signed correction and exact label-reflection argument are in the final theorem; both original and corrected diagnostics remain inspectable.
8. Ran16000 supplied-module sampling repetitions plus256 independent complementary-feature/readout configurations. These auxiliary examples are not presented as ordinary hidden-parameter training or as novel general complementarity theory.
9. Because the EB confidence floor proved conservative, froze and ran128 additional new-seed betting/EB configurations,256 trajectories and2048 opportunities, with two proposal methods. Together with main confirmation:1088 trained trajectories and8704 opportunities, excluding pilots. All1024 betting-arm opportunities and3072 e tests independently reconstructed within3.98e-13 in log e.
10. Ran64 explicitly post-hoc fixed-final-width, full-label-pool diagnostic models. Actual width and update proxy are matched; offline timing, optimizer and retrospective-width caveats remain.
11. Regenerated figures/tables, compiled the23-page PDF without warnings/overfull boxes/undefined citations, inspected all pages and final references/figure pages. Author metadata remains blank.
12. Ran default end-to-end reproduction: all saved-result audits; full re-training of main interaction seed61000 with five methods and betting interaction seed63000 with two methods, including controls; output comparison; figures; LaTeX; prior hashes. Passed in32.18 seconds on this recorded runtime (not a hardware-efficiency claim).

## Actual conclusions
- Repeated trainable growth and later no-growth occur in ordinary stationary nonlinear tasks; null and linear tasks remain small under the valid gates.
- Residual scoring does not consistently beat random. In the main larger-audit interaction task it is worse by+.003168±.002128 Brier (paired95% interval half-width); the fresh betting follow-up also favors random in that task.
- The established betting gate substantially improves the smaller-audit trajectory without losing the finite-sample acceptance argument. Residual betting-minus-EB differences are−.00861 additive and−.02349 interaction; paired intervals exclude zero. More accepted capacity raises subsequent training/probe work by about20.6%/22.4% and adds product calculations.
- Much EB4096 stalling is its sufficient-bound linear floor, not empirically established minimax impossibility. The follow-up demonstrates an avoidable gate limitation.
- Fixed models can use the audit labels for fitting. Same-final-width pooled models have lower mean risk in every task at matched training/probe proxy; these are post-hoc offline controls with different minibatch optimization, not universal online dominance.
- No general entropy/CMI growth principle, semantic specialization, architecture-optimality theorem, efficient arbitrary holdout reuse, continual-learning result or deep real-data validation is established.

## Commands and reproducibility
From the project root:
`OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MPLCONFIGDIR=phase3/tmp/mpl .venv/bin/python phase3/code/reproduce.py`

`--full` reruns all main/betting confirmation batches into separate replay files; it is provided but was not itself run at release. The original full batches were actually executed, and representative complete histories were independently retrained. `--diagnostics` regenerates the seeded auxiliary raw diagnostics. Main JSONs retain exact commands, configurations, seeds and source hashes. Additional scripts: `pool_capacity_diagnostic.py`, `audit_betting.py`, `package_release.py`. Main and follow-up protocols are separately frozen in `research/CONFIRMATORY_PROTOCOL.md` and `research/FOLLOWUP_PROTOCOL.md`.

## Next concrete research step
Develop a controller that preserves reusable information from full training/audit histories while candidate directions themselves change with training. First specify a valid reuse protocol and its information/cost account, then compare it with the present fresh betting gate using pre-fixed new seeds and equal final-capacity/data-allocation controls. Test learned multi-unit proposals only when single-action stopping failures justify the extra candidate work. The current scripts and signed witness provide baselines; no future result is claimed.

## Boundaries
No paid compute, external private-data upload, publication, submission or system-wide installation. Existing local NumPy/SciPy and LaTeX/Poppler were sufficient. Public papers were read through available primary-source access; a betting-paper direct download failed but the full primary PDF was inspected through browsing. No unresolved permission or runtime block is being concealed.
