# Averaging over equally valued directional shifts

For a month with budget $K$, let $b_h=\max_d q_{hd}$. Use the $K$th largest $b_h$ as the cutoff. All hours above it receive a shift. If $r$ shifts remain for $n$ cutoff hours, choose a uniformly random $r$-subset. At each chosen hour, sample uniformly from the directions attaining $b_h$. Thus a maximizing direction in hour $h$ has inclusion probability $w_{hd}=s_h/m_h$, where $s_h$ is 1 above cutoff, $r/n$ at cutoff and 0 below it, and $m_h$ is the number of maximizing directions. Other directions have zero inclusion. Each realized schedule spends exactly $K$ shifts and attains the same estimated expected hits as the deterministic optimum. With zero budget all weights are zero. [Tie registration](allocation_ties_protocol.md) · [Allocation theorem](allocation_theory.md)

The order of the two random choices matters. In a four-hour example with two shifts, one hour is compulsory and exactly one of three cutoff hours is selected. Two cutoff hours have two maximizing directions and one has a unique maximizing direction. The schedule using the unique direction has probability 1/3. Each of the four schedules using a direction tied with its opposite has probability 1/6. Giving every maximizing schedule probability 1/5 would overweight the hours with two qualifying directions.

## Paired expected coverage and attainable hits

For a completed panel $y$, expected covered events under this randomization are $\sum_i w_i y_i$. The expectation averages schedule choices conditional on the panel. For two policies define $c_i=w_i^A-w_i^B$ and $D_{obs}=\sum_{i\,\mathrm{known}} c_i y_i$. With unrestricted missing binary labels, the **sharp expected A-minus-B coverage bounds** are

$$
\left[D_{obs}+\sum_{i\,\mathrm{missing}}\min(c_i,0),\quad
      D_{obs}+\sum_{i\,\mathrm{missing}}\max(c_i,0)\right].
$$

This cancels the shared selection mass even when a direction is selected with a fractional probability. Assigning each missing label by its coefficient sign attains each endpoint, with one common label per direction-hour for both arms. Coupling the two arms' random choices cannot change their expected difference.

A different question asks for the smallest or largest number of hits realized by **any** model-optimal schedule under an arbitrary completion. For the minimum, give missing directions label zero, take the lower label among maximizing directions within each compulsory hour, and add the $r$ smallest such values in the cutoff group. For the maximum, give missing directions label one, take the larger admissible label in each compulsory hour, and add the $r$ largest such values from the cutoff. These endpoints are attained by a schedule and a completion. Selecting that schedule would require access to outcomes. Months have disjoint targets and separate budgets, so their endpoints add across months. Comparing two arms on common labels uses the paired formula above.

The adapter computes weights from the issued binary64 probabilities before reading settlement masks or outcomes. Integer numerators with a common denominator $2n$ represent each month's inclusion probabilities exactly. Pairwise differences and their sums over months use exact rational arithmetic. Model-predicted hit totals use the issued floating-point probabilities. For the uniform reference, every hour and direction is equally eligible. [Adapter](allocation_ties.py)

A fixture enumerated every admissible schedule on a four-hour grid at budgets 0, 1, 2 and 4. For three probability panels with different hour and direction ties, it grouped the probability-maximizing schedules by their chosen hours, assigned equal probability to each hour set, then equal probability to its direction choices. Direct enumeration agreed with every inclusion weight. Across 281 complete label vectors per budget, it also verified the expected-coverage bounds for every pair and the attainable hit extrema for each model. [Fixture](allocation_ties_fixture.py) · [Finite results](allocation_ties_fixture.json)
