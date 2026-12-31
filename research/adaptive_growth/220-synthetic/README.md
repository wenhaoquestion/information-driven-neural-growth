# Unequal turns beat every tested equal block at both prices

[Issue #220](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/220) · [Frozen comparison](PROTOCOL.md) · [Selected orders](words.json) · [All comparisons](results.txt) · [Optimality certificate](certificate.txt) · [Direct replay](verification.txt) · [Proof](PROOF.md)

**At 42 billionths per extra change, eight changes of pair suffice for the minimum bill.** Two changes are already needed to serve three pairs, so the team pays for six. The optimal order saves **61.961495 millionths** over the tailored two-request policy, the strongest of the 14 equal-block plans at that price. When changes are free, the best unequal order saves **54.387436 millionths** over the strongest tested equal blocks.

The team fixes all 192 turns before service. Each of three pairs serves 64 requests, two predictions per request. The unequal orders use exactly the [same application rule](../196-synthetic/policy.json) as the unchanged equal blocks. The comparison includes the seven [position-specific policies](../208-synthetic/positioned.txt) separately. Only the order was optimized here.

| Price per extra change | Zero | 42 billionths |
| --- | ---: | ---: |
| Changes in the selected order | 37 | 8 |
| Extra changes charged at that price | 35 | 6 |
| Squared error | 178.710993086012 | 178.710993128370 |
| Membership, rentals and messages | 2.158816112638 | 2.158816112638 |
| Option fees | 0.024 | 0.024 |
| Spot payments | 0.419438592227 | 0.419438592227 |
| Switching cost | 0 | 0.000000252 |
| **Total** | **181.313247790877** | **181.313248085235** |
| Saving over informed full blocks | 0.000062314193 | 0.000062019834 |
| Saving over best equal blocks using the same rule | 0.000054387436 | 0.000062031078 |
| Saving over tailored two-request turns | 0.000058349853 | 0.000061961495 |

Totals are expected costs over all 384 predictions. Entries round independently. The [intervals](results.txt) give outward bounds for all 28 comparisons and both [informed full-block](../172-synthetic/results.txt) comparisons. At zero price the one-request controls tie for first among the tested equal blocks. At the positive price even the best equal blocks using the common rule lose to informed full blocks. The tailored two-request control still beats informed full blocks by about 0.05834 millionths.

## A nine-run order

Read each entry as the pair to serve and the number of consecutive requests. The paid optimum selected by the tie rule is short enough to execute from this table.

| Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pair | 1 | 2 | 3 | 1 | 2 | 1 | 3 | 1 | 2 |
| Requests | 4 | 3 | 5 | 1 | 30 | 28 | 59 | 31 | 31 |

Each pair has a persistent hidden source and fresh signs. A can seek a second sign before seeing the current signs, drawing on three shared rights at 1/3 each. Only A sees its own reply. A refusal is free and A falls back immediately to one sign. B rents both signs at the opening and each learner sends one paid bit after the first outcomes. No further communication is available. Pausing a pair preserves its private evidence.

The order changes **who gets the informative reads**. Under the common rule, generate each pair's potential applications assuming its first three applications succeed. Interleave the three streams and fund the first three applications overall, or all if fewer. The number funded stays the same on every coupled path even when the winners change. Both chosen orders average 1.258315776680 grants and exhaust the pool with probability 0.259511773490. Their pre-switch bills differ by just 42.358463 billionths. Paying for the 29 extra changes of the free optimum at the positive price would cost 1,218 billionths.

## What the scheduler needs to know

The three completed request counts and the last pair suffice to choose an optimal continuation. Each count determines the distribution of potential applications so far. At every next turn, weight each potential grant's gain by the chance that the rival counts leave room. A grant's gain includes its effect on later prediction errors relative to single-sign service. This also prices displaced grants because a later application that falls outside the first three earns nothing.

There is a [counterexample](PROOF.md#counterexample-for-raw-suffix-costs) to using this state for the **raw remaining bill**. Two prefixes ending at counts (6, 5, 3) with pair 3 last have exactly the same expected future grants for a common suffix, yet the remaining squared errors differ by 0.000295261440. Earlier observations change the quality of future predictions. Charging that difference to the prefix leaves the same continuation choices and values in the path search.

The [forward and backward calculations](PROOF.md#exhaustive-optimization) cover every legal word. The forward calculation proves that rounded ties at the minimum are genuine. There are 48 labeled minimizing words at the positive price, all with eight changes. At zero price there are more than $9\times10^{36}$ minimizers, ranging from 37 to 107 changes. Prefer the fewest changes and then the lexicographically first word. Both full words are [sealed](words.json). The next distinct total exceeds the minimum by more than $2.58\times10^{-14}$ at zero price and $7.14\times10^{-9}$ at the positive price.

[Van Bevern et al.](https://arxiv.org/pdf/1605.00901#page=10) give a scheduling path representation. [Martyr](https://arxiv.org/abs/1411.3981) studies finite-horizon switching costs. Here the extra step is justifying edge values under private feedback and a shared meter. This establishes an exact order optimum for the frozen rule in this synthetic model. Other application rules, adaptive orders, waiting penalties and field performance remain outside the comparison. A fixed order alone can improve the timing of paid evidence without adding capacity.

## Reproduce

[Protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/f27e4d787e779c16899787be9ffa97ab5f7bfd77) · [Words sealed before replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/896e3600a18695475a092f0aebf415ea1e77b31f)

From the repository root with Bash, Python 3.12, the standard library and assertions enabled.

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 220-synthetic/inputs.sha256
cd 220-synthetic
python3 -B example.py
python3 -B optimize.py | diff -u words.json -
python3 -B compare.py | diff -u results.txt -
python3 -B direct.py | diff -u verification.txt -
python3 -B certify.py | diff -u certificate.txt -
```

The diagnostic uses rounded public inputs as exact decimals. The main comparison uses the released intervals. The direct replay rebuilds the sign law, tracks refusals and checks each pair's grants. The forward search verifies the selected orders, distinct gaps and exact ties.
