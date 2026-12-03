# Phase 6 deliverable and evidence index

All paths below are relative to this new Phase 6 directory. The original staging directory is `/Users/question/Documents/Codex/2026-10-06/task/phase6_work`; its contents are preserved. The installed Mac project directory is recorded in `qa/source_install_receipt.json`. No Codex UI metadata was changed and no experiment was repeated to change conversation visibility.

## Read first

| File | Purpose |
| --- | --- |
| [README.md](README.md) | Outcome, environment, commands and reproduction scope |
| [PHASE6_DECISION_ZH.md](PHASE6_DECISION_ZH.md) | Chinese decision and bounded next steps |
| [Chinese PDF](output/pdf/phase6_decision_zh.pdf) | Six-page mobile-readable decision note |
| [English PDF](output/pdf/phase6_working_paper.pdf) | Eleven-page working paper, proofs, methods, results, limitations and references |
| [LaTeX source](manuscript/main.tex) | English manuscript; author and theory in adjacent files |

## Research identity and raw runs

| Location | Evidence |
| --- | --- |
| `experiments/PROTOCOL.md` | Original locally prospectively locked scientific protocol |
| `experiments/PROTOCOL_CLARIFICATIONS.md` | Exact no-future-access and timing terminology; no changed endpoint or algorithm |
| `experiments/design_freeze.json` | Protocol and initial configuration hashes before smoke/development |
| `experiments/development_freeze.json` | Repaired runner and development source identity |
| `experiments/confirmation_freeze.json` | Selected learning rates and analysis source frozen before confirmation |
| `experiments/confirmation_primary/` | 256 independent teacher/data seeds × four methods × five budgets = 5,120 trajectories |
| `experiments/confirmation_secondary/` | Null and noiseless rank-two tasks, 32 seeds each = 1,280 trajectories |
| `experiments/age_sensitivity/` | Local age on 32 reused primary seeds = 640 trajectories |
| `experiments/development_lr0075/`, `development_lr015/`, `development_lr03/` | 16 development seeds, three rates, 960 paired trajectories in total |
| `experiments/smoke/`, `smoke_memory_fix/` | Both 32-trajectory smoke runs; previous memory-estimate evidence retained |
| `experiments/source_snapshots/` | Original and frozen source snapshots |

Each run directory contains its manifest, raw teacher/observation NPZ files, per-seed trajectory JSON, and completion index with hashes. Per-invocation stdout logs are adjacent to the directories. No nonfinite, failed or poor-performing seed was silently removed.

## Statistical outputs and audits

| Location | Purpose |
| --- | --- |
| `analysis/development_selection/selected_lrs.json` | Complete development scores, selected rates, work and time costs |
| `analysis/confirmation/analysis_summary.json` | Exact primary decision and input identities |
| `analysis/confirmation/seed_auc.csv`, `contrasts.csv`, `points.csv` | Seed AUCs, primary comparisons and full budget grid |
| `analysis/confirmation/all_seed_results.csv`, `all_seed_costs.csv` | Every confirmation trajectory's endpoint and charged cost categories |
| `analysis/confirmation/target_*`, `compression_*`, `age_paired_*` | Complete secondary summaries and paired rows, with nonattainers retained |
| `analysis/confirmation/figures/` | Vector PDF and PNG figures; distribution diagnostic explicitly post-analysis/descriptive |
| `reviews/implementation_statistical_audit.md` | Independent implementation, statistics and saved-state audit |
| `reviews/saved_primary_audit.json`, `saved_secondary_audit.json`, `saved_age_audit.json` | All 7,040 trajectories / 49,280 events / 112,640 risk reconstructions checked |
| `reviews/final_statistics_audit.json` | Independent AUC/IUT/bootstrap and fixed-width tail diagnostics |
| `reviews/final_manuscript_review.md` | Final numerical and scope review of both manuscripts |
| `qa/pdf_visual_qa.json` | Final PDF identities and rendering checks |
| `qa/preexisting_manifest.json` | Original 1,936-file preservation baseline |
| `qa/preexisting_integrity_after_experiments.json` | All originally manifested files unchanged after experiments |
| `qa/release_manifest.json`, `qa/source_install_receipt.json` | Final installed file inventory and byte-hash verification |

## Library review bundle

`output/phase6_review_bundle.zip` contains code, configuration, source freezes, all statistical CSV/JSON outputs, figures, manuscripts, PDFs, audits and reproduction instructions. It is an explicitly compact review/reproduction-source bundle: the approximately 1.8 GiB of raw per-event JSON and observation NPZ files remain in the complete local project and are **not** included in the Library ZIP. Re-run commands are supplied, and archived raw runs can be reanalysed without training on the Mac. The review bundle's file manifest records exactly what it includes and omits; it does not claim to be a full raw-data archive.

The primary experiment and all planned controls are complete. Future mechanism-matching, lower-budget or broader learning-rate studies described in the Chinese note are proposals only and were not executed in this increment.
