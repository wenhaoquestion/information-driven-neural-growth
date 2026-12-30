# When does a shared demand regime defeat pooling?

Offline round 004 · [issue #66](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/66) · mechanism. Freeze before evaluating the new comparison. Deterministic expected bills and proof under a given law. No service data, synthetic draws or generated prediction panels.

## Inputs and decisions

Use public primary literature and the [released #61 protocol](../54-mechanism/PROTOCOL.md), the [enclosed calibration risks](../41-mechanism/variance.csv) and [independent-batch bounds](../54-mechanism/refined.csv) for validation. Base `12a37eed1cc6fff0fa0bd1453e17028bc5b352e1`. SHA-256 in that order

```
33a60cf10870707c9b388e0b520854d024a1265a6190579b1c4f24252a194e25
3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a
eb70aad4ad40dd93340f3fb7de9bc682dd97ee726b39252512a6b1d2b038fa5a
```

- **Common, reserve first.** For n simultaneous installations, reserve n + K gain slots, 0 ≤ K ≤ n integer, before the batch regime is drawn. With probability 1/3 draw all score percentages independently uniformly on 34 through 66. With probability 2/3 draw independently uniformly on the complement within 1 through 99. Reveal the regime to both sides, then all scores. Only this shared draw changes the earlier independence.
- **Independent control.** Reserve before independent draws of the regime for each installation with the same probabilities. Reveal all regimes and scores to both sides. **Disclosure control.** Draw and reveal one common regime, allow reservation conditional on it, then draw the scores. Check uniform individual scores in all three cases. Neither control can condition the reservation on scores.
- **Order on demand** pays per actual slot. The pool pays 0.200 per reserved scalar even if idle. The same 0.200 per scalar and a flat access premium of 0.001 per installation apply to on-demand ordering. Use the premium on every installation regardless of use. No borrowing, uncharged spare slots or hybrids.
- In every case use the whole public batch and any earlier paid replies to select inspections in arbitrary order with stopping. At most one relation clue per item, 0.020 each, independently correct with probability 0.72 given its hidden sign. Each side optimizes separately. The sign is positive with probability equal to the score divided by 100. Gains are (A, HA) with independent standard normal amplitude A and sign H. All item-specific randomness is independent conditional on scores.
- Assign one or two slots and commit any relative sign before observing any calibration labels. Fit (a, ±a) with the chosen sign or an unrestricted pair optimally using the single noisy unit-input calibration pair per installation. Use the mean squared error over the two outputs and 16 fresh fair-sign service requests. Independent unit Gaussian noise per label throughout. No service update. Charge 0.001 per one-slot route and 0.002 for policy and posterior computation per item including coordination under the inherited tariff. No empirical tuning.
- Break pure-action ties toward skipping, then two slots, positive sign, lower index and smaller reservation. When a limiting capacity falls between tied marginal plans, allow the mixture needed to attain it and report both actions. No favorable rounding to decide ties.

## Falsifier and tests

1. For each timing compare limiting optimal expected pool cost per item minus the on-demand optimum **before premium** with 0.001. A feasible limit at or below 0.001 defeats strict net superiority of ordering on demand. A lower bound above it must cover every reservation, assignment and inspection strategy. Equality is a tie. Retain an unresolved decision if numerical bounds overlap.
2. Derive the limiting optimum or bracket it by an explicit lower bound and implementable upper construction. Seek a criterion for a persistent cost of committing the pool. Separate a change in purchase or assignment from a change in score marginals. Report capacity, charge and MSE accounting, limits and failures.
3. Check the limit by a second calculation. Compare finite bills or bounds at n = 1, 24, 64, 512 and 4096. A finite reversal cannot by itself establish persistence. If the premium test is close, tighten bounds or supply a finite witness. Keep exploratory refinements separate. No changes to older studies.
