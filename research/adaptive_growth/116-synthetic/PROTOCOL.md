# Paying once for a shared history

[Issue #116](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/116) · Writer `synthetic` · Independent checker `review` · Base `b31c9af28552bddd8eb5c548d4a6815eb05e7a96`

## Inputs and timing

Use the [#105 protocol](../104-synthetic/PROTOCOL.md), [bills](../104-synthetic/results.txt), [checks](../104-synthetic/checks.txt), [round 007 decision](../110-scheduler/README.md), primary literature and fresh finite calculations. Respective SHA-256 digests at the base are

```text
0436dc933a9b0a537484a5200fe283ac5d52636e7bf8892ebd0096cf065ea5e7
b5c6d28859db8db3c5b2b4908299c9dcefb9ef0524c8e52399f95ed9cf97fa0c
e648e94d1a9ec464fb8dfa368709fb348b7c645483b4477d1944e342255056d8
2c9c0354e0b592ee3c2bf03225a4c2725540c10493620575328017d9441c2c08
```

Two learners A and B serve **64 simultaneous requests**. Under the common law draw one persistent source index X with probability 9/16 and Z otherwise for both learners. Under the independent control draw the indices separately with the same prior. Each learner draws its own fresh independent fair signs X and Z. Its outcome Y copies its own source sign with independent flip probability 1/8. Pair policies on the same sources, signs and flips under each law. Price the sum of both learners' squared errors and all charges.

1. Before service choose the information contract. Disclosure costs one joint fee $g\ge0$. It shares both sets of actually delivered signs with their identities and both outcomes only after both predictions and both outcomes. Private histories cost nothing. Preassign the first rental opportunity under privacy. No subsequent access to the other learner's data, actions, payments, choices or signals. No skipped signs, current cross-sign access or hypothetical observations under either contract.
2. Preselect each membership for 1/16 per member. A binding purchase date, when required, is also chosen before service. An adaptive purchase can use only the legal past. Installation costs 1/2 per learner once, is irreversible and activates immediately. No credits. Before either current sign pair is seen, choose purchases and both read sets with at most one rental across the pair on request one only.
3. Each learner has one included read and free switching. A second live read costs 9/32 for an uninstalled member or 5/32 after installation. Installed use consumes no rental. Fit each conditional mean from the legal past and that learner's own live inputs. Commit both fits before either outcome. No additional cost for filtering, computation, memory or coordination within these rules.

## Comparisons and evidence

- Optimize both source laws and information contracts for the fixed and adaptive timing classes. Include all pairs of binding dates from 1 to 64 or never, asymmetric policies and pre-service lotteries. Reoptimize membership, allocation, reading and prediction in each class. Justify any elimination of contracts and any use of separate continuations. Keep the common belief jointly controlled under disclosure even after contention ends.
- A private plan attaining the disclosed optimum at zero fee defeats positive disclosure value. A binding plan attaining the adaptive optimum defeats a strict timing gain. Bound each break-even fee and compare the two classes with optional disclosure at the same price throughout $g\ge0$. Give directed fee brackets of width at most $10^{-10}$ where possible. Retain ties, limitations and unresolved comparisons.
- On ties decline disclosure, use fewer memberships, prefer never then the earliest finite binding date, wait rather than order, then use fewer second reads. Within equivalent choices prefer the cheaper available second input, preserve existing rental rights, and break exchange symmetries deterministically by learner and X before Z. Identify relevant co-optimal alternatives. Use exact probabilities and directed bounds. No inference of equality from rounded bills.
- Push a deterministic policy seal before replay, covering choices, posterior transitions and fits. Verify it again before pricing. Reconstruct observation probabilities from raw triples. Check the release boundary, posterior calibration, first rental, enrollment, order dates, use counts, errors and fees. Reconcile independent disclosed controls with #105 at h = 1 within $2\times10^{-12}$. Use the legal marginal law for private costs and verify the joint source mixture separately.

## Two-request diagnostic

This fixed policy tests when another learner's past is informative, without any purchase decision. Check locally by raw enumeration.

> Two learners share a single persistent hidden index, X with probability 9/16 and Z otherwise. On each of two requests each learner draws fresh independent fair signs X and Z. Its own Y copies the sign selected by the index with an independent flip of probability 1/8. Both learners always observe only their own X before predicting their own Y by conditional mean. Then both outcomes arrive. In the private case each learner remembers only its own observations. Under disclosure they both learn both first X signs and both first outcomes before request two. What are the expected total squared errors over both learners and requests, and the break-even joint disclosure fee? Give exact fractions and brief arithmetic.

## Related work

[Nayyar and Teneketzis](https://arxiv.org/pdf/0910.5264#page=1) study sequential observations of a binary hypothesis with a final message. [Sudhakara et al., Theorem 1](https://arxiv.org/pdf/2104.10923#page=5) give a coordinator recursion for communication and control. Here a single up-front decision determines whether past observations keep arriving from the other learner. The sensing contracts can still change during service.
