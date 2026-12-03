# What a top-K allowance lets the grower allocate

For one issued group of hours, a separate probability per hour buys additional modeled value exactly when the casewise cap fails a marginal-benefit test. Compute the remaining modeled gain per nat of risk, vᵢ, at the casewise forecast on each hour. If K max(vᵢ) ≤ Σvᵢ, casewise is already optimal. If K max(vᵢ) > Σvᵢ, a feasible transfer improves the grower's objective. The direction of the realized or true-law score gain requires more information. [Derivation and numerical edge cases](CONVEX.md)

The protected comparator selects between the existing casewise and subset-common forecasts using the grower's probabilities on all intended hours. This gives it exactly the same risk allowance and valuation input. A larger attainable proxy objective can arise either from stronger concentration on a rare hour or from moving a group of hours together. At the optimal logits, the gain over any feasible comparator is at least the sum of Bernoulli KL divergences from the optimal forecasts to the comparator. A change in the evaluation mask, a conditional-rate error and random outcomes have separate, exactly additive effects on the reported gain. [Risk identities and calibration limits](VALUATION.md)

In a 64-hour calibrated example the allocator gains .003987 nat over the menu at the modeled rates. The same forecasts and the same .6 aggregate event rate can instead produce a loss of .070605 nat at the true rates. Taking only the 63 weak hours for evaluation gives a loss of .020333 nat even when all the conditional modeled rates are correct. [Example and sharp bounds](VALUATION.md) · [Executable calculation](check_valuation.py)

The predictions and three deterministic stress fixtures were fixed before opening Round 27 prices. The primary sign is comparator loss minus allocator loss on the same held A hours. [Pre-price predictions](PREDICTIONS.md) · [Prediction receipt](predictions_lock.json) · [Registered design](../BRIEF.md)

## Reproducing the theory checks

The exact certificate checker enumerates 648 finite tangent problems. The stress checker compares a separate general optimizer with symmetry-reduced solutions and the native allocator. Its stable mode omits wall-clock timing. The valuation checker prices two policies under compatible conditional laws. Each can run directly in the project environment.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_27/theory/check_convex.py
.venv/bin/python -B research/growth_coordination_20261120/round_27/theory/check_stress.py --stable --native
.venv/bin/python -B research/growth_coordination_20261120/round_27/theory/check_valuation.py
```

[64-hour fixtures and costs](STRESS.md) · [Field completion method](FIELD.md)
