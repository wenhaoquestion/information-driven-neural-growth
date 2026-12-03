# M5 status

- Task: P09-M5-TOTAL-SHARP.
- State: completed — matching general total-risk order proved.
- Main theorem: T6(gamma)=Theta(sqrt(log(1/gamma)/loglog(1/gamma))) as gamma tends to zero.
- Finite-gamma bound: T6(gamma)<=sqrt(1+(L+1)/log(L+1)), L=log(1/gamma), for every 0<gamma<=1/6.
- Normalized asymptotic bounds: liminf>=1/(2+2log2), limsup<=1. Best constant and existence of a normalized limit are not claimed.
- Fixed model retained: binary Shannon, exactly six distinct interior posteriors, original masses at least gamma, arbitrary noncontiguous deterministic same-hierarchy cells, at-most capacities 3/4, flat total-risk denominators including H0.
- New scientific input: complete four-aggregate entropy merge lemma with C=(L+1)/log(L+1), followed by the two-hierarchy balance. The coordinator's SEED_PROOF.md supplied the strategy and threshold.
- Accepted lower input: M4's exact six-state family statement, same model and minimum mass gamma=e^-L. Only its interface was used; no M4 proof, pair table, or supplementary structural result was re-audited.
- No overlap-classification dependency, no contiguity assumption, no change to excess-risk denominators, no stochastic hierarchy.
- Additional boundary result: a three-aggregate example has min merge/H~L/(2log2), proving the four-cell lemma cannot be applied to the capacity-2/3 fine level.
- Additional upper-only corollary: the same bound holds at adjacent capacities k/k+1 for k>=3 in the finite distinct-interior binary model. No other-capacity matching lower bound is asserted.
- Validation: independent entropy, hierarchy, and adversarial scope checks found no blocking flaw. One subsequent narrow read of THEORY.md also confirmed the finite-gamma proof, total-risk identity, balance, accepted-lower interface, and upper-only corollary without a blocking issue. Main theorem is documented in THEORY.md; Chinese report in RESULT_ZH.md.
- Numerical/training runs: 0. Numerical/training runtime: 0 seconds. No lock acquisition needed for pure analysis. No installation, paid action, upload, old-certificate rerun, or user-chat contact.
- Control snapshot: all three live STOP paths absent; THREADS.current_plan=CONTINUE13_TOTAL_SHARP_ZH.md, RESUME10 active, P09-M5-TOTAL-SHARP present in active_task_ids.
- Write scope: only round5_total_sharp. Existing SEED_PROOF.md, DISPATCH.json, prior round directories and root controls remain unchanged.
- Next single proposed scientific question: in the same six-state model, does one hierarchy simultaneously evaluated at capacities 3/4/5 retain worst-case order sqrt(L/logL), or does multilevel compatibility force a larger order? This batch does not investigate it.
- No external priority, best-constant, nonvanishing absolute-risk, or trainable-network benefit claim.

## Deliverables

- THEORY.md: full finite-gamma theorem, entropy lemma, model and hierarchy proofs, matching M4 interface, three-cell boundary, adjacent-capacity upper corollary, provenance.
- RESULT_ZH.md: Chinese scientific result and precise limitations.
- entropy_check.md: independent proof and attempted falsification of the four-cell lemma.
- hierarchy_check.md: independent deterministic hierarchy and lower-bound-interface proof.
- scope_check.md: adversarial edge cases and scope boundaries.
- protocol.md: pre-analysis plan and resource constraints.

The assigned matching-order question is complete. No follow-up research, best-constant optimization, or repeated validation of closed results is started automatically.
