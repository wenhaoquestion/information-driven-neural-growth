# Pooling still pays when only the meter knows the balance

[Issue #184](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/184) · [Frozen comparison](PROTOCOL.md) · [Proof](PROOF.md) · [Policy](policy.json) · [Replay](results.txt) · [Bounds](bounds.txt) · [Second calculation](verification.txt)

**Three pairs retain more than 99.73% of the public bank's saving against binding dates.** Revealing inventory helps strictly, but its value is small. The private optimum costs between **181.313319388022836 and 181.313319406011522** in total. The remaining uncertainty is less than $1.8\times10^{-8}$. These are bounds on expected squared error plus all charges, with no sampling uncertainty.

| Comparison for the three pairs | Total saving, rounded outward |
| --- | ---: |
| Private bank over binding dates | [0.0034552600, 0.0034552781] |
| Private pooling over one flexible right each | [0.0105793374, 0.0105793555] |
| Public balance over private meter | [0.0000092829, 0.0000093010] |

All three differences are strict. The [public benchmark](../172-synthetic/README.md) costs 181.313310105070, binding dates cost 181.316774666110 and separate rights cost 181.323898743433. One separate right per pair loses against binding. Even the optimal binding plan chooses never to install. What helps here is letting a learner buy several informative observations when it needs them.

## What a learner can do

The three pairs share three rights. Each pair gets a fresh, independent prediction problem with 64 requests per learner. A spot exercise consumes one right and costs 1/3. Each pair pays 0.008 up front even if the meter is empty. The pair knows its position, with no information from earlier pairs beyond the [rules](PROTOCOL.md) and agreed strategy. In particular, only the first pair knows its starting inventory.

In the sealed policy A opens with X, and B enrolls and rents both signs. That uses the sole shared opportunity on request 1. After both outcomes, A reports whether X matched and B reports whether the signs disagreed and Z matched. Each bit costs 1/16. B never observes A's meter or changes behavior in response to it.

A can ask before seeing the current signs. A grant forces payment and reveals both signs. A denial costs nothing and A immediately chooses the better legal single sign, including the value of learning for later requests. No further attempt can succeed after denial. Before denial, $g$ grants tell A that the starting balance was at least $g$. They do not tell A whether the next attempt will succeed.

| Pair in service order | Probability of starting empty | Mean grants | Probability of a denial | Expected bill |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0 | 0.415906 | 0 | 60.436771766 |
| 2 | 0.059051 | 0.409281 | 0.031179 | 60.437701745 |
| 3 | 0.143460 | 0.376564 | 0.067295 | 60.438845894 |

These are [replay results](results.txt) for the feasible policy. The probability column describes the distribution known at entry. The current realization remains hidden. For example, when the second pair starts empty, A tries to exercise with probability 0.258995. It falls back to X with unconditional probability 0.079943 within that row and to Z with probability 0.179052. The pair still pays its option fee and serves every request.

Across the three pairs the policy incurs 178.729919534 in squared error, 2.158816113 for ordinary membership, rentals and messages, 0.400583760 for 1.201751279 spot exercises and 0.024 in fees. It leaves 1.798248721 rights on average. Those unused rights cannot be transferred back to a previous pair.

## Why the disclosure premium is positive

A feasible private policy supplies the upper bound on cost. It could overstate the value of disclosure if a better first pair left a more predictable inventory. The [lower bound](PROOF.md#allowing-the-first-pair-to-change-its-mind) therefore gives the final pair its balance for free and lets the first pair reoptimize. Even with those advantages, the second pair must sometimes use a common decision across different possible balances. The four possible starting balances give four small changes to the first pair's terminal bill. The cheapest of the four still costs more than public service.

The bounds cover the full private class under the specified law and prices. They leave the exact optimum and any ties among globally optimal private policies open. The public opening ties under role exchange when the balance is zero or both learners have binding dates. The positive balances have a unique reduced public opening. These conclusions depend on free legal computation and memory, immediate fallback, mandatory grants and independent pairs. They do not establish a result for other group sizes or a replenishing bank.

## Reproduce

[Design freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c7e7de901e076b989d29f19d64cdb0217bf8671c) · [Policy seal before replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/5552217cdd5f278dfc99f6b42fa6cd04170528dc)

Use Python 3.12 with assertions enabled, the standard library and the [released sibling files](inputs.sha256). Run in this directory.

```sh
(cd .. && sha256sum -c 184-synthetic/inputs.sha256)
python -B example.py
python -B design.py | diff -u policy.json -
python -B score.py | diff -u results.txt -
python -B bounds.py | diff -u bounds.txt -
python -B audit.py | diff -u verification.txt -
```

All diffs should be empty. For a single decisive numerical check run [audit.py](audit.py). It reconstructs the actions from masked sign records, checks the inventory and denial paths, and recomputes all four terminal adjustments. The separate [protocol diagnostic](example.py) gives remaining probabilities 3/5 and 2/5 after two successes, denial probability 3/4 and mean charge 7/12. Local enumeration agreed with an isolated check of that public example.
