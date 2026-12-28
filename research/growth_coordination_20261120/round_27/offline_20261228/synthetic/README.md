# How many rates have to be wrong to erase the allocator’s gain?

On either rare-correction panel, allowing a one-percentage-point error on four hours can reverse the allocator’s modeled advantage. **One witness raises the rate on hour 0 from 0.995 to 1 and lowers hours 1–3 from 0.535 to 0.525.** Leave the other 60 rates unchanged. Expected menu loss minus allocator loss falls from +0.0001676731 to −0.0000245099 nats across the same 64 hours.

These are deterministic sensitivity calculations on the [registered fixtures](../../prototype/FIXTURE.md). They supply no evidence about the prevalence of errors in real forecasts. [Protocol](PROTOCOL.md) · [Reproduction code](check.py)

## Frozen grid of sparse perturbations

Fix the emitted forecasts and value them at perturbed event rates. Each changed rate may move by at most δ in absolute probability, subject to [0,1]. The support budget s counts changed rates and is separate from the forecast risk constraint K=6. Positive gain favors allocation. The table applies to **both** rare panels because their issued forecasts and grower rates match exactly.

| s | Worst gain at δ=0.001 (nats) | Worst gain at δ=0.01 (nats) | First δ permitting a tie | Hours changed at the tie |
|---:|---:|---:|---:|---|
| 1 | +0.000151744099 | +0.000088028095 | 0.044697744598 | 1 |
| 2 | +0.000147992834 | +0.000050515442 | 0.022348872299 | 1–2 |
| 4 | +0.000140490303 | −0.000024509865 | 0.007822080199 | 0–3 |
| 8 | +0.000125485242 | −0.000174560479 | 0.003974439720 | 0–7 |
| 16 | +0.000095475119 | −0.000474661707 | 0.002322407047 | 0–15 |
| 32 | +0.000035454874 | −0.001074864162 | 0.001268154206 | 0–31 |
| 64 | −0.000084585617 | −0.002275269072 | 0.000664687040 | 0–63 |

Hour indices start at zero. To construct any tie witness, raise hour 0 if listed and lower each listed weak hour by the boundary δ, clipping at the probability limits. For **both fixed δ columns** the minimizing witness uses hours 0 through s−1. The first two tie witnesses omit hour 0 because it saturates after a change of 0.005. At larger errors a weak hour can therefore matter more. A further 1e−8 increase in δ after each computed tie permits a strictly negative gain.

For the near-uniform panel, all entries in both gain columns and the radius column are exactly zero for every s. The menu and allocator emit identical probabilities. No assignment can separate them.

## Exploratory follow-up · first strict loss at each fixed error

After computing the [frozen grid](PROTOCOL.md), we searched every integer support budget from 0 through 64. A strict loss means the minimum gain falls below −1e−12 nats. The table shows that first budget and its two neighbors for **both rare panels**. Each gain sums over all 64 hours.

| Maximum error δ | First loss s | Gain at s−1 (nats) | Gain at s (nats) | Gain at s+1 (nats) |
|---:|---:|---:|---:|---:|
| 0.001 | 42 | +0.000001693485 | −0.000002057780 | −0.000005809045 |
| 0.01 | 4 | +0.000013002788 | −0.000024509865 | −0.000062022519 |

At δ=0.001, raise hour 0 to 0.996 and lower hours 1–41 to 0.534. At δ=0.01, raise hour 0 to 1 and lower hours 1–3 to 0.525. In each case all other rates stay fixed. Restoring the last changed weak hour leaves the allocator ahead even in the worst case. The near-uniform panel stays tied at both error limits for every support.

The script independently checks every minimum by pricing both clipped endpoints on each hour and subtracting the s largest attainable reductions from the original gain. This uses the integer-budget calculation in Bertsimas and Sim, [*The Price of Robustness*](https://www.mit.edu/~dbertsim/papers/Robust%20Optimization/The%20price%20of%20Robustness.pdf#page=3) (2004, p. 37, after Eq. 4). The two thresholds describe these fixtures. The search for them was exploratory even where a threshold coincides with a frozen grid point.

## Calculation and checks

For menu probability m and allocator probability a the gain at rate r is
`(1−r) log((1−a)/(1−m)) + r log(a/m)`. This affine dependence puts a minimum at one of the clipped endpoints. Its slope is negative on hour 0 and positive on the 63 exchangeable weak hours of the rare panels. Every possible support is equivalent in price to a choice of whether to include hour 0 and a count of weak hours. Enumerating all such pairs up to s covers the entire feasible set. Each minimizing assignment is repriced on the original 64 rows.

The minimum is continuous and nonincreasing in δ. Bisection brackets the first tie within 1e−14 in rate units. We checked the unrestricted row-by-row endpoint calculation against the s=64 enumeration and [published radius](../../checks/valuation_radius_fixture.json) within 1e−12. We also checked that gains never increase as either budget expands. Calculations use 40-digit decimal arithmetic on the native binary64 inputs. Tables round the results for display.

## Generating laws and work

| Panel | Gain at grower rates (nats) | Gain at registered generating rates (nats) | Menu choice | Allocator path |
|---|---:|---:|---|---|
| Near uniform | 0 | 0 | casewise | equal cap |
| Rare aligned | +0.000167673100310 | +0.000167673100310 | common subset | general |
| Rare reversed | +0.000167673100310 | −0.000605696046114 | common subset | general |

Both rare panels center the sensitivity calculation on the same grower rates. The reversed generating law instead changes all 64 rates, moving hour 0 from 0.995 to 0.005 and hours 1–63 from 0.535 to 0.465. It is a separate negative control outside both fixed δ budgets. The registered expected gains match the original reference within 1e−12.

Both policies spend 0.292740985016592 nats of top-six risk to the precision shown, within 1e−12 of the allowance 6 log(1.05). Each direct menu call prices both constituents, taking 56 subset root steps on near-uniform and 55 on either rare panel. The allocator uses the equal-cap shortcut on near-uniform. On each rare panel it takes 54 threshold steps and 52 dual steps, and also pays the internal menu comparison with 55 subset root steps. These are selected native work counters, with no joint lift or timing benchmark.

## Reproduce from the repository root

```bash
python3 -B research/growth_coordination_20261120/round_27/offline_20261228/synthetic/check.py
```

Tested with CPython 3.12.3 and NumPy 2.3.5. The [model lock](../../prototype/model_lock.json) records CPython 3.12.14. Both policy vectors reproduce the published bytes despite the patch version difference. The checker validates the locked code and fixture before issuance and compares each forecast digest before using the generating law.

| SHA-256 input or issued pair | Digest |
|---|---|
| Fixture | `a0e7843f23648246a2acc04d5a0cf5d1c8f5ae67ddea6403b8c874b7c538520d` |
| Native solver | `7084561947721aff4c65237cc3e7de42edd9d2025c9131d057de6447dad18021` |
| Round 26 transform | `df1605c2c490d5c241ad7cbe0c4e360c30cce02209a794d347e9dd09e7437303` |
| Full-support reference | `b30db1f45080e70f16c2bc7d7152083de624fa0c961324bb632aeaa71606f7f4` |
| Near-uniform menu then allocator, big-endian float64 | `61bc4a78869e459e7fcf390db63d48f326004df28d7e2ddf1b1cf70d9509a98a` |
| Both rare panels, same ordering | `4d983703473fc1d9183eba911478fc25aebd792849f531af21929e9318273390` |
