# Residuals can save storage even when a resident network predicts better

[Issue #232](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/232) · [Protocol](PROTOCOL.md) · [Sealed policies](policies.json) · [Exact bills](results.txt) · [Proof](PROOF.md) · [Cross-check](verification.txt)

**At the primary prices, deciding when to add a second ReLU costs 0.374401 per episode.** Keeping one costs 0.418789 and keeping two costs 0.412036. All three refit on the same noisy examples. The two-unit network predicts best and can reproduce every prediction of the growing network. Its spare occupies storage even while masked. That charge explains the win against two units.

## What triggers a split?

Two tasks independently need a positive or negative ReLU with equal probability. Every example flips its task's direction with probability 1/8. A learner sees one new pilot per task before each of two service rounds. The residual from the inherited unit, together with the pilot input, gives a noisy vote for the direction. The learner may replace one unit per round and mask any task's connections. We price four fresh predictions by mean squared error. No service labels return to the learner.

The optimal primary rule uses only the pilot votes.

| First votes | Second votes | Action | Probability of this path |
| --- | --- | --- | ---: |
| Different | Any | Split immediately | 1/2 |
| Same | Both reverse | Split in round 2 | 49/2048 |
| Same | Anything else | Stay at one | 975/2048 |

Different first votes raise the probability of distinct features from 1/2 to 25/32. The late split has a different explanation. When both tasks reverse, each has a 1/2 probability of either direction. Paying for both signs helps approximate the conditional mean even though there is no evidence favoring distinct over shared features. The [worked example](PROOF.md#why-the-late-split-pays) gives the exact margin.

## Who pays for what?

Storage costs 1/32 per occupied slot at initialization and after each round's decision. A split costs 1/64. A changed unit costs 1/256. All models pay for 12 feature products, including replay. The table gives expected **costs** rounded independently. The last column subtracts Split, so positive values favor splitting.

| Policy | Test loss | Search | Writes | Storage | Split fee | Total | Gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| One / never | .318146 | .001465 | .005428 | .093750 | 0 | .418789 | +.044388 |
| Resident | .217643 | .001465 | .005428 | .187500 | 0 | .412036 | +.037635 |
| **Split** | .232382 | .001465 | .006620 | .125748 | .008186 | **.374401** | 0 |
| Commit to round 1 | .225973 | .001465 | .006620 | .156250 | .015625 | .405933 | +.031532 |
| Commit to round 2 | .269880 | .001465 | .006620 | .125000 | .015625 | .418591 | +.044189 |
| Ordered resident | .217643 | .001465 | .005428 | .187500 | 0 | .412036 | +.037635 |
| Resident copy | .232382 | .001465 | .006620 | .187500 | 0 | .427967 | +.053566 |

**Value of seeing residuals before choosing the date.** The best decision before pilots is to split in round 1. It still uses all subsequent evidence to refit and mask. Adapting the date saves 4133/131072. The saving combines 1999/65536 less storage and 975/131072 less in fees, offset by 105/16384 more prediction loss. Expected writes tie at 3471/2048. This measures the value of conditioning the split decision on evidence already available to all learners.

**Value of deferring storage.** The resident copy matches all predictions and all write counts here. Its extra 4047/2048 slot periods cost 4047/65536, partially offset by avoiding 1073/131072 in fees. Optimizing the resident instead buys back 16705/1048576 in loss and write costs. It preloads a positive unit with both weights 3/4 and uses 1423/1024 expected writes. The [previous order result](../220-synthetic/README.md) motivated allowing both write orders. Forbidding reverse order leaves this resident optimum unchanged. The two policies even have the same seal entry.

## The average hides two reversals

Each column is a paired expected **comparator bill minus Split**, using the same policies in both regimes. Each regime has mass 1/2. The learner never sees the regime. [All components and counts](results.txt) are exact.

| Comparator | Overall | Shared | Distinct |
| --- | ---: | ---: | ---: |
| One | +.044388 | **−.011162** | +.099937 |
| Resident / ordered resident | +.037635 | +.077186 | **−.001916** |
| Commit to round 1 | +.031532 | +.060715 | +.002350 |
| Commit to round 2 | +.044189 | +.040413 | +.047966 |
| Resident copy | +.053566 | +.075539 | +.031593 |

One wins on shared tasks. Resident wins on distinct tasks. A rule choosing between them with knowledge of the regime would use information excluded from this comparison.

## Where the conclusion changes

Over the entire rectangle **1/64 ≤ storage ≤ 1/16 and 0 ≤ fee ≤ 1/64**, even the same sealed primary policy beats both reoptimized fixed widths. Giving the fixed widths free search preserves both strict signs. At the primary fee with equal search, the exact interval for this policy is **1331/109056 < storage < 2503/33552**. The endpoints tie Resident and One respectively. The [two inequalities](PROOF.md#price-region) characterize the comparison for any allowed price. Reoptimizing Split may enlarge the region.

At each of the four registered points we reoptimized Split. These are exact overall gaps.

| Storage | Fee | One minus Split | Resident minus Split | Best committed date minus Split |
| ---: | ---: | ---: | ---: | ---: |
| 1/32 | 1/64 | 2909/65536 | 39463/1048576 | 4133/131072 |
| 0 | 0 | 11925/131072 | −9985/1048576 | 0 |
| 0 | 1/64 | 20689/262144 | −22629/1048576 | 935/262144 |
| 1/32 | 1/8 | 0 | −7081/1048576 | 0 |

At zero prices the resident copy ties the entire bill and the optimized resident improves on it. With free storage and a positive fee even the copy wins whenever splitting has positive probability. At the high fee Split never expands. It ties One, and Resident wins.

These are exact optima for a small synthetic decision problem. They depend on the inherited unit, known law, free policy computation and masks, one write per round, discrete weights and the occupancy tariff. The result supplies no evidence that a larger network needs to grow for representational reasons or that the tariff approximates hardware cost. The order check concerns the resident control only. There is no field or prospective claim.

## Reproduce

The [protocol commit](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/1b65f3e3019ebc940af87db678b2d7389a1aaa52) precedes the [prediction seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/96b1b558d020b9f8c5543a06d3b84deeb673e63f). Its `policies.json` SHA-256 is `5c84ed8d6fd75fcb4c325cf96c54c819e84767eb49c31726da1cd24c603d1b81`. The [scoring commit](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/4642b4975f44478a9e0c3a403396b8e47b8e5df1) follows the seal.

Run in Bash from a full checkout with Python 3.12, standard library and assertions enabled.

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 232-synthetic/inputs.sha256
cd 232-synthetic
python3 -B example.py
python3 -B fit.py | cmp - policies.json
python3 -B score.py | diff -u results.txt -
python3 -B verify.py | diff -u verification.txt -
```

The public arithmetic example agreed with a separate enumeration in [example.py](example.py). The decisive checks are [score.py](score.py), which reconstructs predictions and pairs fresh outcomes, and [verify.py](verify.py), which independently optimizes the values without importing [fit.py](fit.py). The [protocol](PROTOCOL.md#closest-comparisons) identifies the primary literature and the comparison it leaves open.
