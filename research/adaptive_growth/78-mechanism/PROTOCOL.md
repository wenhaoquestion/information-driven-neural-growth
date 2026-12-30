# Reclaim a fitted weight or buy another?

Offline round 005 · [#78](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/78) · mechanism. Freeze before evaluating any new bill. Exact model expectations or bounds, with deterministic numerical checks. No service records, draws, prediction panels or retraining on old data.

## Inputs

Use public primary sources, fresh mathematics and the independent control of [study 66](../66-mechanism/PROTOCOL.md) with [study 54's fit](../54-mechanism/PROTOCOL.md) and [study 41's variance cells](../41-mechanism/variance.csv) from main `5c3d6a077363bfa3df57028995ca9d580d1a17aa`. SHA-256 in that order

```
ae8d465a7fd7434691fa7317cc17f776b33b6b6442de549b78bfc7175e3535b7
33a60cf10870707c9b388e0b520854d024a1265a6190579b1c4f24252a194e25
3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a
```

## Timeline and bill

1. Announce return probability ρ in [0,1]. Reserve three slots (Reuse and Late) or four (Four) before either score. Pay 0.200 each even when idle. Each task needs one or two. Only Late may buy a fourth on arrival of task two at 0.201 total, including a 0.001 transaction premium equal to one lookup. No refund or access fee in the primary comparison. Separately test an additional flat 0.001 per two-task episode for access to this option, even if unused, to distinguish marginal and fixed overhead.
2. Reveal the first score p, uniform on 0.01 through 0.99 in hundredths. Its independent regime tag is determined by p. The true gains are (A, HA), A independent standard normal and H positive with probability p, negative otherwise. Before calibration, optionally buy one binary clue at 0.020, independently correct with probability 0.72 conditional on H. Commit count and any relative sign after the chosen information. Fit from a single pair of labels at input +1 with independent standard normal errors. Use the optimal posterior mean in the allowed space, either an unrestricted pair or (a, ±a) with the committed sign.
3. Serve task one, then discard all but its fitted gains and actual route. Reveal the independent second score. Allow the second clue on the same terms, with the choice allowed to depend on the old fit and new score. Choose storage and new sign before seeing new calibration labels. Keep the old fit, or convert an unrestricted pair (b,c) irreversibly to (a, sa) for s = ±1 and a = (b + sc)/2, freeing one slot. Both signs are legal since they are implementable from the stored weights alone and minimize squared change for their respective routes. Late may instead pay to expand. A spare may stand idle. Fit and serve the second task under exactly the first task's law with independent latent variables and noise.
4. Independently with probability ρ, serve task one once more with its original true gains and fresh requests. Use only its surviving route, never the other task or any auxiliary state. No replay, encoding, service labels for control, deferred sign for an initial single, new old-task calibration, or other edit. The entire stored pair is available until projection. No future score or return indicator at the first fit.
5. A service block costs the mean squared error over both outputs and 16 fresh requests with a common fair sign input per request and independent unit Gaussian label noise. Sum block costs, giving each visit equal weight. This keeps new demand fixed and prices the damage to a returning task in proportion to its probability. Add 0.002 per installation for lookup and posterior fitting including clue and allocation decisions, 0.001 per signed route created (including a projection), and 0.001 per projection for computing and writing the replacement. A retained route needs no refit or new fee on return. This ideal tariff charges a projection like an extra lookup. Report actual analysis work separately.

## Comparison and falsifier

- Minimize separately over first decisions, clue purchases including skipping, contingent choices and legal projections in each class. Allow randomization. On exact ties skip a clue, avoid a late purchase, avoid conversion, prefer two initial gains for the arriving task, then positive sign, in that order at each decision. Preserve ties between classes and unresolved bounds. No favorable rounding.
- Compare optimal total bills per episode for ρ = 0, 1/4, 1/2, 3/4, 1. Seek a statement throughout [0,1]. Strict value requires Late cheaper than **both** optimized rivals. A feasible rival at or below a lower bound for Late defeats strict value. Winning against a restricted reuse heuristic is insufficient. Report whether fixed overhead changes the conclusion.
- Bound the differences and identify which states create them. Separate initial and returning old loss, new loss, payments, conversion and late purchase frequencies. Check the projected fit on return directly and check the optimization by an independent calculation. Document numerical uncertainty. Keep any approximations distinct from certificates. No prior study edits.
