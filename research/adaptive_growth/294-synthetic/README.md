# A second evaluation replaces a second slot

[Issue #294](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/294) · [Frozen design](PROTOCOL.md) · [Sealed decisions](policies.json) · [Bills](results.txt) · [Proof](PROOF.md) · [Independent search](verification.txt)

**Substitution alone closes the width gap.** With the option to pay 1/64 for a response on the opposite input, One and Adaptive make identical decisions and cost **1355961/4194304 ≈ 0.323286** each. Neither creates a slot, reserves signs or installs them later. Allowing both responses to be added gives the same optimum. The [one-slot calculation](certificate.txt) checks every tied optimum for this comparison. None uses a sum.

Without the option, Adaptive beats both fixed widths. It costs 0.351670 against 0.358214 for One and 0.397312 for Resident. This recovers [#288](../281-synthetic/README.md) with installation consuming the update. The result concerns a finite synthetic experiment with one inherited feature, free masks and specified charges. It gives no hardware cost estimate.

## What the learner does

Two tasks each give one noisy vote per round about which input direction matters. The learner can change one feature tuple or flip one installed task sign after each pilot pair. Every learner must decide before seeing either service input. A paid opposite evaluation uses the current shape and weight, costs an extra 1/64 even when the original response is suppressed, and expires after that prediction. It leaves the ordinary update available.

1. **First pair.** Fit the shape (1,1/4) with both weights 3/4 when both votes are positive. Reflect the shape if both are negative. On a conflict, fit (1,1/4) and substitute the opposite response for the task voting negative. The reflected shape with substitution on the other task ties exactly. The frozen shape order selects the former.
2. **Second pair.** If both votes repeat, keep the fit. On a repeated conflict pay again for the opposite response. If either vote changes, use the available write to fit the ordinary responses alone. A task with mixed votes has equal target coefficients on both phases, so it no longer needs the opposite orientation.

A conflict has probability 1/2. Each second vote confirms with probability 25/32 independently conditional on the first pair. One therefore buys **1/2 + 625/2048 = 1649/2048** extra evaluations on average, paying **1649/131072**. It pays nothing on agreement. Given either first conflict the expected count is 1649/1024 and the fee is 1649/65536. The second purchase is charged even when the tuple stays unchanged.

## Optimized comparisons

Control allows free masking and ordinary evaluation. Substitute adds the opposite response in place of the ordinary one. Sum also permits both together. Each row reoptimizes all choices, including the advance sign contract. Lower expected bills are better.

| Menu | One | Resident | Early | Late | Wait | Adaptive | Commit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Control | .358214 | .397312 | .387649 | .386789 | .358214 | **.351670** | .358214 |
| Substitute | **.323286** | .397312 | .387649 | .361537 | **.323286** | **.323286** | **.323286** |
| Sum | **.323286** | .397312 | .387649 | .361537 | **.323286** | **.323286** | **.323286** |

Resident pays for two slots throughout and freely chooses the second tuple before pilots. Its preloads (4,1,3,3) and (1,4,3,3) in quarters tie after operation counts. Early and Late commit to creation in the first or second round. Wait may create only in round two or decline. **Commit always chooses never**, which exactly matches One. Its gap is a separate date comparison and cannot be added to the One gap.

Under either paid menu, Resident and Early buy no extra evaluations and their optimized bills stay unchanged. Late buys one on each first conflict and none thereafter, paying 1/128 on average. Wait, Commit and Adaptive follow One. Under Control all counts and fees for extra evaluations are zero.

### First-pair differences

Each of the four first pairs has probability 1/4. The table holds the overall sign commitment, date and preload fixed within each comparison. A positive gap favors Adaptive. Both paid menus agree exactly.

| First votes | Control One | Control Adaptive | One minus Adaptive | Paid One and Adaptive | Paid gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| `++` | .337491 | .310705 | +3/112 | .310705 | 0 |
| `--` | .337491 | .310705 | +3/112 | .310705 | 0 |
| `+-` | .378938 | .392635 | −804301/58720256 | .335867 | 0 |
| `-+` | .378938 | .392635 | −804301/58720256 | .335867 | 0 |

| Comparator minus Adaptive | Control overall | Control per conflict | Paid overall | Paid per conflict |
| --- | ---: | ---: | ---: | ---: |
| One / Commit / Wait | 768563/117440512 | −804301/58720256 | 0 | 0 |
| Resident | 765745/16777216 | 47427/8388608 | 310487/4194304 | 261815/4194304 |
| Early | 301815/8388608 | 0 | 1079833/16777216 | 476203/8388608 |
| Late | 589197/16777216 | 247711/8388608 | 160433/4194304 | 150123/4194304 |

The control learner with one slot reserves signs. It wins both conflicts but pays for unused access on agreement. Adaptive declines and creates only on conflict. With substitution both learners lower their full conditional bill on the first conflicts. One saves 79035/1835008 and Adaptive saves 476203/8388608 on **each** conflict relative to their respective controls.

### Where the savings come from

| Expected cost | Control One | Control Adaptive | Paid One and Adaptive |
| --- | ---: | ---: | ---: |
| Mean squared error | 962985/4194304 | 3536175/16777216 | 881065/4194304 |
| Slot occupancy | 3/32 | 1/8 | 3/32 |
| Writes | 2447/524288 | 3471/524288 | 1423/262144 |
| Creation | 0 | 1/128 | 0 |
| Search | 3/2048 | 3/2048 | 3/2048 |
| Advance signs | 3/112 | 0 | 0 |
| Flips | 1/512 | 0 | 0 |
| Extra evaluations | 0 | 0 | 1649/131072 |
| **Total** | **10517223/29360128** | **5900047/16777216** | **1355961/4194304** |

Installation and subsequent rent are zero for all selected contracts. One saves 5/256 in prediction loss, 3/112 in advance fees and 625/524288 in net change charges. After paying for the extra evaluations it saves **128187/3670016**. Adaptive saves **476203/16777216** against its own control. Their difference equals the prior width gap.

**Summation can help a fixed tuple.** In the [public example](PROTOCOL.md#public-arithmetic-diagnostic), adding both responses on B reduces the substitution bill from 3817/64000 to 2317/64000. That example fixes the tuple. Optimizing the tuple and continuation removes the value of summation in the width comparison. All 24 selected policy tables, including forced access diagnostics, match across the two paid menus.

## Reproduce

[Protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/9894002414f2fef01e1288ba4e4414d96a3bab51) · [Decision and prediction seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c715ac17152ad4abf54582e5a6b6c73726aca383) · [First replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/362252406a99a721ceeb5f9cf3085f260e580fe6)

Use Bash from a full checkout and Python 3.12 with assertions. Only fitting uses NumPy (tested with 2.3.5).

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 294-synthetic/inputs.sha256
cd 294-synthetic
python3 -B example.py
python3 -B fit.py | cmp - policies.json
python3 -B replay.py | diff -u results.txt -
python3 -B verify.py | diff -u verification.txt -
python3 -B certificate.py | diff -u certificate.txt -
```

Seal SHA-256 `77ca9cef12e80c59864214c012523e504ce16fdc8693f70fb30d5b2a443c6757`. [Replay](replay.py) checks the seal, all 480 baseline actions and 63 itemized baseline bills. In [results.txt](results.txt), `evaluations` is a fee, `extra1` and `extra2` count paid responses and `summed` counts those retained alongside the ordinary response. The last tables hold the unreserved preload fixed for the forced installation comparisons. [Verification](verify.py) recomputes the optima with Python integers. [The short proof](PROOF.md) needs only the [one-slot enumeration](certificate.py). The optional external arithmetic check returned no answer. The example uses [local enumeration](example.py) only.
