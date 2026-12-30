# Construction and exclusion certificate

[Results](README.md) · [Protocol](PROTOCOL.md) · [Search code](bound.py)

Let $K_*$ be the smallest number of persistent states giving a strict saving against unrestricted One after paying the second-port fee. The comparison fixes a fair prior, the 64-request horizon and the [#47 law](../43-synthetic/PROTOCOL.md). For deterministic stationary tables with likelihood-event updates the certified interval is $8\le K_*\le17$. With arbitrary deterministic raw own-audit updates it is $6\le K_*\le17$. Both include the initial state. The prediction may be any function of the state and currently read signs into $[-1,1]$. Each table has a fixed initial state, no private randomness and no clock.

## From visits to predictions

Given the state, fresh X and Z have no information about the world. Given also the selected signs, the conditional mean of Y is

$$
(3/4)\,[pX+(1-p)Z],
$$

omitting any unread term. Here $p$ is the probability of world I. For a stationary fit choose a request uniformly from the deployment and condition on reaching the state on that request. If the two worlds have expected visit counts $a,b$, then $p=a/(a+b)$ by the fair prior. In particular, two visits at different times cannot use different fitted coefficients in the same state.

The conditional mean minimizes squared error, since an offset adds its square in expectation. The update depends on the state and audit alone. Even if a controller uses its own deterministic prediction during the update, the same transition can be written directly as a function of the state and audit. Thus the prediction can be optimized holding all edges fixed. With $A$ the selected subset of signs, the minimum paid cost weighted by $a+b$ is

$$
R_A(a,b)=(a+b)(1+c\mathbf{1}_{A=B})
 -\frac{9}{16}\frac{a^2\mathbf{1}_{X\in A}+b^2\mathbf{1}_{Z\in A}}{a+b}.
$$

Here $B$ means both and $c=5/32$. The formula subtracts the second moment of the prediction from the unit second moment of Y. The cross term vanishes by independent fair signs. Define the zero-mass contribution as zero. When $a,b$ count conditional visits in I and S, sum over states and divide by two for the prior average. Installation adds 1/2 once.

With one input the probability of matching Y is 7/8 when reading the source and 1/2 otherwise. With both inputs they agree half the time, and a disagreement favors the source with probability 7/8. These give the following pairs of weights, each divided by 16.

| Action | Event order | (I,S) weights |
|---|---|---|
| X | match, mismatch | (14,8), (2,8) |
| Z | match, mismatch | (8,14), (8,2) |
| B | agreement, Y matches X, Y matches Z | (8,8), (7,1), (1,7) |

[machines.py](machines.py) uses this table to propagate visit counts with common denominator $16^{64}$. Its shifts are exact because before step $t$ at least $64-t+1$ factors of 16 remain. The [seal](seal.json) covers each parameter tuple, every state's read set, ordered successor indices and two integer coefficient numerators with a common denominator. Each record is compact JSON plus LF in generator order. Source digests bind the protocol and generation code. There are 111,534 allocated rows across all designs.

[replay.py](replay.py) checks the seal and independently enumerates the eight triples in each world. They weigh 7/32 on a source match and 1/32 otherwise. It masks skipped inputs, groups the observable events, propagates integer masses forward and evaluates the actual squared residuals with rational arithmetic. Conditional masses sum to one at every step. Fitted coefficients agree with the pooled visits. World-specific expectations are paired by linearity on the common law. A separate backward calculation for the 17-state witness reconstructs each successor from the level rule and each raw triple. It gives exactly the same rational bill in each world and as the forward average.

### Fixed table precision

The sealed calculations use exact coefficients. The following analytic bound quantifies the role of precision. The 17-state witness has 14 single-read and three double-read states. There are $14\cdot2+3\cdot4=40$ possible state and input combinations for prediction. Round each final output to the nearest multiple of 1/128. It fits in a signed byte since the output magnitude is at most 3/4. The update is unchanged, so the distribution of visits is unchanged. The conditional-mean argument for a uniformly chosen request bounds the total extra loss by

$$
64(1/256)^2=1/1024 < 0.0019898399.
$$

This still leaves more than 0.001013 for other costs. With fixed decoding, the outputs require 320 bits, the three-way read choices 34 bits and the 37 successors $37\cdot5=185$ bits. This direct layout uses 539 static bits plus five mutable bits. Decoding logic and the inputs being processed are outside that count. This rounding guarantee is a consequence of the proved margin, separate from the sealed exact-cost ranking.

## Ruling out smaller graphs

If no state reads X alone, in I every action either pays the second-read fee or reads Z alone. The latter incurs minimum error 1, exceeding the noise floor of 7/16 by more than the fee. In S even an informed learner pays at least the noise floor. The installed average is at least $28+32c+1/2=33.5$. The argument reflects for a missing Z state. Without a B state the learner can be simulated by One and still pays 1/2. Thus a winner requires all three actions, ruling out one and two states directly.

### Unrestricted continuation bound

Let $V_n(p)$ be the optimal operating cost with $n$ requests left and unrestricted memory. Every fixed complete policy has cost affine in the prior. The set of all such maps from observable histories to actions and predictions is the same for every prior. Taking the infimum makes $V_n$ concave. This includes policies designed for any particular prior.

For an event with weight pair $(l,r)$ in the table, define $a=pl$ and $b=(1-p)r$. Its probability is $(a+b)/16$ and its posterior is $a/(a+b)$. Starting with zero for $n=0$, the Bellman step minimizes over actions the sum of $R_A(p,1-p)$ and these probability-weighted continuation costs. The selected signs have already been integrated out in the risk. A raw event within a grouped event has the same posterior, so the unrestricted optimum is the same under either event alphabet.

[bound.py](bound.py) computes lower values on the 4,097 points $j/4096$. Linear interpolation between exact endpoints underestimates a concave function. Lowering either endpoint preserves that inequality. Applying the Bellman step using these chords and rounding each risk and each grid value down in units of $2^{-48}$ preserves the lower bound by induction. The grid itself need not be concave. Reflection about 1/2 exchanges X with Z. In the code, `interpolate(row,a,b)` gives the interpolated integer value times $a+b$ using quotient and remainder, without floating point. The installed grid bound from the fair prior is about 30.478862, below the unrestricted two-port optimum of 30.479394.

### Granting more information at an unfinished edge

Start from a partial graph with known reads at all discovered states. Follow assigned transitions, recording visits until a trajectory takes its first unspecified edge or reaches a common depth cutoff. Pool the visits up to that time by state and world and apply $R_A$ to the pooled counts. This minimizes the prefix error over **all** stationary predictions, even if those predictions would be poor on later visits.

On leaving by an unfinished edge, grant an unrestricted planner the belief conditional on the time, departure state, observed event and survival to that edge. Apply the continuation lower bound for the remaining time. At a depth cutoff, group surviving trajectories by current state and grant the corresponding posterior and remaining horizon. This is admissible because the planner can imitate any completion from its assigned successor, and a stationary controller carries no other past information. In the raw version, events with identical likelihood pairs have the same posterior conditional on reaching a given state at a given time. Their unrestricted continuation costs can be added before interpolation by homogeneity.

The stopped prefix and the continuation partition costs on every path. Each component was bounded below. Consequently the sum plus installation bounds **every completion** from below. Conditional mass for each world starts at $32^{64}$ and is divided exactly by 32 at each step. The pruning comparison divides the combined integer bound by $2\cdot32^{64}\cdot2^{48}$ and includes installation. Code uses the equivalent integer ceiling of the target. Bounds can be checked at depths 4, 8, 16, 32 and 64 or when all live mass has exited. Any successful cut suffices. With unfinished edges, the search normally branches by depth 16. With no such exits it can continue to 64.

### Coverage of the search

Start with each possible read at the initial state. Branch on a still unspecified group of outgoing events. Priority is accumulated exiting mass times remaining horizon, used only for ordering. A successor can be any discovered state or a new one within the budget. Assign consecutive labels to new states in discovery order and branch on every read assignment to them. Any underlying graph admits such a labeling along the search. States unreachable from the initial state need no label. Reject a branch that cannot fit the missing action types.

For a raw update, a single has four observable tuples and B has eight. Group equal pairs of world probabilities and enumerate **multisets** of destinations, allowing different successors within a group. Permuting the destinations within that group preserves both world transition matrices. The immediate expected error is unchanged and future observations are fresh given the world. Sorting this multiset and naming new states consecutively therefore retains a representative of every attainable cost. This is more permissive than merging all agreements under B.

Every excluded budget in [exclusions.txt](exclusions.txt) finished the full tree after these cuts. The weakest certified installed bound for seven grouped states was at least 30.545113193387. For five raw states it was at least 30.545152633326. Both exceed even the upper end of the benchmark interval. The eight-state grouped run stopped at its node cap. No inference uses its partial cuts. The grid search for witnesses and the graph exclusions play different roles.

## Checks and earlier results

- [check.py](check.py) reconstructs both unrestricted benchmarks on exact rational odds with no interpolation. Rounding risk and continuation down separately at scale $2^{88}$ costs less than $128/2^{88}$ in either root value. Both intervals lie inside the published values plus or minus $10^{-12}$. The controller ranking uses exact fractions and the strict comparisons allow for that benchmark uncertainty.
- With exactly three states and all actions present, label the states by their actions. There are three starts and seven outgoing likelihood-event edges with three destinations each. Directly minimizing over prediction functions for all $3\cdot3^7=6561$ graphs, without pruning or interpolation, gives a minimum of 37.163679060019 in this subclass.
- The separate [public arithmetic example](PROTOCOL.md#public-starting-points) has $D=2(1-2^{-64})$ expected double reads because each prior agreement halves the probability of remaining in the initial state. The chosen source is correct with probability 7/8. The bill is $(23/32+5/32)D+(583/1024)(64-D)+1/2=19225/512-313/2^{73}$. An isolated arithmetic check and local raw replay agreed exactly on both quantities.
- Berg, Ordentlich and Shayevitz, [§II, Theorem 1](https://arxiv.org/pdf/2005.07445#page=2), bound an asymptotic error exponent for deterministic machines under two fixed Bernoulli laws. The observations here depend on the chosen read and every prediction contributes to a finite bill. Their exponent does not give a state threshold here.
- Meuleau, Kim, Kaelbling and Cassandra, [pp. 421–422](https://arxiv.org/pdf/1301.6720#page=5), use branch and bound on partial policy graphs with a cross-product decision process. Our bound keeps the assigned prefix, pools predictions by state and grants an unrestricted belief planner only on exit. The resulting intervals concern this observation law and these prices.
