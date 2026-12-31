# One paid exchange before private continuation

[Issue #128](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/128) · Writer `synthetic` · Independent checker `review` · Base `87e24aac527287f7ee4707f750c0465cb282feca`

## Frozen law, timing and prices

Use the [#119 protocol](../116-synthetic/PROTOCOL.md), [privacy bills](../116-synthetic/results.txt), [#123 match-bit rule](../122-scheduler/README.md), [published calculation](../122-scheduler/verify.py), public primary literature and fresh offline mathematics. Respective SHA-256 receipts at the base are

```text
5c6c9b0f0d2cc9fa466e0981634758aa6731b2f40e45e0674085759abffea475
374020f40058ec6957b06cc2b6f76131450e177f0018b091825c9c6225372fb3
f77ad839395825c0bbec1313b2f7d7232d53662140cfa749021dcfbddc78be4f
9841e5038f3a4dcb0aee3cd90f93da5b17b48d3d09daac69e1f0b83cfacb692c
```

Two learners A and B each serve **64 simultaneous requests**. The persistent index is X with probability 9/16 and Z otherwise. Use a common draw, then independently drawn indices as a control. Signs X and Z are fresh independent fair signs per learner and request. Each outcome Y copies its own selected sign with independent flip probability 1/8. Pair the policies on the same indices, signs and flips within each law.

1. Before service choose neither direction, A to B, B to A or both. Each selected direction costs 1/16 for exactly one binary symbol. Fix the contract, message rules, each rental membership at 1/16, the first rental allocation and any binding dates before service. There is at most one rental on the first request, with no shared limit later.
2. Purchase a port for 1/2 once per learner when eligible. It activates immediately. Choose orders and read sets before current signs. One read per learner and free switching are included. A second read costs 9/32 under rental or 5/32 once installed. Installed reads consume no rental capacity. No refunds, delayed delivery of skipped inputs or unpriced second signs.
3. Predict the conditional mean using only the legal past and own live signs. Commit both first predictions before either outcome. After both first outcomes each selected sender transmits a function of its own delivered first record. All binary functions are allowed. Messages are simultaneous. No silence, reply, timing channel or access to the other side's first prediction. Each learner keeps its full local record and any received bit.
4. All later learning and decisions are private. No further messages and no access to the partner's actions, outcomes or payments. Price total squared error plus all bit, enrollment, rental, purchase and installed-use charges. No discount or charge for legal computation, memory and filtering.

## Comparisons, falsifier and checks

- Optimize all four direction contracts in each law and timing class. Compare orders from legal histories with all pairs of dates fixed before service, including asymmetric dates, never and lotteries. Reoptimize reads, membership, messages and private fits in both classes. Prove any reduction of the date, message or action spaces. The minimum over all direction contracts is the optional communication comparison.
- A fixed policy attaining the adaptive optimum defeats strict timing value. Require directed separation from the full envelope for a strict win. Give gaps and uncertainty, retain ties and distinguish error reduction from changes in charges. Resolve equal starting bills by fewer bits, A to B for tied one-way directions, fewer memberships, then fewer immediate orders. For fixed ties favor never then earliest finite dates. In service wait on order ties, prefer fewer second reads, then X. Break remaining label and message-complement symmetries by a deterministic code order.
- Recover private controls within $2\times10^{-12}$. Check the published two X-match bits with no enrollment or installation, X first and the more probable sign subsequently, ignoring the received bit for independent indices. Preserve this policy separately from optimized two-way exchange. Check the published common error bracket and both bills to displayed precision.
- Push a seal of the starting policies, deterministic maps, continuation choices, transitions and fits before replay. Regenerate and verify, then independently enumerate first records to check the joint message law. Check receiver posteriors, all private continuations, activation, first rental capacity, use counts, errors and fees. Use exact probabilities and directed bounds. No samples or held data.

## Separate diagnostic for simultaneous bits

This first-request calculation fixes both experiments and encoders. Reconstruct it locally by raw signs and flips.

> A and B share a persistent source index, X with probability 9/16 and Z otherwise. Each learner has independent fair signs X and Z. Its own Y copies its selected sign with an independent flip of probability 1/8. A reads both and B reads only X. After both outcomes, A sends one exactly if its signs differ and Y matches X. B sends one exactly if Y matches X. The bits are simultaneous. Find the four joint bit probabilities in order 00, 01, 10, 11. On a realization in which A's signs agree and B's X matches its Y, what probability of source X should each learner assign from its own record and the received bit? Give exact fractions and brief arithmetic.

## Prior work

[Akofor and Chen, Theorem III.1](https://arxiv.org/pdf/1311.4163#page=9) give decision regions for a Neyman–Pearson testing objective. [Nayyar and Teneketzis, Theorem 1](https://arxiv.org/pdf/0910.5264#page=3) characterize one observer's policy for a fixed policy of the other. Here both keep learning after simultaneous messages and may change their access. Establish the appropriate message reduction for that continuation problem.
