# R04-E02-R1 source correction scope

Coordinator assignment: HB05-C-E01 / `EXPERIMENT_COST_REVISION_R04_E02_R1_EN.md`. This responds to the theory's concrete revision disposition (`DESIGN_DISPOSITION_v1.md`, SHA256 `fbd3c9789f4d43a220db0926029f044010378240ff680e9788da6ee893066d4b`) and the independent coordinator paired-selection audit. The original R04-E02-M001 question has a written **revision required** disposition; this is a correction to that reviewed issue, not a second candidate or a repeated interpretation task.

Only these semantics change or become explicit:

1. Paired mean gain and paired ddof=1 SE are explicit selector inputs. Eligibility uses the paired mean; independent mean CE still determines the original score tuple.
2. Every outgoing squared norm actually computed is validated before eligibility filtering. All retained units are already eligible at this fixed candidate's reachable deletion slots.
3. Later all-unit immediate/recovery diagnostics cover every complete failure-free cohort even when feasibility fails. Partial/failed cohorts do not trigger automatic diagnostics or replacement fitting.

The source diff contains only the module revision label and the two helper definitions. The witness retains v1's incorrect acceptance relative to the inherited interface; it is not rewritten or deleted. All other functions, constants, scalar cost formulas and simulation logic are retained. No full cost-history rerun is necessary if the independent AST and accounting checks establish that these remain unchanged.

The source-level selector can be corrected without training. These checks cannot establish the future adapter's numerical equivalence, state/optimizer transitions, common-control operation mapping, durable failure behavior, developmental quality, unit usefulness or real hardware costs. All previously declared adapter/pre-fit obligations remain open. The four-seed protocol is unexecuted and supplies no authorization to implement an adapter or fit data.

R04-E01 remains a completed, inconclusive pilot. Both whole-project research and complete-formal-coverage gates remain unmet. Any scientific claim or numerical rollout still requires the coordinator's separate decision.
