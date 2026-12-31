# Two learners sharing a temporary rental limit

[Issue #104](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/104) · Writer `synthetic` · Independent checker `review` · Base `361036c38043250cf9819783d4a91144fa58cf5f`

## Fixed model and evidence

Use the released [#93 model](../92-synthetic/PROTOCOL.md), [single bills](../92-synthetic/results.txt), [single solver](../92-synthetic/plan.py), [round 006 handoff](../98-scheduler/README.md), public primary literature and new finite calculations. The respective input SHA-256 digests at the base are

```text
109ebbef4ef813322da3648c4e996ead5d15b9d9bcbc6943a64cea0a45804d8b
7f28b09914aa99dfd9460974513beeb4fd4aa81a1b5fd316ff4640a4ac2eaae7
4a201aedf03a828722d5abca79a79a65a568383cfdfd439215ad370a9910ae79
14bb5854c264ca96b2f1516ff507689a9a7e080776f9a11e4288b5e5aa8d48e6
```

Run two independent learners A and B for **64 simultaneous requests**. Each has an independent persistent source X with probability 9/16 and Z otherwise. Each request has fresh independent fair signs X and Z per learner. Its own outcome copies the source sign with independent flip probability 1/8. Compare on the same two sources, requests and flips. Use only delivered observations, with no audits or disclosure of missed inputs.

1. Each class jointly chooses the enrollment pair before service. Entry costs 1/16 per enrolled learner. A binding order date is chosen before service in the fixed class. In the adaptive class an uninstalled learner can order using the joint observed past. Installation costs 1/2 once, is irreversible and activates immediately. No refunds.
2. Before **either** current sign pair is seen, choose orders, allocation and both read sets. Each learner has an included first read with free switching. A member without an active port pays 9/32 per second live read. A port user pays 5/32 per second live read. For requests 1 through h at most one rental is permitted across the two. An installed read consumes no rental capacity. After h the limit ends.
3. Fit conditional means from legally observed information. Commit both predictions before either outcome. Update from delivered signs and outcomes only. Minimize the sum of both learners' squared errors and all charges. No discount, memory, switching, coordination or computation charge.

## Tests and falsifier

- Solve separately for each integer h from **0 through 8**. Compare adaptive purchases against all pairs of binding dates from request 1 through 64 or never, including asymmetric dates, enrollment combinations and pre-service lotteries. Reoptimize allocation, first reads, second reads and prediction for both classes. Prove any dominance reductions before using them to exclude alternatives.
- A fixed plan attaining the adaptive optimum defeats a strict gain. Find the first strict saving against the whole fixed envelope and certify every earlier tie, or certify ties throughout. Do not infer monotonicity of the gap. Distinguish a change of enrollment from conditional orders by two competing members. Keep any unresolved comparisons explicit.
- Resolve equal starting bills by fewer enrollments, then favor A for a single membership. For a fixed tie favor never, then the earliest finite date. In service prefer waiting to buying, fewer second reads, then A for a tied purchase or rental allocation and X before Z in learner order. Account for exchangeable alternatives. Use exact weights and directed error bounds. Equality needs a policy or analytical certificate.
- Optimize jointly during contention. Justify independent continuations after the limit ends, or earlier if competition becomes impossible. Preserve each learner's own belief and contracts, including any retained binding date. Test the split against separate values. At h = 0 recover twice the released rental optimum to within $2\times10^{-12}$.
- Push a deterministic seal covering decisions, fits, state transitions and starting choices before replaying the 64-request policies. Verify the seal again, then independently integrate the observable histories. Check joint mass and posteriors, capacity, actual order dates, enrolled versus installed reads, charges and errors. Retain the optimized two-member comparison even when it loses at entry.

## Separate two-request arithmetic check

The following diagnostic fixes every decision in advance. Use raw enumeration locally. It forces a purchase on a joint observation and is separate from the optimized policies.

> Two independent learners A and B each have a persistent source X with probability 9/16 and Z otherwise. For each of two requests each learner draws fresh independent fair signs X and Z. Its Y copies its source sign with independent flip probability 1/8. Both pay 1/16 each to enroll. On request one A rents and reads both, B reads X alone. If A's first signs agreed and B's first X differed from B's Y, install B immediately before request two, rent for A and read both signs for both learners. Otherwise rent for B and read only X for A on request two. Rental costs 9/32 per use, installation costs 1/2 and an installed second read costs 5/32. Use conditional mean predictions from live signs and observed past before outcomes. What are the installation probability, total expected rentals, installed reads and expected sum of squared errors plus fees? Give exact fractions and brief arithmetic.

## Prior comparisons

[Cohen and Parmentier, section 2.2](https://arxiv.org/pdf/2012.00645#page=5) describe independent partially observed components with shared constraints. [Ahmad et al., Theorem 1](https://arxiv.org/pdf/0811.0637#page=12) give a myopic optimality result under assumptions on channel transitions. Here installation changes which future reads compete and the constraint expires. Test the entire joint action set during contention.
