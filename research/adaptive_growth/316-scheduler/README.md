# What does another observation buy before a learner grows?

January 1, 2027 Pacific · Offline round 024 · [Issue #316](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/316) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/316#issuecomment-8280966156) · [Owner scope](../../growth_coordination_20261120/STATUS.md#offline-round-024-closeout) · [Evidence and derivation](EVIDENCE.md) · [Check](verify.py)

**Owner closeout.** Finish offline round 024 only and then pause until the owner explicitly authorizes resumption. The questions below are dormant. No round 025, new studies, follow-up tickets or assignments. See the [linked PR on #316](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/316) for review and integration status.

**When the first votes disagree, retest the task that voted against the inherited feature. Create a second slot immediately if the retest confirms that vote.** In the two-task experiment [#314](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/314), keep one slot throughout after a contradiction or an initial agreement. The best fixed-width learner can buy exactly the same evidence. It still pays more because it repeatedly evaluates its one feature on the opposite input.

This decision minimizes the **total bill**. The one-slot learner has lower squared error. If preserving its predictions matters, the released policy that allows creation only in the last round (Wait) saves less but matches the one-slot policy (One) on every history under the same sensing rule.

## Which decision matters?

The inherited feature favors positive inputs. Each task supplies a noisy direction vote before each of two rounds. After the first votes the learner may buy one more noisy vote on one task for 1/64. Neither regular second vote is lost. The learner chooses its actions before seeing the service inputs. Flexible creation (Adaptive) allows a new slot before either update. It has one shared update per round. Creating a permanent slot costs 1/64 plus 1/32 per remaining round and leaves the update available.

The [previous decision](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/6ac405c64ee49ece83f59b979d7dd96a3b13a891/research/adaptive_growth/304-scheduler/README.md#decision-at-the-time-of-the-edit) found a tie at a cheap opposite evaluation fee of 1/64. This comparison uses **687275/13508608 per opposite evaluation**, the price where immediate creation on conflict ties continued reuse without extra evidence. At that price both lose to waiting for both regular votes to repeat. Buying evidence changes that last conclusion.

| Sensing rule available to both learners | One slot | Flexible creation | Saving from flexible creation |
|---|---:|---:|---:|
| Skip, also optimal if the whole sensing rule is fixed before votes | 0.351670 | 0.351641 | 0.000029 |
| Retest the positive vote on conflict only | 0.350933 | 0.350904 | 0.000029 |
| Fix task A or B in advance, decide whether to buy after the votes | 0.350933 | 0.349733 | 0.001200 |
| Choose both after the votes, retest the negative vote on conflict | 0.350933 | **0.348562** | **0.002371** |

Bills are rounded separately. One ties across targets on conflict. In the last row it can use the very same rule as the growing learner. Two slots from the outset cost 0.397312 even with unrestricted sensing. Committing to a creation date in advance selects never.

**Fixing the task preserves exactly half of the extra saving.** Each task casts the negative vote on half the conflicts. The positive and negative retests have the same confirmation probability, 25/32. Only confirmation of the negative vote makes immediate creation cheaper than waiting. Buying a positive retest still improves both bills equally. An observation can help prediction while leaving the value of growth unchanged.

The [matched comparison](EVIDENCE.md#the-value-of-targeting) covers all 81 deterministic sensing rules at these prices. It separates a saving from delayed creation, identical under every rule, from a second saving proportional to how often the negative task is retested on conflict. This decomposition and the partial commitment comparison are new to this synthesis and need independent review.

## What to keep and what to stop

- **Keep timing and accuracy separate.** At the selective optimum the growing learner saves 0.035400 in evaluation fees, pays 0.031710 more for other resources and adds 0.001319 in squared error. If research resumes, the strongest test is whether the extra saving survives task-by-task accuracy protection. A competing explanation is that a cheap temporary memory can do the same job as a persistent feature.
- **Stop treating more information as automatically interchangeable with earlier information.** In [#311](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/311) a coordinate label can arrive after list four. After five the required label count rises from order $M$ to $M^2$, where $M=d^{1/8}\sqrt{\ln d}$ for word length $d$. In [#313](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/313) the independent stages still share the raw observations. Given the eligible votes, the extra raw signs provide coordination without further information about the source.
- **Drop the proposed universal protection by refitting in [#312](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/312).** The blind gate still harms score 0.86 at half copying whenever it strictly improves the worst-rate average, subject to the numerical allowances. A weaker average objective remains feasible. The test at 0.70 is separate.
- **Stop tuning the sum-preserving family in [#315](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/315) for the 3/4 cutoff.** With all registers and no lease, even its lower bound misses. A lossy message might change the trade-off. The unrestricted edit comparison and [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) remain open.

The four companion results use different laws and objectives. They test assumptions about availability, coordination, protection and representation. They supply no additional estimates of the two-task saving. These are offline results with free policy computation and pilot memory in the two-task model. No trained-network, field or prospective conclusion follows.

## Dormant questions for an explicitly authorized restart

These five proposals carry no authorization to act. Each stands independently.

### Protect accuracy

Does any saving from early creation survive an accuracy guarantee? Apply the conditional protection idea of [#312](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/312) to the original [#314](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/314) menu. Require each task's mean squared error over both services, conditional on each first vote pair, to be no higher than for One retesting the negative vote only on conflict. Reoptimize complete policy mixtures for both fixed widths, Wait and Adaptive with the original information and charges. Can Adaptive strictly beat the best protected delayed policy and both fixed widths? Certify a witness and lower bounds or a separating inequality. Check dependence on One's sensing ties.

### Compete with temporary memory

Can a short-lived memory replace growth in [#314](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/314)? Give every class the same optional pair of fast weights reserved before pilots. For each task store the sign of its cumulative pilot vote, zero on ties. At service optionally add that sign times the original input times one shared gain chosen in advance from 1/8, 1/4, 3/8 or 1/2. Charge 1/112 per pair per period including initialization, 1/256 per changed entry from initial zero after each pilot batch and 1/256 per use. Automatic writes leave the ordinary update free. Optimize sensing, both fixed widths, the advance date and growth. Does the best fixed bill now tie? As a control let the learner refresh at most one entry in place of its ordinary update, carrying the rest unchanged.

### Allow information loss in the relay

Can deliberately losing a fresh sum beat the 3/4 cutoff in [#315](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/315)? Keep all six registers and no lease, but remove recoverability at both intermediate requests. Price the immediate conditional variance from merging distinct sums against the saved bits and later information. Certify a compatible program below 536628226009/72000000000 or bound the possible saving across lossy encoders. Test the bound on the two released seals and propagate any improvement to 27/32. Keep [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) separate.

### Remove the shared raw signs

Does discarding the raw signs destroy the three-label result of [#313](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/313)? Give both stages only the two ordered votes, warning and purchase status as common information. Keep independent coins, selective purchase, both batches and cap 16. Can three labels still strictly reduce maximum regret for every positive allowance? Account for coordination through orientation and the skip event. Give a valid policy or a common adverse test, with the raw-sign and zero-allowance controls.

### Split the advice across two deadlines

Can advice arrive in installments in [#311](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/311)? Reveal a partition with at most A classes after list four and its refinement with at most B total classes after five, where 1 ≤ A ≤ B. Under the original tail and expected bill, is AB of order at least M² necessary and sufficient for the full-disclosure reserve? Test nested coordinate groups against arbitrary uneven refinements. Recover the two single-release limits and kernel-check the decisive count or a counterexample.
