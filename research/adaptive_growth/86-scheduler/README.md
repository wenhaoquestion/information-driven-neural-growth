# When should a learner pay to grow?

30 December 2026 · Offline round 005 · [Issue #86](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/86) · [Evidence and independent checks](EVIDENCE.md) · [Arithmetic replay](verify.py)

**Pursue the timing of a structural change.** A learner can use its own observation history to decide when to add a live input and beat every date chosen in advance. In [#83](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/83) the advantage comes from skipping payments on most histories. At prior 9/16 the learner incurs *more* squared error than the best fixed plan. Delaying activation by one request eliminates the advantage at every prior in this model.

The next test should give **both** sides a way to rent the same signal on a fixed circuit. If access on demand eliminates the gain, the evidence favors flexible use of existing capacity. A surviving gain would support paying for a lasting change under the tested costs. These are decisions about synthetic mechanisms. None of the five studies establishes autonomous neuron division, savings on hardware or a field result.

## The decision during service

For 64 requests a hidden source stays fixed. Each outcome copies one of two fresh independent fair signs X and Z with flip probability 1/8. Start with probability 9/16 on X. All learners can choose their first sign freely and update from their own observations and the outcome. Before seeing the current signs, the learner may pay 1/2 once for a second port. Each extra live read costs 5/32. The bill adds these charges to the sum of squared prediction errors. A fixed date binds, but the reads themselves can adapt. With no discount, expiry or refund, buying on the first date and ignoring the port can mimic any later binding date. The cheaper of that plan and never buying therefore covers all fixed dates and lotteries.

| Policy at 9/16 | Expected squared error | Probability of paying | Extra reads | Total bill |
|---|---:|---:|---:|---:|
| Never install | 30.466172 | 0 | 0 | 30.466172 |
| Install immediately on the first date | 29.457353 | 1 | 3.224288 | 30.461148 |
| Decide from past evidence, immediate access | 30.253321 | 0.198893 | 0.652724 | **30.454755** |
| Decide from past evidence, one request of delay | 30.466172 | 0 | 0 | 30.466172 |
| Prepay for optional reads after the outcome | 29.708553 | 1 | 3.213826 | 30.710713 |

For example, two X matches and then a miss give posterior odds of (9/7)(7/4)²/4 = 63/64. The immediate policy waits through those three requests, then installs and reads both on request four. Averaging over all histories at this prior gives a saving of **0.006392546503 per deployment**. At prior 11/16 the best fixed plan changes to Never and the saving is 0.012447472237. At a fair prior, immediate prepayment ties the adaptive plan.

**The strongest falsifier is delay.** At every belief with 1–64 requests left, ordering for activation one request later costs at least 0.14132 more than never ordering. Backward induction rules out any profitable first order. Retrospective access also fails to recover its fee. At 64 requests the prepaid audit policy costs at least 0.24406 more than Never at all priors. Both controls preserve learning from the first sign and outcome.

The largest immediate saving lies between 0.015836 and 0.016004 for the entire deployment. A unique first-action switch does **not** imply a single region of strict timing gains. At odds 4³⁸/2, 4³⁸ and 2 × 4³⁸, the comparison gives a tie, a strict gain and a tie. The [index](EVIDENCE.md) records the open interval and limits of the certificate.

## What can the gain pay for?

These two calculations use the published 9/16 policy totals. I chose the following prices to test sensitivity. They are illustrative and were outside the original experiment.

- **A surcharge for installing late.** Charge an additional amount s only for installation after request one. The best fixed bill is unchanged. The original adaptive policy never installs on the first date, so it still saves 0.006392546503 − 0.198893094774 × s to displayed precision. At s = 0.032 it saves more than 0.0000279. Its break-even surcharge lies between 0.03214 and 0.03215. Reoptimization could sustain a larger surcharge.
- **A fixed circuit with a different payment plan.** Pay 1/16 up front and 9/32 per extra live read. Copy exactly the first-date policy’s choices and predictions. Its expected bill is 29.457352750647 + 1/16 + (9/32) × 3.224288168147 ≈ **30.426683797938**. Even before reoptimization it beats the original adaptive bill by over 0.0280714. The upfront fee could rise to about 0.0905714 before this witness breaks even. This changes the tariff. The original comparison at equal prices stands.

### A necessary test when both sides can rent

Let both classes choose that rental contract before service and keep the original purchase terms. Renting ends when a purchased port activates. If the adaptive class strictly wins at 9/16, an optimal plan must opt into rental. Without it, even the original immediate optimum loses to the fixed rental witness. This also excludes a win without rental under delay.

Consider a plan that rents first. A fixed renter can simulate every installation decision internally, skip the purchase and copy all later reads, predictions and updates. It sees identical signals. Let P be the probability of purchase and U the expected number of second reads **from the activation request onward**, with zero on paths without purchase. The copy’s excess cost over the original plan is

    (9/32 − 5/32) U − (1/2) P = (U − 4P)/8.

Thus a strict advantage requires P > 0 and **U/P > 4**. Equality already permits a fixed tie or better. This is a necessary condition for either delay. The published unconditional read counts cannot settle it because rental changes what the learner observes before installing. The decisive comparison must reoptimize both classes.

## Which explanations survive?

The five studies price different objects and use different information. Only comparisons within a row have a common bill.

| Evidence | What changes the decision | Portfolio decision |
|---|---|---|
| [#81](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/81) · Probe a device before use | Probing twice is uniquely optimal for any positive retention. At retention 1/4 the probes help, yet paying for a port after seeing them ties prepayment with optional reads. Waiting saves money only above a retention threshold near 0.49266. | Separate evidence that improves a fit from evidence that changes a purchase. Test how much knowing the persistence rate contributes. |
| [#84](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/84) · Recycle fitted weights | For any positive chance of returning, a fourth slot sometimes protects an expensive old fit. Even with certain return the saving over optimal recycling is only 3.622–4.351 millionths per episode. A flat 0.001 access charge reverses the ranking throughout. | Prefer recycling under that overhead. Test whether finite precision removes the rare cases that warrant expansion. |
| [#85](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/85) · Change wires or buy bits | With storage and causal codes, fixed wiring ties through 1765/112896 per reserved bit. Editing saves strictly above 1563309659/73500000000. The exact transition is open. Both designs retain six wires. | Keep a change in routing separate from growth in size. Try charging for actual messages on fixed wires. |
| [#82](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/82) · Choose measurements for one edit | A bill linear in address depth can require exponentially many possible final sets per seed even when only one is used. A small program can generate the sets. | Count the information needed to choose an edit. Menu size alone gives no physical memory lower bound. Test a change in representation under noise. |

The common lesson is to give a fixed learner the same opportunity to learn and account for what it can do with the evidence. In [#83](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/83) the variable is when to commit. In [#81](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/81) the learner can improve its forecast without changing that commitment. In [#84](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/84) and [#85](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/85) the cheaper substitute depends on what it costs to preserve the old fit or to transmit a missing bit on time. The evidence gives no universal uncertainty threshold for growth.

## Five independent follow-up questions

These are offline proposals. The first directly tests the decision above. Each can be answered using its own study without waiting on another proposal.

1. **Synthetic.** Does learning when to install still pay if a fixed system can rent a live read? At prior 9/16 in [#83](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/83) let both sides optionally pay 1/16 before service to rent second reads at 9/32 until a purchased port activates. Keep the 1/2 installation and 5/32 usage charges with no refunds. Optimize all read decisions and compare installation from past evidence with every precommitted date including never. For an optimal plan that installs, check whether second reads from activation onward average more than four conditional on installation. Cover both delays and bracket a rental price where timing starts to help or bound the gain throughout.
2. **Discovery.** Can a fixed circuit avoid rewiring by coding innovations only when they occur? Replace reservations in [#85](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/85) by instantaneous binary prefix codes. Require at least one bit per send and charge each transmitted bit beyond the first at 1/40. Allow codebooks to depend only on information already shared by sender and receiver. Keep both rounds, register prices and edit costs. Exclude silence and timing signals. Bound the optimal fixed and editable bills or certify a tie. Compare with prepaid widths at the same price.
3. **Mechanism.** Can three finite precision slots preserve a returning task as well as four? In [#84](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/84) use a common finite scalar alphabet. Round posterior fits by a frozen rule and let recycling choose the best signed single from the stored pair alone. Charge route and conversion costs and forbid side storage. Recompute return damage conditional on the stored values. At certain return certify a tie or strict saving for late purchase against optimal recycling for two explicit precisions, then test the flat option charge.
4. **Theory.** How much does a learner lose by having to infer persistence? In [#81](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/81) hide ρ in [0,1] with no service feedback. Minimize the maximum over ρ of the policy’s worst excess over p,q minus the known-ρ minimax value at that same ρ. Keep all sample lotteries, fits and charges. Bound this regret for late and prepaid access against the same benchmark. Can two indistinguishable retention laws force a positive cost, and can a single buying rule attain the bound?
5. **Formal.** Can redundant representations restore cheap decisions with noisy measurements? In [#82](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/82) flip each purchased reply independently with probability 1/8, allowing paid repeats. With three batches and unrestricted menus, bound the least worst-row expected bill using the original columns. Compare with a fixed family of at most a constant times d parity checks per address block, gated like that block and charged per query. Preserve the original target, penalty, seed order and stopping. Can redundancy reduce the order of growth?

Freeze the alternatives, information available at each decision, costs, tie rules and falsifier before new calculations. Keep the current operational restrictions on forecasts, settlements, held inputs, field work and schedules.
