# One slot can match growth if it can use the switch immediately

[Issue #281](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/281) · [Protocol](PROTOCOL.md) · [Sealed policies](policies.json) · [Exact bills](results.txt) · [Proof](PROOF.md) · [Verification](verification.txt)

**When installation leaves the update available, One and Adaptive choose the same policy and cost 0.348170 each.** Both wait for the first two pilots. If the votes conflict, they rent the pair of signs and flip the negative task before the first service input. If the votes agree, they never rent. Neither creates a slot.

**When installation consumes the update, Adaptive retains its 0.006544 average advantage over One.** One reserves before seeing the pilots. Adaptive declines and creates a second slot on either first conflict. No selected policy rents. All the [advance-only results](../268-synthetic/README.md) survive this offer.

## What the switch buys

In the [two-task experiment](PROTOCOL.md), each task has a fair hidden direction that independently reverses on 1/8 of examples. The learner sees two rounds of pilots. After each pair, it can change a whole feature tuple or reflect one task's input across all slots. Each change costs 1/256. The two service labels per round are never fed back. The bill adds charges to the mean of the four squared errors.

A second slot can be created after either pilot pair for 1/64 plus 1/32 per occupied period. Creation leaves the update available. Any learner can reserve both signs for three payments of 1/112. The new option is to enable them together at identity after a pilot pair for 1/64 plus 1/112 per remaining period, including the current one. A flip still consumes an update and incurs its fee. The two rental rules differ only in whether installation itself uses the update.

### Optimized full bills

| Rule | One | Resident | Early | Late | Wait | Adaptive | Commit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Advance only | .358214 | .397312 | .387649 | .386789 | .358214 | **.351670** | .358214 |
| Outside the update | **.348170** | .397312 | .387649 | .386789 | **.348170** | **.348170** | **.348170** |
| Consumes the update | .358214 | .397312 | .387649 | .386789 | .358214 | **.351670** | .358214 |

One holds one slot. Resident optimizes the second slot's preload before pilots and pays for both throughout. Two preloads tie even on counts, (4,1,3,3) and (1,4,3,3) in quarters. The frozen order selects the first. **Commit** chooses a date before pilots. Never (One) strictly beats first (Early) and second (Late) in every row. Adaptive can choose after the pilots. Wait postpones the creation decision until the second pair and can still decline. All retain the same sign options.

Under the consuming rule, Adaptive saves **768563/117440512** against One and **765745/16777216** against Resident. The separate saving over Commit equals the One gap. With installation outside the update, the exact One and Commit gaps are zero. Resident still costs **1442825/29360128** more than Adaptive. These are alternative comparisons, so their savings cannot be added.

### First votes under the chosen contracts

Each row conditions the overall policies on one first pair. Each pair has probability 1/4. Keep the reservation, date and resident preload fixed. The advance-only control and consuming rule coincide throughout.

| Votes | One, consumes | Adaptive, consumes | One minus Adaptive | Outside, both | Outside gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| `++` | .337491 | .310705 | +3/112 | .310705 | 0 |
| `--` | .337491 | .310705 | +3/112 | .310705 | 0 |
| `+-` | .378938 | .392635 | −804301/58720256 | .385634 | 0 |
| `-+` | .378938 | .392635 | −804301/58720256 | .385634 | 0 |

**One still wins on each conflict when installation consumes the update.** The average reverses because One pays for signs even on agreement. One also wins in the subgroup with distinct hidden directions, where conflicts are more common. Neither learner can select on those directions.

### How the gap closes

Installing outside the update gives One exactly the same service predictions, writes, flips and masks as advance reservation on all 20 prefixes. Only the access bill changes. On agreement One saves 3/112. On conflict it pays 15/448 instead of 3/112, an extra 3/448. Averaging saves **9/896**. Adaptive also improves, saving **411085/117440512**. Its new policy drops creation on both conflicts. The difference between those two savings exactly equals the old width advantage.

| Expected charge | One reserving | Adaptive creating on conflict | Both renting on conflict |
| --- | ---: | ---: | ---: |
| Prediction loss | 962985/4194304 | 3536175/16777216 | 962985/4194304 |
| Slot occupancy | 3/32 | 1/8 | 3/32 |
| Tuple writes | 2447/524288 | 3471/524288 | 2447/524288 |
| Creation | 0 | 1/128 | 0 |
| Advance signs | 3/112 | 0 | 0 |
| Flips | 1/512 | 0 | 1/512 |
| Enabling | 0 | 0 | 1/128 |
| Rented periods | 0 | 0 | 1/112 |
| Search | 3/2048 | 3/2048 | 3/2048 |
| **Total** | **10517223/29360128** | **5900047/16777216** | **10222311/29360128** |

### Would a second chance suffice?

Here both learners start **unreserved** on either first conflict. Defer preserves the second-round rental option and all allowed creation choices. This diagnostic fixes a different contract from One's optimized advance choice under the consuming rule.

| Rule and learner | Enable now | Defer | Defer minus now |
| --- | ---: | ---: | ---: |
| Outside, One | 11322271/29360128 | 5936893/14680064 | +551515/29360128 |
| Outside, Adaptive | 11322271/29360128 | 3293661/8388608 | +411085/58720256 |
| Consumes, One | 3599957/7340032 | 425771/1048576 | −77445/917504 |
| Consumes, Adaptive | 3599957/7340032 | 3293661/8388608 | −5744029/58720256 |

With the update available, a forced delay makes One rent only if both votes repeat the conflict. This saves 23901/14680064 versus never getting signs, conditional on the first conflict. Adaptive would instead create immediately if forced to defer rental. Both prefer enabling now. When installation consumes the update, a final-round purchase cannot change either prediction. The [short bound](PROOF.md#why-a-late-rental-cannot-catch-up) explains the difference.

These comparisons isolate the timing of access for a known finite law, a particular inherited tuple, free masks and full occupancy prices. One can change its representation while remaining one slot wide. This experiment gives no hardware estimate or general guarantee about the value of extra width.

## Reproduction

[Design freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/b252ade15eb9e8f613b57923a35b9736e3152e28) · [Prediction seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/377d9b7012ff64b36f2c153b56a4b19387ec1e93) · [First replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/28abaa50c4506a31bbbeda896de093cae7a1f7a1)

Use Bash from a full checkout with Python 3.12 and assertions enabled. Only fitting needs NumPy (tested with 2.3.5).

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 281-synthetic/inputs.sha256
cd 281-synthetic
python3 -B example.py
python3 -B fit.py | cmp - policies.json
python3 -B replay.py | diff -u results.txt -
python3 -B verify.py | diff -u verification.txt -
python3 -B bounds.py | diff -u bounds.txt -
```

Seal SHA-256 `208761f93c69288a000a3096e5c22e7567ec7048bdd05de55b37bad81229c4ea`. The public arithmetic check agreed with [local mask and tuple enumeration](example.py). The [paired ledger](results.txt) gives all charges and gaps by first votes and latent regime. Its last four columns in the main tables are creation and installation probabilities by round. The final tables compare unreserved actions at the same preload. [Independent optimization](verify.py) checks costs, counts, tied preloads and commitments. [Bounds](bounds.txt) use the prior control and a separate one-slot calculation.
