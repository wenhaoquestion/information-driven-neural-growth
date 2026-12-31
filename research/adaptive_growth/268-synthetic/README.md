# A shared update limit restores a width advantage only at the higher price

[Issue #268](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/268) · [Protocol](PROTOCOL.md) · [Sealed decisions](policies.json) · [Paired bills](results.txt) · [Proof](PROOF.md) · [Independent checks](verification.txt)

**At 1/112 per period for both sign bits, Adaptive costs 0.351670, One costs 0.358214 and Resident costs 0.397312.** Each round allows a flip or a write. Adaptive declines the bits before seeing the pilots and creates a second unit only when the first votes conflict. One reserves the bits and flips the task with the negative vote on conflict.

**One is cheaper on both conflicts.** Adaptive wins overall because it avoids paying for the bits on agreements. With free reservation, One matches Adaptive on every history. Allowing a write and a single flip together restores this tie at both prices, even with both fees charged.

## What can change in a round?

A and B each have a hidden direction, independently fair. Each example reverses its task's direction with probability 1/8. Each learner sees the same pilot per task at +1 in round one and −1 in round two, then updates before predicting on two fresh inputs. Loss is mean squared error across the four predictions. No service labels return to the learner.

A slot holds one of nine two-sided ReLU shapes and two outgoing weights. A tuple write can change all three together. A task sign reflects its input to all slots. Before the pilots the learner chooses whether to reserve both signs. They start at identity and stay there if declined. A write and a flip each cost 1/256. Masks are free. The three rules differ only in the allowed combinations.

| Update rule | Allowed in one round |
| --- | --- |
| Shared | Skip, write one tuple or flip one task sign |
| Fused | Any shared action or one write together with one flip |
| Independent | At most one write and up to two flips, as in [#261](../256-synthetic/README.md) |

Creation of a permanent zero-output clone is a separate decision before the update. It costs 1/64. Occupancy costs 1/32 per allocated slot at initialization and after each update, including masked slots. The sign pair costs $r$ on each of these three occasions if reserved. Search costs 12/8192 for everyone.

## Reoptimized expected bills

One keeps one slot. Resident has two and freely preloads its second tuple before pilots. Adaptive can create after either pair of pilots. Commit chooses never, Early or Late before pilots and can adapt all its other actions. The best advance date is **never** in every row. Its full policy matches One.

| Rule | $r$ | One / Commit | Resident | Early | Late | Adaptive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared | 0 | **.331429** | .397312 | .387649 | .372206 | **.331429** |
| Shared | 1/112 | .358214 | .397312 | .387649 | .386789 | **.351670** |
| Fused | 0 | **.312659** | .397312 | .384617 | .353367 | **.312659** |
| Fused | 1/112 | **.339444** | .397312 | .387649 | .380153 | **.339444** |
| Independent | 0 | **.312659** | .397312 | .384617 | .353367 | **.312659** |
| Independent | 1/112 | **.339444** | .397312 | .387649 | .380153 | **.339444** |

The [exact bills](results.txt) give every component by rule, reservation price and hidden regime, as well as each forced reservation branch. The first tables omit the reservation charge common to a branch. The selected tables include it. Rounded entries here are for reading only.

### Why the higher shared price is decisive

Adaptive saves **768563/117440512** over One and **765745/16777216** over Resident. The value of waiting to choose a date equals the first saving because Commit chooses One. These are two comparisons against the same policy. Adding them would double count the gain.

| Policy | Loss | Occupancy | Writes | Creation | Reservation | Flips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One / Commit | 962985/4194304 | 3/32 | 2447/524288 | 0 | 3/112 | 1/512 |
| Resident | 26725/131072 | 3/16 | 1167/262144 | 0 | 0 | 0 |
| Adaptive | 3536175/16777216 | 1/8 | 3471/524288 | 1/128 | 0 | 0 |

Add 3/2048 common search to each row. One's flip charge exactly offsets its saving on writes relative to Adaptive. Adaptive pays 1/32 more for storage and 1/128 for creation. It recovers 3/112 from declining the signs and 315765/16777216 from lower mean prediction loss. Resident predicts best. It pays for two more slot periods than Adaptive on average.

| Comparator minus Adaptive | Overall | Shared directions | Distinct directions |
| --- | ---: | ---: | ---: |
| One / Commit | +.006544 | +.026800 | **−.013712** |
| Resident | +.045642 | +.079837 | +.011447 |
| Early | +.035979 | +.062758 | +.009200 |
| Late | +.035119 | +.033488 | +.036750 |

The latent regimes each have probability 1/2. The policies are selected before knowing the regime. Distinct directions make conflict more frequent, so One wins in that group.

## Would a learner create on conflict?

Hold the advance reservation decision fixed. **Wait** rules out immediate creation but can create in round two. **One** rules out creation entirely. Each action gets its own best continuation. The following conditional bills apply separately to `+-` and `-+` in A, B order. Add $3r$ to each reserved total. This fee cancels in the difference.

| Advance choice | One | Wait | Early | Wait minus Early |
| --- | ---: | ---: | ---: | ---: |
| Decline under any rule | 425771/1048576 | 3404921/8388608 | 3293661/8388608 | **+27815/2097152** |
| Reserve, shared | 1477033/4194304 | 1477033/4194304 | 3293661/8388608 | **−339595/8388608** |
| Reserve, fused or independent | 1319577/4194304 | 1319577/4194304 | 101337/262144 | **−301815/4194304** |

Declining makes immediate creation strictly better than waiting on either conflict. If forced to wait, the learner creates only when both votes repeat the initial conflict. The option to create later has a small value over One, yet it cannot recover the first service loss. With reservation, Wait and One have identical policies. A [direct bound](PROOF.md#why-waiting-wins-on-conflict-after-reservation) rules out immediate creation even if the extra slot could attain the conditional mean for free after allocation.

Now compare the actual optimized contracts at $r=1/112$ under the shared rule. One reserves, Adaptive declines. The [paired gap by first vote](verification.txt) includes those different commitments.

| First votes | Probability | One minus Adaptive |
| --- | ---: | ---: |
| `++` or `--` | 1/2 | +3/112 |
| `+-` or `-+` | 1/2 | −804301/58720256 |

On agreements both fit the same predictions and One pays for unused signs. On conflicts One wins even after paying for the signs. Averaging these rows gives the strict overall saving above. Neither learner may decide whether to reserve after learning which row occurs.

## Why fusion is enough

Under the shared rule with signs reserved, a conflict uses the first update to reflect the negative vote's task. The inherited positive feature keeps weights (1/2,1/2). Round two uses a tuple write. Under fusion a first-round write can accompany the flip. Both tasks can immediately use the well-aligned shape with weights (3/4,3/4). This saves **5/256 in expected test loss**, offset by 399/2048 extra expected writes at 1/256 each. The net saving for reserved One is **9841/524288**. The [derivation](PROOF.md#what-fusion-buys) tracks which service predictions change.

No independent optimum selected by the tie rules uses two flips together. All six independent tables, including Wait, are also optimal and identical under fusion. Resident even attains its independent bill under the shared rule, helped by its advance preload. With free reservation it ties the cost of declining and takes the signs to reduce writes. Under the shared rule Early ignores the signs even if forced to reserve. It declines on the free-price tie.

### Reservation thresholds

Below the listed per-period price, reserve. Above it, decline. The [exact check](verification.txt) includes every tie decision.

| Rule | Adaptive | One / Commit |
| --- | ---: | ---: |
| Shared | 339595/50331648 ≈ .006747 | 226051/25165824 ≈ .008982 |
| Fused or independent | 218169/16777216 ≈ .013004 | 383507/25165824 ≈ .015239 |

Under the shared rule, 1/112 lies between the thresholds. One saves only 9493/58720256 by reserving. Adaptive and One tie at the adaptive threshold, where fewer creations favor reservation. Above it Adaptive beats both fixed widths. The inference is limited to the known synthetic law, full occupancy, free masks, the inherited tuple and the specified update constraints. A hardware cost or a general need for growth does not follow.

## Reproduce

[Protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/03eeb97711a982b2fcfc2d47f921445c1b495c36) · [Decision and prediction seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/095cc374610356541ae6d7f2100f90340ebe91fd) · [Scoring](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/209b4de49deeb9ecc7b1bb24ef5a63e880049d24)

Run in Bash from a full checkout with Python 3.12 and assertions. Only fitting uses NumPy (tested with 2.3.5).

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 268-synthetic/inputs.sha256
cd 268-synthetic
python3 -B example.py
python3 -B fit.py | cmp - policies.json
python3 -B replay.py | diff -u results.txt -
python3 -B verify.py | diff -u verification.txt -
```

Seal SHA-256 `a6449ceacab84ce1b29d00a4890ef1a5ea952c1b881a7f0f6324f3a5598291be`. The public arithmetic diagnostic agreed with [local enumeration](example.py). [Fitting](fit.py) and [replay](replay.py) reuse the released dictionary and example scorer respectively. [Verification](verify.py) independently computes all 24 branch optima, the conditional costs, action counts and reservation boundaries.
