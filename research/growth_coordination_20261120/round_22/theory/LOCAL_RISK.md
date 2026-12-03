# What the split adds on a shared review

Write I for the incumbent, P for the best historically fitted constant offset in the affected leaf, and T for the fitted children. “Best” describes the frozen four-release training sample. The population-optimal constant and the best future forecaster can each differ from P. Comparisons below use original issue-time probabilities and the same target rows. Positive deployment gain means **unguarded loss minus guarded loss**. [Registered policy](../BRIEF.md) · [Implementation](../prototype/gate_head.py)

## Which decision can change?

Let L be total Bernoulli A log loss. Write x=L(I)−L(P), y=L(P)−L(T), and s=L(I)−L(T). Expanding and cancelling gives **s=x+y** for every outcome sequence, including a release with no observed A. This holds regardless of model correctness, serial dependence, or selection of the review. It also holds on a later panel if all three forecasts are evaluated there. The equality survives summing matched triples across different histories with the same weights within each triple. Using different samples, weights or forecast versions in the three contrasts can break it. Pooling matched triples alone cannot identify the subsequent deployment effect. The shared lift assigns each state probability p(A)q(B|A). Its B factor cancels in full-pair log-score ratios. An unobserved A provides zero evidence to this A-only review even if another outcome exists.

Let a=ln 20 and b=ln 10. Both policies close at the first whole-model boundary ±a or the fourth consumed release. The following table exhausts authoritative closures with common prior history.

| Condition at close | Unguarded | Guarded | Consequence |
|---|---|---|---|
| s≥a and y≥b | T | T | Both whole and incremental thresholds are met. |
| s≥a, y<b and x≥a | T | P | The parent also clears its hurdle. If y≤0, this row is forced at an upper close. |
| s≥a, y<b and x<a | T | I | Necessarily 0<y<b and ln 2 < x < a. Two positive gains can clear the whole hurdle together. |
| s<a and x≥a | P | P | y<0. At a lower close s≤−a implies y≤−2a. |
| s<a and x<a | I | I | This includes a fourth uninformative release when no earlier boundary was hit and neither whole nor fallback qualifies. |

For P=I on consumed forecasts, x=0 and y=s, so dispositions coincide. For T=P on these rows, y=0, so the guarded rule never selects T. An upper close then installs P under the guard and T under the reference. Even identical functions on the entire input domain can leave different topologies, capacity and future nominees. Equality on consumed rows alone says still less about unseen children. Every row above concerns a decision. An administrative stop before four stages without a boundary authorizes none. A qualifying terminal drain has no subsequent service.

## Exact risk on the next target panel

At hour i let zᵢ=logit(mᵢ), let bᵤ be the offset selected by function U for this row, and let h(z)=log(1+exp z). For a realized busy bit Aᵢ,

    gᵢ(U,V) = Aᵢ(bᵤ−bᵥ) − [h(zᵢ+bᵤ)−h(zᵢ+bᵥ)].

This follows by subtracting two Bernoulli log probabilities. Under a specified future conditional busy probability rᵢ, replace Aᵢ with rᵢ to obtain expected gain. Equivalently it equals KL(Ber(rᵢ)||Ber(pᵥ)) − KL(Ber(rᵢ)||Ber(pᵤ)). For unequal offsets the expected gain is positive precisely when

    (bᵤ−bᵥ) [rᵢ − {h(zᵢ+bᵤ)−h(zᵢ+bᵥ)}/(bᵤ−bᵥ)] > 0.

Since h′ is increasing and equals sigmoid, the critical rate lies strictly between the two forecast probabilities. A larger upward correction helps only above this rate. On unaffected leaves every term vanishes. Sum over the chosen future sample, keeping busy and quiet terms and the denominator. The same conditional expectation holds with dependent outcomes given correct marginal means. The fixed-design count probabilities below assume conditionally independent outcomes. A sequential conditional likelihood may also factorize under dependence if each factor conditions on all relevant earlier outcomes.

At a common upper close where the guard diverts T to P, its fresh realized benefit is L(T)−L(P)=−g(T,P) *on that future panel*. If it diverts to I, the benefit is −g(T,I) there. For the other closure rows the two chosen functions agree. Write Rᵤ for the conditional expected loss on the common future panel and D for the shared closing history. The expected one-panel improvement is

    E[1{T→P}(R_T(D)−R_P(D)) + 1{T→I}(R_T(D)−R_I(D))].

This expression allows a future conditional law to vary with D. If two policies already have different calendars, incumbents, proposals or stopping times, their actual issued losses must be paired by original target hour. The simple diversion indicators then do not identify their deployment difference. A parent can improve on I with zero incremental evidence for T. First-service T−P and multi-issue deployment gains answer different questions. [Constructed deployment reversal](PATHS.md)

## Why two counts suffice despite a changing base

In the affected leaf the candidate coefficients are frozen, with T choosing one of two offsets. For child j let Kⱼ be the number of busy A readings in the consumed evidence. For each U accumulate Cᵤ=Σᵢ[h(zᵢ+bᵤⱼ)−h(zᵢ)] over its exposed rows. The joint log score of U relative to zero offset on the leaf is bᵤ₋K₋+bᵤ₊K₊−Cᵤ. All rows outside that leaf cancel in differences. Thus with given frozen issue inputs and exposure, the two counts plus predictable normalizers determine all three scores even with heterogeneous mᵢ. Arbitrary averaging of the bases within a child can change Cᵤ and the decision. For an interim boundary one needs the counts at each look.

For fixed exogenous exposures and independent Bernoulli outcomes of known rates, each child's count distribution has generating polynomial ∏ᵢ[(1−rᵢ)+rᵢt]. Convolve its coefficients into the open-review counts at each stage, move the mass at each boundary to its paired dispositions and propagate only survivors. This is a finite sum over all binary histories. The checker verifies probability conservation and compares the compressed two-count score and distribution with every outcome on a heterogeneous six-row fixture. For an adaptive design the normalizers can depend on history, requiring a larger state or conditioning on allowable transitions. Conditioning away informative exposure can invalidate the probability calculation.

The same reduction gives a deterministic admission-capacity check. With nⱼ exposed rows in child j, test the two inequalities over integers 0≤Kⱼ≤nⱼ at each eligible look, respecting earlier closures. The maximum of a *single* pairwise gain is Σᵢmax over the two bits of log[pᵤ(bit)/pᵥ(bit)]. Bounding both maxima separately can declare an impossible review promising. For example use native m=.363423, I=−1.5, P=+1.5 and T=(−.5,+1.5). Historical child counts 2/8 and 110/120 produce the stated grid fits. Only four low-child readings arrive together, followed by three empty releases. The whole threshold requires all four busy and the incremental threshold requires all four quiet. Their maxima are 3.2903 and 3.8881 nats. A simultaneous structural qualification has probability zero under every law.

## How much evidence a small child can supply

For a fixed open review, compare two simple data laws, true T and true P, on the same exogenous four-panel design with independent A outcomes. If a rule promotes T with probabilities π under T and α under P, then kl(π,α) ≤ K, where K is the sum of row-wise KL(T||P) across all scheduled known rows. To prove it, group the full four-panel likelihoods by the binary event of promotion. The log-sum inequality bounds the two grouped terms by the full joint KL, which adds across independent rows. Stopping or discarding some readings cannot improve this upper bound. The same argument on the stopped experiment charges the expected sum under T of the conditional panel KLs for predictable consumed stages.

The guard gives α≤.1 under the correctly specified parent likelihood. If it also has power π≥.8, the information must reach kl(.8,.1)=1.362738 nats, since binary KL increases with π and decreases with α in this region. A logistic row whose offsets differ by δ contributes at most δ²/8. This follows by Taylor expansion of h at T's logit, evaluating at P's logit and using h″≤1/4. At |δ|≤.25 this requires at least **175 differing exposed readings** for 80% power. A review can show ample improvement over an obsolete incumbent with too little information to distinguish the children from the parent.

For the design below, choose I=−1, P=0 and T=(0,.25). Four looks contain only 96 differing rows. Their exact total KL is .693386 nats, implying π≤.577586 for any rule of size at most .1 against P. The actual matched rule promotes the true T with probability **.00003946** on this review. The ceiling allows any test on the four releases; the much lower realized power includes the early whole-model close. These are conditional fixed-design statements. [Assumptions for the likelihood bound](EVIDENCE.md)

## Finite examples at native base probabilities

Each panel has eight hours in each of the eight native (V,H,X) cells. Six per cell expose A to the learner. The service scores below cover a fresh independent panel of all 64 hours of the same fixed design. An independently assessed sample of two hours per cell has one quarter of the expected total gain. The law offsets and predictions use the registered grid. The table conditions on each stated frozen review. These probabilities describe neither how often it is nominated nor the registered seed realizations. Counts and empirical gates on the actual release tape belong to the separate original-ledger assessment.

| Confirmation / service truth | I, P and child offsets | U chooses T | G chooses T | T diverted to P / to I | Expected service gain U minus G, nats/64 |
|---|---|---:|---:|---:|---:|
| Common +1 persists | 0, +1, (+.5,+1.5) | .959951 | .014634 | .935181 / .010136 | **+1.300384** |
| Persistent −1/+1 subgroup | 0, 0, (−1,+1) | .993195 | .993195 | 0 / 0 | **0** |
| 0/+1.5 subgroup, incumbent at 0 | 0, +.5, (0,+1.5) | .993801 | .690410 | .155029 / .148362 | **−1.514626** |
| Same subgroup, incumbent already at +1 | +1, +.5, (0,+1.5) | .967949 | .839804 | .040260 / .087885 | **−.512106** |
| Same evidence as third row, stationary service | 0, +.5, (0,+1.5) | .993801 | .690410 | .155029 / .148362 | **+2.037202** |

The population-optimal constant on the grid is +1 under common shift, zero under the symmetric subgroup, and +.5 under the final asymmetric subgroup on this cube. In the first row U often recognizes real improvement on I yet adopts an unnecessarily asymmetric fit. In the third row the correctly specified T costs the guard 1.51 future nats on average. Switching only the service law reverses the value of the same recorded decisions. The proof that U and G close on the same evidence applies to all rows. Allowing the losing young split more time changes the comparison and the cost of waiting. [Finite calculator](check_local_risk.py) · [Patient rule and service costs](PATIENCE.md)
