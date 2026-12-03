# Phase 8 v2 — curvature degree and source-weight dependence

Author: Wenyu Huang, University of California San Diego. Date: 7 October 2026.
Status: local research working paper with internal independent proof checks and reproducible finite numerical checks. Not externally peer reviewed; historical priority is not established.

Start with `output/pdf/phase8_decision_zh.pdf` (Chinese decision report) or `output/pdf/phase8_curvature_hierarchy_v2.pdf` (complete 37-page English paper). Editable report: `PHASE8_DECISION_ZH.md`. Full paper sources and build instructions: `manuscript/README.md`.

## Actual results

- The imported v1 equal-mass four-state two/three-output envelope is internally re-audited: deterministic and stochastic Theta(r/log r), where r is curvature degree.
- The new positive-weight four-state construction gives Omega(r²/log²r) when weights and posterior gaps may degenerate with degree. The available general two-capacity upper bound remains O(r²); the log² gap is unresolved.
- The new arbitrary-finite-source all-capacity bound is 256 r² [2 log(64r²)+1/4], improving the previous coarse O(r⁴) order to O(r² log r). It includes positive real weights and zero optima. Constant curvature is handled separately with factor32.
- These are existence/obstruction results about excess distortion. No neural training benefit, optimal unrestricted-weight order, or nonvanishing absolute excess loss is asserted.

## Evidence and reproduction

- `research/audit/`, `reviews/`: independent baseline and extension proof reviews and finite exact checks.
- `research/extensions/`, `research/all_capacity/`: separately reviewed full proof inserts.
- `research/experiments/results/EXPERIMENT_REPORT.md`: actual completed work, negative results, stochastic brackets, normalization and precision boundaries.
- `research/experiments/code/reproduce.sh`: existing-environment reproduction, no installation. Configurations, raw vectors, seeds, figures, two retained initial failures and final successful logs are included.
- `research/prior_art/SOURCE_LEDGER.md`: 15 primary sources with locators and access limits. Lin original full text remains inaccessible. Classical polynomial and geometric tools are attributed.
- `qa/import_validation.json`, `qa/import_install_receipt.json`: safe local import and old-file protection.
- `qa/pdf_review.json`, `qa/paper_build/`: build and visual checks.
- `qa/source_install_receipt.json`: generated only after final non-replacing installation and source-hash verification.

## Immutable input provenance

Two user-downloaded ZIPs were found in the desktop source project; their unchanged copies and unpacked members are under `imports/`. All 8 v0 and 15 v1 internal checksum entries passed. A separate import is installed at source-project `phase8/import_20261007_2002/`. Neither these imports nor earlier phases are edited.

The standalone prior-art-followup ZIP and final cloud handoff JSON were not among the local files. Their contents and external digest comparisons have not been verified. Imported historical reviews can describe earlier states; current mathematical status is in this v2, not inferred from old filenames or PASS labels.

The six specialist agents were requested explicitly with model `gpt-6-astra` and reasoning effort `ultra`; the interface does not independently attest the backend model version or coordinator model. No dependencies were installed, no training was launched, no commit/push or submission was made, and no third party was contacted.

The one-to-two-week route in the Chinese report is a proposal, not completed work. User review of these concrete deliverables should precede any broader training or external submission plan.
