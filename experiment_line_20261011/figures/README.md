# Figures and interpretation

All figures are generated from saved outputs, not schematic data. PNG for viewing and vector PDF for reuse.

- `benchmark_tradeoffs`: final official-test accuracy versus dense allocated parameters and cumulative all-branch training work. Faint dots are all six seeds; large dots are means. Same-path-epoch arms have different total costs. The cost-matched scratch square uses the full controller cap; its width selection depends on the controller and the displayed scratch cost excludes discovery (report gives combined cost).
- `benchmark_ce_tradeoffs`: same axes using official-test cross-entropy. This is necessary because cost-matched scratch improves accuracy but worsens CE.
- `benchmark_trajectories`: actual width histories (all seeds) and structure-holdout CE against cumulative work. Structure data guide selection; these curves are not test curves.
- `unit_contributions`: immediate individual ablation versus two-epoch recovered CE cost against a refitted continuation; and fraction individually recoverable at tolerance.002. Test evaluator only, no structural feedback. Individual units are not independent replicates; simultaneous removals may interact.

Mechanism figures are in `../mechanism/figures/`, generated from its separate raw synthetic experiment. No cross-model empirical validation is implied.
