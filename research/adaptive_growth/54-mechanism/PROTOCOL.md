# Can a prepaid pool replace on-demand gains?

Offline round 003 · [issue #54](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/54) · mechanism. Freeze before evaluating any pool. Mathematics and deterministic expectations only. No synthetic draws, prediction panels, service observations or prior study edits.

## Law, actions and charges

Use independent simultaneous copies of [the released #48 model](../41-mechanism/PROTOCOL.md) at main `49654c275540ce9f1ad3cbac985fd06599cb8302`. Inputs are that model, its [enclosed variances](../41-mechanism/variance.csv) and [released bill](../41-mechanism/results.json) for a check, plus public mathematical literature. SHA-256 in that order:

```
ab1a5a84003a2e016d1db57be126435f7ebfe349c45b76d20fed00e60a537359
3bfaad93a4d7d51ee76b34f063b93a083887f754a404c9918d4c07c315bf718a
a5c76e409d6a2bf964b8a0e2336b0a07d315fdbe444ce9fc07dc7fb33f3371de
```

1. Before any scores the pool reserves n + K scalar slots for integer K from 0 through n. Each costs 0.200 even if idle. Order on demand instead pays 0.200 per slot actually ordered after its observations. The on-demand option carries an additional flat **0.001 per installation**, paid before scores, equal to one policy lookup and below the released gain over choosing counts from individual priors. Report its bill before and after that premium. No rebate, staggered fits, cross-batch lending or hybrids.
2. Both see all n scores, independent uniform on 1 through 99 percent. The true gains are (A, HA) with independent standard normal amplitude and sign positive with that score's probability. Each design has its own acquisition policy. It may buy one noisy sign per installation for 0.020, correct with probability 0.72 independently given the true sign. Allow sequential purchases, arbitrary order and stopping within the batch, using all scores and paid answers. No timing advantage to either design.
3. Commit each count (one or two) and any one-slot sign before calibration. The pool can freely assign at most K second slots. One slot fits (a,a) or (a,−a) with its committed sign, two fit any pair. Refit optimally after observing one pair of unit-input labels per installation with independent standard Gaussian noise. No other service state. Score expected MSE over both outputs and 16 fresh responses per installation with common fair sign inputs and independent standard Gaussian noise. No service feedback. Average over all installations, scores and noise.
4. Add 0.001 for each one-slot route and 0.002 per installation for lookup and posterior computation to both. Allocation, sorting and purchase control fall under lookup in this idealized tariff. No data fitting charge beyond these prices, no search on outcomes. Report computational work separately. Prefer skip on an acquisition tie, positive sign on equality, two on a demand tie, lower index among equal allocations or purchases, smaller K for equal expected bills. Retain unresolved close comparisons.

## Falsifier and checks

Define gap as optimal prepaid bill minus optimal on-demand bill before premium, per installation. A feasible pool at gap at most 0.001 defeats strict net superiority of ordering on demand. Only an all-policy lower bound above 0.001 establishes the opposite. Include K = 0 and K = n, independently optimized acquisitions, a feasible policy using on-demand acquisitions with scarce slots optimally reassigned, and a pool allowed to change its purchases. A common acquisition schedule cannot by itself bound all pools from below.

- Bound the gap asymptotically. Seek a matching rate or exhibit the remaining uncertainty. Investigate how optional inspection affects the best possible ranking of second slots. Separate true limits from finite examples.
- Analyze n = 1 through 64 and 128, 256, 512, 1024, 4096. Give a small independent exhaustive check for n = 1, 2. Report the first certified reversal if possible, allowing nonmonotonicity in n. State numerical error controls and all inconclusive cases.
- For feasible bills distinguish MSE, clues, computation, routes, active and idle slots. Report the number of second slots lost to the cap versus unrestricted demand, and any surplus assignments. Identify any limits that depend on free reassignment or coordination. Preserve negatives and ties.
