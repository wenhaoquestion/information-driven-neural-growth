# Keeping the adaptive parent after a split

**Recommendation for the research lead.** Keep local mixing as the challenger when a system already searches for new splits. On 40 matched seeds it preserved all but 0.693 cumulative nats of hard growth's 228.907-nat gain over freezing when the interaction lasted. When the interaction disappeared, mixing reduced hard growth's 7.443-nat excess over freezing to 0.658 nats. Frozen routing remains the deployment reference. It had the lowest transient loss, tied on the control, and used substantially less compute. The evidence here covers one representable interaction and one pulse duration.

## What changed

An opened split keeps its parent's five offset weights. On the next visit, the parent and the routed child each receive half of the predictive weight. Thereafter a local update adds the difference in their realized log probabilities to the child-versus-parent log odds. Both experts keep learning on every local visit, including when the gate gives one almost no weight. If a child later splits, its own mixed forecast competes at the ancestor. This changes the probabilities served to callers. The hard tree still chooses the feature, opening time and inherited child state. [Implementation](reversible.py) · [Original split rule](../../continuation_20261120/application/shared_offset/branch.py)

The pre-scoring protocol fixed 40 fresh seeds, 256 warm-up visits, 2,400 scored visits and one candidate bit. In the lasting and transient conditions, the bit moved risk from 0.5 to 0.269 or 0.731. After visit 512, transient risk returned to 0.5. Control risk stayed at 0.5. Frozen routing copied the hard tree at warm-up and continued learning its calibration. The fixed incoming base scored ln 2 ≈ 0.693147 nats per visit on every stream. [Protocol](PROTOCOL.md) · [Scorer](study.py)

## Full-period loss

The first three columns give mean natural log loss per scored visit. Differences give **mean cumulative nats over 2,400 visits**, with approximate paired 95% intervals across seeds. Negative values favor the first named arm.

| Stream | Hard | Frozen | Reversible | Hard − frozen | Reversible − hard | Reversible − frozen |
|---|---:|---:|---:|---:|---:|---:|
| Lasting | 0.597769 | 0.693147 | 0.598058 | −228.907 [−236.822, −220.992] | +0.693 [+0.693, +0.693] | −228.214 [−236.129, −220.299] |
| Transient | 0.696248 | 0.693147 | 0.693421 | +7.443 [+6.847, +8.038] | −6.785 [−7.338, −6.232] | +0.658 [+0.611, +0.705] |
| No change | 0.693147 | 0.693147 | 0.693147 | 0 [0, 0] | 0 [0, 0] | 0 [0, 0] |

All warm-ups finished with one leaf. Hard and reversible growth chose identical splits on every stream. Lasting interactions triggered 40/40 promotions, with a median delay of 324 visits (range 84–618). Transient interactions triggered 38/40, all before removal, with a median delay of 308.5 visits among detections (84–479). Neither growing arm split on any of the 40 controls. Each delay includes the triggering label. The next forecast uses the new gate. [All seed-level losses, events and paired intervals](results.json)

## What happened after signal removal

| Scored visits | Hard − frozen, total nats | Reversible − hard | Reversible − frozen |
|---|---:|---:|---:|
| First 512, lasting and transient | −18.449 | +0.647 | −17.802 |
| Remaining 1,888, lasting | −210.458 | +0.047 | −210.412 |
| Remaining 1,888, transient | +25.891 | −7.431 | +18.460 |
| No change, either window | 0 | 0 | 0 |

At visit 512 the 38 open gates all favored the child, with mean child weight 0.9891. In the lasting condition the mean child weight reached 1.0000 to four decimal places at both 1,024 and 2,400 (40 gates). In the transient condition it fell to 0.0594 at 1,024 and 0.00049 at 2,400 (38 gates). All 38 first returned to at least half weight on the parent within the recovery period, after a median 235 visits (range 22–491, zero censored). Those delays help explain why the reversible model still spent 18.460 nats more than frozen routing during recovery alone.

![Cumulative loss relative to frozen routing. Both growing arms follow nearly identical lasting gains. After the transient signal ends, hard growth rises to a 7.443-nat loss and reversible growth settles near a 0.658-nat loss.](loss_paths.png)

The curves show mean paired cumulative loss at every prefix, reconstructed from Bernoulli counts after scoring. The audit independently recovered every split time and all 120 streams' window losses, with a maximum absolute discrepancy of 9.05 × 10⁻¹¹ nats. It also checked checkpoint weights, recovery delays and seed-paired intervals. [Independent reconstruction](verify_results.py) · [Verification receipt](verification.json) · [Figure source](plot_paths.py)

## Guarantee and scope

From a gate's first subsequent visit, its cumulative loss on **every prefix** is at most ln 2 above the better of its continuously adapting parent and its recursively mixed branch. The product of the issued outcome probabilities equals the half-weighted sum of the two experts' joint probabilities. For a fixed pruning of the realized hard tree, apply the identity recursively to each decision the pruning exposes. The allowance is at most one ln 2 per exposed promotion with a subsequent visit. A suffix that starts at child or parent weight w pays up to −ln w against that component. The high child weight at the start of recovery therefore matters. A comparator that switches experts whenever the regime changes needs a different guarantee. [Proof, including descendants and a suffix counterexample](theory.md)

The single candidate is constant within a child once selected, so the stochastic experiment can open only the root. Under its realized unsplit warm-ups the local gate and an equal-prior whole-stream mixture of hard and frozen forecasts have the same likelihood. The experiment therefore cannot establish an advantage over that global mixture. A separate two-candidate fixture verifies the recursive likelihood against all three possible fixed prunings, through a descendant promotion at row 115. Another test starts from a fitted tree and checks gates attached only to later promotions. [Deterministic tests](test_reversible.py)

## Work and retained state

Hard and reversible growth each updated one candidate side on **all 2,400** scored visits, including after promotion. Frozen routing did zero post-warm-up searches. Each hard or frozen arm used 2,400 calibrator forecast/update pairs. Reversible growth averaged 4,468.5 pairs on lasting streams, 4,379.2 on transient streams and 2,400 on controls. Both growing arms averaged 1.862, 1.825 and 1.000 routing leaves at forecast time in those conditions, respectively. Each finished with two leaves if a split opened. Frozen routing stayed at one leaf.

With one candidate, each leaf carries 400 B of NumPy array data. The frozen copy still holds its inactive search arrays. A gate adds 40 B for five float64 weights and 8 B of numeric log-odds payload. Including the tree's 8 B candidate index, an opened reversible model holds 856 B of counted numeric state, versus 808 B for hard growth and 408 B for the frozen copy in these runs. Python objects, routing metadata and temporaries add memory. Predictive reversion leaves both children allocated.

| Median forecast + update wall time, μs/visit | Hard | Frozen | Reversible |
|---|---:|---:|---:|
| Lasting | 16.88 | 7.26 | 24.35 |
| Transient | 16.72 | 7.18 | 24.64 |
| No change | 21.12 | 7.35 | 22.29 |

Timings use six arm-order permutations on seed 53200, with pre-generated inputs and fresh warm-state copies. This is a single-host microbenchmark. The unbranched control spends more time evaluating eligible split evidence than either child with its now-constant bit. Deeper models incur additional parent work along the route. Multiple candidates, changing base forecasts and repeated real changes can produce different trade-offs. [Timing method](benchmark_cost.py) · [Raw runs, CPU times, environment and counted bytes](cost_timing.json)

## Reproduce and reuse

Run from the project root with its NumPy-enabled Python environment.

```sh
work=research/growth_coordination_20261120/reversible
.venv/bin/python -B "$work/test_reversible.py" -v
.venv/bin/python -B "$work/study.py"
.venv/bin/python -B "$work/verify_results.py"
.venv/bin/python -B "$work/plot_paths.py"
.venv/bin/python -B "$work/benchmark_cost.py"
```

`ReversibleGrowth(feature_count)` starts with one leaf. To evaluate only new promotions after an existing deployment cut, use `model = ReversibleGrowth.at_deployment(hard_tree)`. That constructor clones the tree and leaves its historical splits in service. For each row call `probability, visit = model.forecast(base, bits)`, score the forecast, and then call `model.update(base, bits, y, visit)` with the same pre-update base and bits.
