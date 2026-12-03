# Reading a partially settled trial

The registered difference is the sum of hourly natural log loss of the **issued local bank minus the issued fixed bank**. A negative value favors the local bank. Both arms use missing lag throughout training and issuance. The November 2025 commissioning precedes the first scored month by thirteen months. The contrast includes the predictive consequences of any post-commissioning promotions learned from settled history before the panel was issued. [Registration](../trial/PROTOCOL.md) · [Public model](../model/API.md)

### An exact check using calendar counts

Within one issued month, an hour’s public features depend only on its local hour and whether it falls on a weekday, Saturday or Sunday. All six probabilities must repeat for each such class, yielding at most 72 distinct forecast vectors. For one class, let its sealed probabilities be $p_L,p_F$. Define $a=\log(p_F/p_L)$ and $b=\log[(1-p_F)/(1-p_L)]$. If the class has $n$ settled rows with $k$ positive labels, its exact contribution is $ka+(n-k)b$. Adding the class contributions must give the same result as scoring every joined hour. One genuinely nonconstant within-class forecast, or disagreement with the joined row loss beyond rounding, falsifies this check. The 72 classes are a compression of the forecast panel. Statistical independence between hours or classes would require an additional assumption. [Original feature functions](../../../continuation_20261120/application/features.py)

### What one or two settlements establish

For each sealed but unsettled class, its possible loss difference lies between $n\min(a,b)$ and $n\max(a,b)$. Each endpoint is attainable as a binary label assignment absent further information about future counts. Add these bounds to the exact differences from first-version settled months. This gives the range compatible with the currently issued panels. A range with one endpoint below zero and the other above zero leaves either model able to win, even if both settled months favor the same arm.

An unissued panel has unknown probabilities. Under the registered model, local and fixed are both convex mixtures of probabilities with the same incoming log odds and offsets in [−2,2]. For either binary outcome the log likelihood changes by at most one nat per unit of log odds. Thus each future issued row contributes at most four nats in absolute value. Widen the range by that allowance for each as-yet-unissued eligible hour when bounding the planned three-month total. A permanently missed issue leaves a coverage shortfall. A sign determined even under this bound would concern these particular months and the registered calendar. The exact settled total concerns the hours already joined to their sealed forecasts.

### Delayed-feedback falsification

Consider two repeated inputs in a batch. Two components predict 0.2 and 0.8 with equal issue-time weights. Suppose both labels subsequently equal one. The published marginal mixture predicts 0.5 twice. Its two losses sum to $2\log 2$, exceeding the better component’s loss by $2\log(1.6)=0.9400$ nats. This exceeds the one-bit allowance for a mixture that updates between the two labels. Multiplying the probabilities within each component and then averaging gives batch likelihood $0.34$. Multiplying the two issued marginal probabilities gives $0.25$. These different scoring rules explain the discrepancy. This is an algebraic counterexample. It uses no trial forecasts or target outcomes.

January’s issue cutoff is November 2026, so December’s labels cannot influence January’s panel. February may incorporate the December archive if available at issue. Within each sealed panel the predictors see no target-month labels. Settlement replay trains the later state. Only the original sealed probabilities enter the trial loss. [Issue and settlement rules](../trial/PROTOCOL.md)

### December issuance check

The sealed December 2026 file contains 744 hourly rows with exactly 72 different six-arm forecast vectors. Every repeated calendar class matched on all six probabilities. Local and fixed differ on 186 rows, the six hours beginning at 00:00 through 05:00 each day in New York. Any December difference in their cumulative losses must come from those hours. The largest absolute difference in forecast probability is 0.174143. Local and global agree throughout the month. [Sealed panel](../trial/state/issues/2026-12.json)

Summing the rowwise minima and maxima above gives December's compatible local-minus-fixed range of **−23.53794 to +1.57891 cumulative nats**. Either sign is possible. The end values follow solely from the issued probabilities. No target labels entered this check. Panel file SHA-256 is `7dbcecbce66569b56866336feda0fe832db042d36865434ea87c7540d2fc0b5a`. [Seal receipt](../trial/state/issues/2026-12.json.receipt.json)
