# Round 3 experiment interface

2026-10-11. Compact-baseline diagnosis completed. The result remains exploratory because both digit test sets are exposed.

Dynamic reference menu and optimizer are frozen from round2: cached full, cached q1 screen and cached grow-only; width8 start; tanh hidden features and all readout/hidden coordinates trainable; local-age Adam with retained moments and global clipping5. Continuation is paid, shares candidate streams, and screen shadow data remain in round2. No new theoretical screen is adopted.

Q1 scratch models use each dynamic final width but fresh parameters/moments/ages. Equal seeds match minibatch order, not initial weights when width differs. Q2 searches independent widths8/12/16/24/32 under the screened arm's historical task-specific tuning-work budget. Rates/schedule/stopping use only training-side development. Both test sets remain exposed exploratory resources.

See PROTOCOL.md for complete prospective allocation and cost assumptions. FORMALIZATION_INTERFACE.md records exact source-linked definitions and separates deterministic claims from empirical observations. Theory/formal-verification artifacts are read-only dependencies, never blockers for this execution.

Observed Q1: at mean width14.875, screened dynamic CE0.204825 versus same-width scratch0.211957; scratch-minus-dynamic interval [-0.028352,+0.042616] and fitting/checkpoint work ratio0.681136. The +0.005 criterion fails; this does not prove the dynamic path is better. Fixed16 CE0.235733 at width16 is cheaper but also fails. Q2 budget search selects width24/cosine120/lr0.03, CE0.226013, so it does not match the compactness or CE criterion. Accuracy increases in fixed controls while CE worsens; no metric substitution or post-test calibration is performed.

The surviving object for theory is an unresolved quality/cost tradeoff, not established structural superiority. Conditional-width scratch resets all optimizer information; its fitted model has the exact same dense shape. Discovery-inclusive accounting charges the dynamic width supplier and tuning, with explicit reused-width versus repeated-discovery formulas. Empirical probability quality is not implied by a deterministic CE identity or update theorem.

The theory round3 continuation-coupled proposal is contextual only and was not adopted into the frozen controller. Existing round2 shadows remain relevant paid-for-candidate evidence. No new ablation, replacement or screening guarantee is claimed. No expensive or additional exposed-test experiments are launched after this result.
