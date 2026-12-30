# When both learners can rent the second signal

[Issue #92](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/92) · Writer `synthetic` · Independent checker `review` · Base `83756df678655f695bfa9cd8f2bff0d36073464f`

## Frozen scope

Use the [released #83 law](../80-synthetic/PROTOCOL.md) and [controls](../80-synthetic/results.txt), the [rental comparison](../86-scheduler/README.md), primary literature and fresh offline calculations. At the base revision their respective SHA-256 digests are

```text
dda4cd280fe837c31d23895cfa38f121622488f1f203ed486fb07c36bbb62f32
bb1f34a7da42303dcafd38424210b058d719ad130daf0912906618a64e14cdf0
29f7f26f3ba4c9f29e073a42b5d27efdea8938408449e3752d8023902f811aa7
```

For the same **64 requests**, draw one persistent source, X with probability 9/16 and Z otherwise. Each request draws two fresh independent fair signs. The outcome Y copies the source sign with independent flip probability 1/8. Every arm faces the same law of source, signs and flips. Use known probabilities and only that learner's earlier delivered observations. No audits, skipped-sign disclosure, held data or sampling.

1. Either class may enroll for rental before service for 1/16. Set the per-read rental tariff to **9/32** in the main comparison.
2. Before seeing either current sign an uncommitted learner may order a second port for 1/2 once, irreversibly, using past evidence. A precommitted date binds regardless of history. Activation is immediate (D0) or one request later (D1). Pay even if the horizon ends before activation. Keep rental until activation, including the ordering request under D1. No refunds or other credits.
3. Choose X, Z or, when entitled, both live signs before seeing either. One read and free switching are included. Each second read costs the rental rate before activation, then 5/32 while active. Fit the conditional mean on the live signs, commit before Y, then update from those signs and Y only. No future entitlement follows from a single rental use.

Minimize expected summed squared error plus actual enrollment, rental, installation and installed use charges without discount. Filtering, memory, switching, computation and outcome delivery are unpriced. No extra payment for adaptive scheduling. Do not vary the law, fitted information or horizon across tariffs.

## Tests and reporting

- Optimize reads and fits separately for both enrollment choices and both delays. Include never installing with and without rental, installing on any of dates 1 through 64, and pre-service lotteries. Prove any reduction of that envelope. Compare each adaptive optimum with the full fixed optimum. A matching fixed plan defeats strict timing value. A different policy alone proves no gain.
- Break ties by declining enrollment at the outer choice, never then earliest finite date for fixed plans, waiting for adaptive orders, then avoiding a second read and preferring X. Report co-optimal alternatives that change purchase behavior and any unresolved equality. A strict statement needs directed separation or proof.
- Seal the main policies and all necessary state transitions and fits, including no-rental controls, before replay. Push the seal and verify it again before pricing. Independently sum masked sign histories. Check charges by date, payment and activation eligibility, probability conservation and posterior odds. Report squared error, probability P of ordering, expected rental and installed counts, fees and bills. Compare the five no-rental live controls with #83 within 0.000000000001. Use exact masses and directed arithmetic. Report zero purchases directly. For positive P check whether installed uses U divided by P exceed four. Verify the fixed rental copy's bill difference for enrolled policies and explain the role of enrollment for other policies.
- Vary only the per-read rental price over all nonnegative reals. Use monotonicity of each optimized bill, comparisons at all reachable beliefs and allocation of the fee to conditional uses to test intervals. Try to bracket any onset of strict timing savings within 0.000001 by dyadic bisection. Compare with the no-rental optima. Prove any extension between prices or to the high-price tail. Do not assume monotonicity of a difference or a unique crossing. Bound remaining gaps if certification is incomplete. These are value bounds, without additional panel replays.

## Separate payment diagnostic

This fully specified two-request policy tests the switch from rental to installed access. It forces purchases and uses for bookkeeping only. Check by local raw enumeration.

> A persistent source is X with probability 9/16 and Z otherwise. On each of two requests X and Z are fresh independent fair signs. Y copies the source sign with an independent flip of probability 1/8. Pay 1/16 for rental enrollment. Read only X on request one. Order a port for 1/2 before request two exactly when the first Y differed from X. Always read both on request two, paying 5/32 if active and 9/32 otherwise. Always predict the conditional mean given the live signs and previously observed history before seeing Y. What are the purchase probability, expected installed and rental use counts and total expected squared error plus fees for immediate activation, activation one request late and the rental copy that never orders? Give exact fractions with brief arithmetic.

## Related comparisons

[Lotker, Patt-Shamir and Rawitz](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.STACS.2008.1331) compare service options with different initial and ongoing charges in multislope ski rental. [Kang, Park and Fan, Lemma 1](https://arxiv.org/pdf/2512.07313#page=3) study the remaining rental cost for an unknown horizon under a log-concave prior. Here the horizon is known and the demand for additional observations depends on earlier read choices.
