# Independent code review and disposition

2026-10-11. A separate agent reviewed the protocol, runner, correctness checks, copied historical reference and both smoke archives without modifying code or running training. This is internal independent criticism, not external peer review or formal verification.

No direction-selection or declared-cost parity defect was found in the inspected code. D computes historical proposals but never uses their task direction. D/L equality is asserted after every event for parameters and optimizer state. H/D/L actual minibatch hashes, sizes, visits, fitting cost and ages are asserted; H/D category costs reconcile. At 3.2M per event, L withholds 2,272,876 units over seven events; H and D each spend 22,398,593, R spends 22,398,551, and terminal remainders remain explicit.

Findings and disposition:

1. Proposal archival conversions and dictionary creation occur within the measured learner block, and H/D have more proposal metadata. **Accepted.** The report states this; timing is descriptive and no proposal-runtime efficiency conclusion is drawn. Frozen training source/results are retained.
2. Working-array estimates copied from Phase6 omit transient overlap with previous fit arrays and retained proposal temporaries. Process RSS includes the entire runner/archives. **Accepted.** No verified learner peak-memory claim is made; report discloses the omission. Model-array shapes/counts remain valid.
3. H−D is a total downstream intervention on direction selection, not isolated historical-information value or autonomous growth. **Accepted.** Report uses that estimand and separates the prototype.
4. L−R changes terminal minibatches, data visits, ages and optimization trajectories as consequences of extra fitting. **Accepted.** Report calls it fitting allocation/opportunity, not pure update-count causation.
5. AUC must use shared log allocated total work, not each arm's executed work. **Verified.** Analysis uses `log(7*budgets)` for every arm; actual work is separately tabulated and used only in explicitly labeled trajectory plots.

Teacher interface/evaluation order follows the documented discipline; neither the reviewer nor report calls it operating-system isolation.
