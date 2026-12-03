# Can different branches make different growth decisions?

The first round's I-94 run opened one post-deployment split. Local and global weighting then agreed on every forecast. Round two asks when the additional freedom to choose independently across branches earns its predictive and computing cost. Keep the entire fixed deployment horizon for every arm.

| Workstream | Artifact | Lead check |
|---|---|---|
| Growth theory | Derive realized cumulative local minus global loss, including the conditions for each sign | Verify the identity by multiplying probabilities on interleaved routes. State precisely where disjoint-route factorization applies. |
| Real-stream evaluation | Lock a new chronological deployment and report FTRL, frozen, hard, global and local | Reconcile split topology, all outcomes, forecast times, per-route contributions and cumulative losses. |
| Reversible splits | Pair signals with different durations on different branches | Check all seed-level outcomes and examine whether route-specific preference predicts a local win. |

Distinguish three counts: all post-deployment promotions, distinct deployment leaves with a promotion, and promotions nested under a newly opened split. Independent weighting across deployment leaves and retaining an intermediate parent below a new split are distinct ways local predictions can differ from the global pair.

**Decision.** A controlled local win tests the mechanism. A prospective win against the global comparator supports another transfer test. Selection for practical use also requires comparing losses with online logistic regression and frozen routing, and reporting search and parent-prediction costs. If local and global win in different regimes, test an equal-prior mixture over the two policies as a separately identified challenger. Preserve the simpler incumbent when both predictors agree.

**Secondary lead analysis.** At the deployment cut give one half of the prior to the local learner, one quarter to the hard learner and one quarter to the frozen learner. A single policy-wide posterior then assigns weight according to cumulative forecast likelihood. This analysis is outside the five-arm Beijing primary protocol and was specified before its outcomes. Report full-stream loss and additional state. Also decompose local minus global into (i) using a separate hard/frozen weight in each warm leaf and (ii) any further change from nesting. Keep these two contrasts signed and additive.
