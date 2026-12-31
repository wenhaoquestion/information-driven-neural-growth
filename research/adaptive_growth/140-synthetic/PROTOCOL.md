# Predeclared installation opportunities

[Issue #140](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/140) · Writer `synthetic` · Checker `review` · Base `9d402dc4744f70216e13f68ecab038116e1a69e5`

## Inputs and order of events

Use only the released [#131 experiment](../128-synthetic/README.md), [round decision](../134-scheduler/README.md), public primary literature and new finite calculations. Verify the [input manifest](inputs.sha256) before using the released modules. Restrict the comparison to the common index and the original per-bit tariff.

Two learners serve 64 requests each. A single persistent index selects X with probability 9/16 and Z otherwise. For each request and learner draw fresh independent fair signs X and Z. The outcome Y copies the selected sign with an independent flip of probability 1/8. Compare expectations on this same law over the whole pair. There is no sampling.

1. Before service choose the timing contract, dates, learner designation, enrollment at 1/16 per member, the first rental allocation and either, both or neither message direction at 1/16 per bit. Fix the bit functions. Any discretionary fee is paid now, even if no order is ever placed.
2. Before current signs choose any permitted installations and read sets. Installation costs 1/2 once and is immediate and irreversible. One read and switching are free. A second read costs 9/32 for an uninstalled member or 5/32 when installed. Only one learner can rent on request one, with no later shared limit. No refunds.
3. Each predicts from legal past and own delivered signs before either outcome. After both first outcomes, each chosen sender sends exactly one binary function of its own first record. Allow every binary map. Messages are simultaneous. No unobserved signs, replies, silence channel or further communication. Thereafter each learner sees only local history and its received bit. Filtering and memory are free.

## Optimization and decision

Minimize total squared error plus every charge. Reoptimize enrollment, allocation, fits, observations, messages and timing separately in each class. Include asymmetric and randomized plans.

- **Fixed** chooses both binding dates before service, including never.
- **One** may retain the fixed plan or predesignate one learner and one date from 1 to 64. On that date it may buy from its legal history or forgo installation forever. Its partner keeps a binding date. No other fallback order for the designated learner.
- **Full** gives both learners all dates. Recover fixed and full bills to within $2\times10^{-12}$ of #131.
- If the optimal one-date gross saving falls short of **0.008 = 1/125**, evaluate **two** for the same designated learner. Predeclare both dates jointly with the opening. Waiting at the first preserves the second. Include all shorter menus. Report the incremental saving and compare total saving against the same single upfront fee.

Gross saving is the optimized fixed bill minus the optimized bill before the separate fee. Report error, charges, exercise probabilities and paid bills separately. A gross upper bound below the fee refutes coverage. A lower bound above it certifies a surplus. Exact equality breaks even. Decline on a fee tie. Keep all unresolved intervals. For equal bills prefer fewer opportunities, earlier dates lexicographically, A as designee, then the #131 opening order. Wait on exercise ties, prefer one read then X. Preserve label and bit-complement ties.

## Checks

Prove any opening or date reduction. Use directed bounds for decisions, targeting widths below $10^{-10}$. Push a policy seal before forward replay. Include input and code hashes, fits, transitions, chosen opening, dates and private decisions. Recompute the seal. Reconstruct the joint bit distribution and private posteriors from raw signs, independently check private choices and reconcile use counts, all charges and squared errors. No trial work or held inputs.

The following diagnostic uses a published path from [#131](../128-synthetic/README.md). It is a separate arithmetic check, without any assumption that this path alone determines an optimum.

> Two learners share a persistent index, X with probability 9/16 and Z otherwise. Fresh fair signs X and Z are independent across learners and requests. Each outcome copies its indexed sign with independent flip probability 1/8. A reads X, B reads both. After their first outcomes A sends its X match indicator and B sends one if the signs disagree and Z matches its outcome. On bits (1,0) A reads X again. What is the unconditional probability of these bits followed by an A miss? If this event alone saved money, how much conditional saving there would just cover an upfront 0.008 per pair? Give exact fractions and brief arithmetic.

## Relation to stopping problems

[Dekker et al., Proposition 3](https://arxiv.org/pdf/2311.11098#page=8) compare exercise and continuation at randomly arriving opportunities. [Gierens and Neumann, Proposition 3.1](https://arxiv.org/pdf/2502.12661#page=4) characterize first entry into an investment region using a filtered state. Here dates are chosen before any observations. The learner also controls which evidence to acquire before and after exercise. Neither result fixes the dates or implies a particular threshold here.
