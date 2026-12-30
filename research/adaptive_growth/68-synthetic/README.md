# When can a delayed audit replace a second live input?

[Issue #68](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/68) · [Frozen protocol](PROTOCOL.md) · [Proof and numerical guarantees](PROOF.md) · [Full bills and boundary checks](results.txt)

**A delayed audit beats the live second port if it is cheap enough.** With access priced at 1/2, a learner that decides after seeing the outcome can pay up to about **0.067693** per audit and still compete with the live planner. A learner that must order in advance reaches its limit at about **0.057979**. At the live use price of 5/32, neither delayed policy earns back the access fee against even a single port.

The difference is what the learner can do with the sign. A live input helps predict now and teaches the learner about the source. A delayed sign can only teach it for later requests. Waiting for the outcome before ordering lets the learner pay for that lesson selectively.

## Comparison

One of two fresh independent fair signs, X or Z, supplies Y with a flip probability of 1/8. The hidden choice of source is fair and stays fixed for 64 requests. Every policy chooses its live inputs before seeing the signs, commits its prediction and then observes Y. The learner can switch sources freely. Each audit reveals only that learner's skipped sign and arrives before the next request. All four policies optimize the full remaining horizon.

- **One** always takes one live input and has no audit access.
- **Live** can buy both inputs in time to predict, at 5/32 per second read.
- **Commit** always predicts with one input. It orders any delayed audit before seeing either sign.
- **Select** also predicts with one input. It decides on the audit after seeing that sign and Y.

The last three pay 1/2 upfront even if they never use the option. The comparison uses the unrestricted benchmarks from [#57](../56-synthetic/README.md). No finite memory constraint is imposed here.

## Four price boundaries

Each row compares the installed bill with a fixed benchmark. The low price gives a strict win and the high price a strict loss. **Below the exact tie the delayed policy wins. At or above it the strict claim fails.** Prices in the last column are rounded.

| Order decision | Benchmark | Low price | High price | Tie price |
|---|---|---:|---:|---:|
| Commit | Live | 0.05797932 | 0.05797933 | 0.057979321151260 |
| Select | Live | 0.06769284 | 0.06769285 | 0.067692840687331 |
| Commit | One | 0.07430054 | 0.07430055 | 0.074300542155270 |
| Select | One | 0.08437996 | 0.08437997 | 0.084379969959670 |

For example, at **0.06** only Select beats Live. At **0.08** Select beats One, Commit loses to One and Live wins overall. The ordering follows from the brackets. Each delayed policy makes the same decisions at the two ends of its own bracket, so the cost between those endpoints is exactly affine. This also gives the tie price from the expected number of audits.

## What survives at the matched price?

Each policy takes 64 first reads. The table reports expected extra reads and costs at **5/32 per use**. Error is summed squared error, operating cost includes use charges and the final bill includes access.

| Policy | Error | Extra reads | Use charges | Operating cost | Access | Final bill |
|---|---:|---:|---:|---:|---:|---:|
| One | 30.545112 | 0 | 0 | 30.545112 | 0 | 30.545112 |
| Live | 29.465439 | 3.289313 | 0.513955 | 29.979394 | 0.5 | **30.479394** |
| Commit | 29.823875 | 3.289150 | 0.513930 | 30.337805 | 0.5 | 30.837805 |
| Select | 29.866804 | 2.774157 | 0.433462 | 30.300266 | 0.5 | 30.800266 |

**Value of early delivery.** Live saves **0.358411** over Commit with the same order deadline. A supplementary calculation on the sealed orders attributes 0.358380 to using the second sign immediately on Commit's own purchases. Reoptimizing the orders adds only 0.000031. [Derivation](PROOF.md#separating-delivery-from-selection)

**Value of waiting to order.** Select saves **0.037539** over Commit with identical delivery time. It accepts 0.042928 more error while saving 0.080468 in charges. On the first request it orders only if Y matches X. Across the deployment it also uses rules that order only on a mismatch. The [full results](results.txt) split purchases by these rules. At some lower prices Select actually buys more than Commit. At 0.06769284 it buys about 3.9402 audits against 3.7886 and still saves 0.040685.

**How much can access cost?** At 5/32 per audit, subtract operating cost from each benchmark's final bill. Access must cost strictly less than the corresponding break-even value.

| Policy | Against One | Against Live |
|---|---:|---:|
| Commit | 0.207307380002 | 0.141589301622 |
| Select | 0.244846661558 | 0.179128583178 |

With zero use charge both delayed policies take 63 audits and tie at 30.097586 including access. The last audit has no future value. All comparisons are prior averages. Even at zero price the delayed bill in the Z-source world alone is 30.847585, above Live's 30.479394. The specified tie rule favors X.

These results apply to the synthetic persistent-source law and immediate delivery before the next request. They assume retrievability of the skipped sign at the stated prices. They leave storage, computation and routing unpriced and establish no hardware advantage or need to change structure during deployment.

## Reproduce

Run from this directory with Python 3.12 and assertions enabled. The first two checks and the supplementary calculation use the standard library. Only the price locator needs NumPy (tested with 2.3.5).

```sh
python -B example.py
python -B replay.py | diff -u results.txt -
python -B timing.py
python -B short.py | diff -u two.json -
python -B plan.py | diff -u seal.json -
```

The small example gives a selection saving of 19/20480 at 1/64 per audit. Expect three empty diffs. The main replay recomputes and verifies all 22 sealed policies before pricing and checks the four boundary signs. The final command also reruns the numerical locator. No downloads, sampled panels or external data are needed.
