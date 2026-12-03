# Allocator versus the issue-wise menu on the Seattle archives

The positive direction is menu loss minus allocator loss on the original measured A audit hours. The menu compares the Round 26 casewise and subset-common forecasts under the grower's probabilities on every intended hour of the month. All three field windows were previously scored. The field comparison measures the consequences of new issuance rules on those fixed historical observations.

## What the 455 missing hours identify

On both clocks Broadway 2019–20 supplied 2,976 of 4,175 intended audit observations, comprising 2,910 quiet and 66 busy. When the underlying grower had an active global correction, September–November 2020 supplied 455 missing audit hours and December 2020 supplied 96 measured quiet hours. The other 744 unmeasured audit hours had a neutral grower. Earlier, assigning busy to a particular set of nine of those 455 hours could reverse both clocks' *uniform-minus-casewise* contrast. The present comparison assigns new coefficients to those same unknown labels. [Earlier cardinality calculation](../../round_26/checks/missing_cardinality.md) · [Registered field comparison](../evaluation/OUTCOMES_PROTOCOL.md)

For each missing hour take the menu-minus-allocator log-loss gain if quiet and if busy. Starting with the all-quiet completion, the increment for changing that hour to busy is the busy gain minus the quiet gain. With exactly j busy hours, the j smallest increments give the sharp lower gain and the j largest give the sharp upper gain. The original measured subtotal stays fixed. This works for finite archived forecasts without a traffic model or an independence assumption.

## Why a global correction can preserve the A-busy schedule

On an issue with one negative logit offset, the adverse-outcome probabilities are a=q and b=g. Both strictly increase with q. Write t for the common top-K cost threshold and λ for the nonnegative multiplier on its exceedances. Holding those scalars fixed, the adverse probability at the optimum is

    x = max(b, min(a exp(−t), (b+λ)/(1+λ))).

Indeed b is attainable without exceeding cost t whenever b≥a exp(−t). Otherwise, moving above that cost threshold stops at it or where the objective derivative in cost equals −λ, which gives x=(b+λ)/(1+λ). All three arguments are strictly increasing in q. Their pointwise minima and maxima preserve strict order, even as the optimizing branch changes. An upward global offset has the same property after complementing A. Both old menu options also preserve the order of q under a global offset. In exact arithmetic these policies thus have the same A-busy schedule as the bank on that issue with the same tie key, even if their loss differs. The actual assignment receipts can detect reorderings induced by finite precision. Exclusive hit coverage additionally depends on the bank's directional joint conditionals.
