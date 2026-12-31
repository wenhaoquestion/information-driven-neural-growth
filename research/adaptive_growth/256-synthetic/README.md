# Reflecting one task removes the gain from a second unit

[Issue #256](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/256) · [Protocol](PROTOCOL.md) · [Sealed policies](policies.json) · [Exact bills](results.txt) · [Proof](PROOF.md) · [Cross-check](verification.txt)

**One slot matches the adaptive optimum on every pilot history at both reservation prices.** With paid flips and the higher reservation price, its expected bill is **0.339444**, including the two bits and their changes. The previous best policy without switches costs 0.351670. Choosing a creation date after seeing evidence adds zero value here. The best date fixed before the pilots is never.

## What changes on a conflict?

Two tasks share a scalar feature with separate outgoing weights. A task can send either $x$ or $-x$ to all its slots. The learner must reserve this option for both tasks **before** the first pilots. The sign never changes a target or a pilot. In the [earlier experiment](../244-synthetic/README.md), one unit could only scale a common pair of coefficients on the two half-lines. Reflection lets one task read the pair backwards.

For example, after votes `+-` the desired coefficient pairs are (25/32, 7/32) for A and (7/32, 25/32) for B. The learner writes shape (1, 1/4) with both outgoing weights 3/4 and reflects B. This gives (24/32, 6/32) and (6/32, 24/32) with one tuple write and one flip. All four coefficients are as close to their targets as the grid permits.

The selected one-slot rule is simple.

1. Align the two first votes by reflecting B exactly when the votes differ. Orient the feature toward A's vote. Both outgoing weights start this round at 3/4.
2. Keep those signs for the rest of the episode. If both tasks confirm their first votes, skip the write. If one reverses, use slope 1/2 on the weaker side and weights 3/4 for the confirming task and 1/2 for the other. If both reverse, use $|x|$ with both weights 1/2.

Both sign bits are paid for even though this representative changes only B. The model makes **1/2 expected sign changes** and **1423/1024 expected writes**. The [proof](PROOF.md#why-creation-loses-with-reserved-signs) shows why creation is strictly dominated after reservation, including on rare second-round histories.

### Forcing the decision at the first pilots

Wait optimizes its write and sign decisions and can still create later. Early must create now. The table gives conditional **Wait minus Early** on each first conflict, including the continuation. The two actions share the same advance reservation, so its fee cancels.

| First votes | Decline, identity only | Reserve, paid flips | Reserve, free flips |
| --- | ---: | ---: | ---: |
| `+-` | +27815/2097152 | **−301815/4194304** | **−301815/4194304** |
| `-+` | +27815/2097152 | **−301815/4194304** | **−301815/4194304** |

Declining recovers the earlier strict early split. With reservation, Wait is exactly One and wins strictly on each conflict. Even forced early creation may use the signs. The comparison allows the best possible later refit under either action.

## Reoptimized episode bills

The hidden directions are independent and fair. Each pilot and service example independently reverses its task's direction with probability 1/8. Each round supplies one noisy vote per task, then permits a single tuple change and any legal sign changes before two fresh service inputs. The loss averages four squared errors. No service outcome is fed back.

Let $r$ price both sign bits together per period and $g$ price each actual flip. The table includes all charges. A reservation costs $3r$ over initialization and both rounds. Each column optimizes reservation separately. Totals round independently.

| $r$ | $g$ | One, Adaptive, Commit | Resident | Always early | Always late |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1/256 | **.312659** | .397312 | .384617 | .353367 |
| 1/112 | 1/256 | **.339444** | .397312 | .387649 | .380153 |
| 0 | 0 | **.310705** | .394382 | .382664 | .351414 |
| 1/112 | 0 | **.337491** | .397312 | .387649 | .378199 |
| Identity only | — | One and Commit .358376, Adaptive .351670 | .397312 | .387649 | .386789 |

At zero reservation price all models select the bits. One, Adaptive and Commit have identical bills in all four switch experiments. **Resident ties** its identity bill when flips cost 1/256. Reserving lowers expected writes by 1/2 and adds 1/2 flips at the same price. The tie rule prefers fewer writes. At 1/112, Resident and Early decline and the other models reserve under either flip price. Late saves on prediction loss relative to One but its additional slot period and split fee cost 3/64. A precommitted date can still adapt the signs and weights. At both prices it chooses One, matching Adaptive in loss and every charge.

### Paired results with both charges positive

All entries are exact expected charges at $r=1/112$, $g=1/256$. Every model also pays 3/2048 for common search, included in Total.

| Model | Test loss | Storage | Tuple writes | Creation | Reservation | Flips | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| One / Adaptive / Commit | 881065/4194304 | 3/32 | 1423/262144 | 0 | 3/112 | 1/512 | 9966127/29360128 |
| Resident | 26725/131072 | 3/16 | 1167/262144 | 0 | 0 | 0 | 104153/262144 |
| Early | 3484445/16777216 | 5/32 | 3471/524288 | 1/64 | 0 | 0 | 6503677/16777216 |
| Late | 26725/131072 | 1/8 | 1423/262144 | 1/64 | 3/112 | 1/512 | 697583/1835008 |

| Same policies, by hidden direction | Shared | Distinct |
| --- | ---: | ---: |
| One / Adaptive / Commit | .338346 | .340543 |
| Resident | .396763 | .397861 |
| Early | .379684 | .395614 |
| Late | .379054 | .381251 |

The regimes have equal mass and are hidden during fitting. One's loss and writes agree across regimes. Conflicts cost a flip and occur with probability 7/32 when directions are shared and 25/32 when they differ. [All paired differences and counts](results.txt) include both regimes and all four price combinations. In the file, `++` in the selected menu column means declined. The forced branch tables exclude the common reservation fee for that branch.

## When does splitting return?

For each model subtract its reserved bill at $r=0$ from its identity bill and divide by three. The result is the per-period reservation threshold. Below it reserve, above it decline. The [full table](verification.txt) includes choices on equality.

| Model | Paid flips | Free flips | Tie decision |
| --- | ---: | ---: | --- |
| Adaptive | 218169/16777216 | 687275/50331648 | Reserve |
| One / Commit | 383507/25165824 | 133297/8388608 | Decline |
| Resident | 0 | 1/1024 | Reserve |
| Early | 16959/16777216 | 83645/50331648 | Reserve |
| Late | 140183/12582912 | 148375/12582912 | Reserve |

With paid flips, the adaptive threshold is about **0.013004**, above 1/112. At equality, the original early-on-conflict policy and the reserved one-slot policy tie. Fewer creations select the latter. Above the threshold, Adaptive declines and strictly beats both fixed widths. One still reserves until its own higher threshold. Once both decline, the original saving over One of 112507/16777216 returns. The same ordering holds with free flips.

**Fixed signs** chosen before any pilots cannot lower the identity bill. They permute equally likely histories and may add charges. With free flips all four prespecified pairs tie before reservation charges. This isolates the value of responding to the first votes. No use of the second opportunity to change signs is needed by the winning rule.

This is a finite synthetic comparison with a known law, a common nine-shape dictionary, free masking, full occupancy charges and sign changes outside the one-write budget. It does not establish the cost of storing a physical switch or the result under a joint write budget. The one-bit implementation suggested by the policy was never priced separately. [Primary comparisons](PROTOCOL.md#decision-and-checks) give context for task-specific signs and shared weights.

## Reproduce

[Freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/ee8a666d5cae9f2a74a44c0c92bde0fa4bbd29dc) · [Seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c7ee037e213652e9f7ac7a8c5c8aa5d143fca3e2) · [Scoring](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/b3f5dae128a4ec32d3677abec89155bf4ae6800d)

Use Bash in a full checkout, Python 3.12 with assertions and NumPy 2.3.5 for fitting. The other checks use the standard library.

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 256-synthetic/inputs.sha256
cd 256-synthetic
python3 -B example.py
python3 -B fit.py | cmp - policies.json
python3 -B replay.py | diff -u results.txt -
python3 -B verify.py | diff -u verification.txt -
```

The seal SHA-256 is `e8b72cc8250b56b6edc9a54dde1f6291e54ccd11c843ec5987c13b8f2336a7f3`. The single public example agreed with [enumeration](example.py). [Replay](replay.py) checks original actions and bills as well as fresh outcomes. [Verification](verify.py) recomputes 18 optima with their creation, write and flip counts and checks the conflict gaps and thresholds.
