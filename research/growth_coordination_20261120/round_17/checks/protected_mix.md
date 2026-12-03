# A monthly loss budget reduced the fitted policy’s loss against its fixed reference

On the archived 2024–25 Thomas Street forecasts, the budgeted mixture lost 1.758 nats to the fixed warm fitted forecast under delayed release and 1.609 under prompt release. This recovered 6.445 and 5.277 nats of the uncapped fitted H=8 policy’s loss. The fixed 50:50 mixture had the lowest loss of these four alternatives on both clocks. The comparison was specified after the original Round 17 results were available. It reuses the archived forecasts for each clock without refitting either model. [Original policies and release chronology](../evaluation/RESULTS.md) · [Archived probability receipt](../evaluation/execution_receipt.json)

| Forecast | Delayed log loss | Delayed excess over reference | Prompt log loss | Prompt excess over reference |
|---|---:|---:|---:|---:|
| Fixed warm fitted reference | 10,580.975 | 0 | 10,516.526 | 0 |
| Uncapped fitted H=8 | 10,589.179 | +8.204 | 10,523.412 | +6.886 |
| Fixed 50:50 mixture | 10,580.953 | −0.023 | 10,515.490 | −1.036 |
| Budgeted mixture | 10,582.733 | +1.758 | 10,518.135 | +1.609 |

Each clock issued and settled all 35,080 direction-hours. The attainable lower and upper bounds on each issued comparison therefore equal its observed excess loss. Both clocks began with 74.4 nats of capital. Mean monthly weight on the fitted policy was 0.4318 delayed and 0.6790 prompt. Weighting by direction-hours gives 0.4324 and 0.6789. Every delayed month used a fractional weight, ranging from 0.3072 to 0.6899. On the prompt clock the range was 0.5035 to 1, reaching 1 only in December 2025. [Monthly weights, paired bounds and probabilities’ digests](protected_mix.json)

**What the budget covers.** At each monthly issue the available capital was C − E, where C started at 74.4 and E was the total reserved on outstanding panels. Due releases were processed first. On a known row, settlement credits the realized log gain over the reference. A permanently missing row is charged the larger of its two possible excess losses. A new panel reserves the sum of those rowwise maxima over every intended row. The chosen weight is the largest binary64 λ between zero and one whose reservation fits half the available capital. The computation uses each archived reference and proposal probability. It does not use issue-month labels to choose λ.

The maximum possible cumulative excess loss so far, conditional on the released outcomes, is bounded by B − C + E. Before a release its rows carry the full reservation. At release their actual or worst-case charge cannot exceed that reservation. A new reservation uses at most half of remaining free capital. These two facts give the lifetime upper bound B at every issue or release, independent of directional dependence. Conditional on unrestricted binary completions, the rowwise worst-case bounds are attainable for the already issued probabilities. [Algorithm](protected_mix.py)

| Budget measure | Delayed | Prompt |
|---|---:|---:|
| Maximum prequential liability | 55.800 nats, February 2024 | 40.275 nats, September 2024 |
| Minimum free capital | 18.600 nats | 34.125 nats |
| Mean / maximum outstanding or reserved cost¹ | 24.247 / 55.800 nats | 35.923 / 37.256 nats |
| Final capital after all releases | 72.642 nats | 72.791 nats |
| Charge evaluations on distinct forecast pairs | 143,417 | 136,362 |
| Equivalent ungrouped row evaluations | 1,986,314 | 1,882,640 |

¹ The mean is the reservation on a newly issued month. The maximum is the total outstanding across all unresolved months. Grouped search and mixture formation took about 25 ms per clock in this run, excluding file I/O and model training. The protected-probability arrays cached across outstanding months peaked at 23,808 bytes delayed and 11,904 prompt. [Work and capital ledger](protected_mix.json)

**Reproduction.** In the receipt, `clocks[clock].months` gives each λ as a round-trip JSON number and as `lambda_hex`. For original float64 arrays r = `p_fixed_fit` and p = `p_fit8`, the exact operations are `np.add(r, np.multiply(np.float64(lam), np.subtract(p,r)))`. The monthly digest hashes big-endian float64 results in original issued-row order. The independent verifier recalculated all 48 monthly weights with its own rowwise search, matched all 48 probability digests, and reconciled 96 issue and release ledger entries. A two-clock fixture checked every completion of three missing binary labels at every prefix. [Independent verifier](protected_mix.verify.py) · [Verification receipt](protected_mix.verification.json)
