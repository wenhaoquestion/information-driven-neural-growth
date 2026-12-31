# One shape handles double reversals. Conflicting votes still justify a split.

[Issue #244](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/244) · [Frozen comparison](PROTOCOL.md) · [Sealed predictions](policies.json) · [Paired bills](results.txt) · [Derivation](PROOF.md) · [Independent calculation](verification.txt)

**The two-sided unit removes every late split at the base price.** When the tasks disagree on their first pilot votes, the learner still adds a second unit immediately. This happens half the time. Its expected bill is **0.351670**, against 0.358376 for one unit and 0.397312 for two resident units. The best date chosen before evidence is now **never**.

The result depends on what the learner pays to store a shape. With the nine-shape dictionary fixed, an extra **112507/16777216 ≈ 0.006706** per occupied slot per period closes the gap to one unit. If every learner may choose the cheaper original dictionary before the pilots, the best adaptive policy switches dictionaries before that tie. It beats both optimized fixed widths throughout the tested price range.

## Which evidence calls for a second unit?

A and B have independent hidden directions. Each example reverses its task's direction with probability 1/8. One pilot per task arrives at +1, then another at −1. Reading the residuals gives two noisy votes each round. After each pair the learner can change one tuple, then serves both tasks on fresh examples. The four squared errors are averaged. The learner sees no service feedback.

Each unit supplies **one scalar** $a\max(0,x)+b\max(0,-x)$ to both tasks. Each task may mask it or apply its own weight. All coefficients and weights are in quarters between zero and one with $\max(a,b)=1$. Both slots can be refitted in either order. The [original two shapes](../232-synthetic/README.md) are the endpoints (1,0) and (0,1).

The table conditions on the same pilots for both alternatives. A positive difference favors the second action named. Vote strings give A then B within each round.

| Evidence | Difference in expected bill | Original | Nine shapes |
| --- | --- | ---: | ---: |
| `++--` | Create minus keep at round 2 | −3/256 | **+3/64** |
| `--++` | Create minus keep at round 2 | −3/256 | **+3/64** |
| `+-` | Wait minus split at round 1 | +1591/32768 | **+27815/2097152** |
| `-+` | Wait minus split at round 1 | +1591/32768 | **+27815/2097152** |

**Both tasks reverse.** Each conditional mean becomes $|x|/2$. Writing shape (1,1) with both weights 1/2 fits both means exactly. Forcing the learner to split from the same first-round state leaves the best loss and write count unchanged. It adds 1/32 storage and 1/64 in fees. In the original experiment the same decision saved 3/256.

**First votes conflict.** After `+-`, the two desired coefficient pairs are (25/32, 7/32) and (7/32, 25/32). One unit can only scale a common pair. Its least summed squared coefficient error is 81/256. A split writes shape (1/4,1) with weights (1/4,3/4) into slot 2 and masks the inherited unit for B. The predictions then have coefficient pairs (9/16,4/16) and (3/16,12/16). The comparison above includes the continuation and all charges. **Wait can still split after the next pilots.** It optimizes its first write for that option. Committing to one unit instead costs 112507/8388608 more than splitting immediately on this prefix.

## Full occupancy with no shape surcharge

Every slot costs 1/32 at initialization and after each round, even if masked. A split costs 1/64. A changed tuple costs 1/256. All learners pay the common 12/8192 for search. Values below are expected costs rounded independently. [Exact results](results.txt) also include counts and every component by regime.

| Nine-shape policy | Prediction loss | Writes | Storage | Split fee | Search | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One / never | .257826 | .005335 | .093750 | 0 | .001465 | .358376 |
| Resident | .203896 | .004452 | .187500 | 0 | .001465 | .397312 |
| Always early | .207689 | .006620 | .156250 | .015625 | .001465 | .387649 |
| Always late | .238079 | .006620 | .125000 | .015625 | .001465 | .386789 |
| **Adaptive** | .210772 | .006620 | .125000 | .0078125 | .001465 | **.351670** |

| Paired comparator minus adaptive | Overall | Shared directions | Distinct directions |
| --- | ---: | ---: | ---: |
| One / best date | +.006706 | **−.028073** | +.041485 |
| Resident | +.045642 | +.079837 | +.011447 |
| Always early | +.035979 | +.062758 | +.009200 |
| Always late | +.035119 | +.033488 | +.036750 |

The regimes each have probability 1/2. All policies, including the date, were chosen without knowing the regime. **One wins on shared directions.** The resident preloads shape (1,1/4) with weights (3/4,3/4). It has lower overall prediction loss and fewer writes than Adaptive. Paying for two extra slot periods in expectation costs it 1/16, more than those savings and the avoided fee. A masked spare can still copy the adaptive trajectory.

**Date versus capacity.** Choosing when to expand after observing the pilots saves 112507/16777216 against the best precommitted date. This equals the gap to One because never is optimal among the dates. The two savings cannot be added. Mandatory early expansion lowers prediction loss and increases the total. Against always late, Adaptive uses the same expected four slot periods and the same expected writes, saves 1/128 in split fees and cuts loss by 458125/16777216.

## Charging for the extra shapes

The fixed-length shape field grows from one to four bits. Each task weight still uses three. Let $h$ price the three extra bits together per occupied slot period and $q$ price each of 42 added search products per episode. The extra products are deterministic functions of the original products. Their price tests a full dictionary scan. It buys no information. The benchmark $h=3/224$ charges the new bits at the old seven-bit slot's average rate. These tariffs are assumptions.

| Extra storage $h$ | Per product $q$ | One | Resident | Adaptive | Adaptive decision |
| ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 0 | .358376 | .397312 | .351670 | Split on conflict |
| 0 | 1/8192 | .363503 | .402439 | .356797 | Split on conflict |
| 3/224 | 0 | .398555 | .477669 | .398555 | Never |
| 3/224 | 1/8192 | .403682 | .482796 | .403682 | Never |

With nine shapes, search adds $42q$ to every bill. For $0\le h\le1/16$ the optimal adaptive bill is the smaller of the two lines

$$
\frac{5900047}{16777216}+4h+42q,\qquad
\frac{3006277}{8388608}+3h+42q.
$$

The first pays to split only on conflict. The second is One. Equality selects One, which remains optimal above the threshold. Resident and the two mandatory dates cost more than One throughout.

**Allow the encoding itself to be chosen before pilots.** The original fixed winner is Resident at 432051/1048576. Its best precommitted date is early at 106413/262144. Original Adaptive costs 98147/262144. At zero surcharges even the expanded One beats original Adaptive. Giving Adaptive the same choice of dictionary matters. It chooses the expanded conflict rule exactly when

$$
4h+42q < 381361/16777216.
$$

At equality the two adaptive encodings tie. The original wins the tie rule and is cheaper above the line. Throughout $0\le h\le1/16$, $0\le q\le1/1024$, Adaptive saves at least **68667/67108864** against the best fixed width and the best precommitted date with the same prior encoding choice. The [bound is attained](PROOF.md#choosing-the-dictionary-before-evidence) at $q=0$, $h=381361/67108864$.

This is an exact synthetic result under a known law, restricted shapes and weights, one write per round, free masks and full occupancy. It does not establish a hardware price, a need for growth with separate outputs for each phase, or a field result. [Related work](PROTOCOL.md#falsifier-and-checks) distinguishes adjustable hinges from separate phase outputs.

## Replay

[Protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c63f0b728480e38e4907c39e1f1f8d24a1819c35) · [Prediction seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/aa1ebc50b1db09182e44cb4b8918ec08da713f9a) · [Scored replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/34559b2655b2d5017f77203e8d2fd84beab2fc76)

From a full checkout in Bash with Python 3.12 and assertions enabled. Only the fit uses NumPy (tested with 2.3.5).

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 244-synthetic/inputs.sha256
cd 244-synthetic
python3 -B example.py
python3 -B fit.py | cmp - policies.json
python3 -B replay.py | diff -u results.txt -
python3 -B verify.py | diff -u verification.txt -
```

The seal SHA-256 is `b5b9f9162838cb32b40ab4bbfe86913863a31d751111375975fa0430c83608f6`. [Replay](replay.py) reconstructs all service predictions and checks the original bills. [Verification](verify.py) checks all 100 original actions and independently computes the finite optima using direct outcome sums. The public conflicting-vote calculation agreed with the local [grid enumeration](example.py).
