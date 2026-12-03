# Rare-source hierarchy continuation

Status: all three continuation modules passed strict compilation and actual-type/axiom audit and are frozen. Pareto and PriceLimits passed independent source review; Mixtures review is pending. See the dedicated mapping JSON files and immutable receipts for scope. Prior RareSourceFamily, RareSourcePartitions and RareSourceAsymptotics modules remain frozen.

## Exact deterministic Pareto proposition

`RareSourcePareto.lean` defines the actual minimum over the finite type of all complete four-state hierarchies. Each level is a real partition into the specified number of nonempty cells. The maximum initially includes all four levels; endpoint uniqueness and positive total risk prove that this is the original two-/three-level objective.

The source-derived asymptotic limits imply strict cost ordering. The two flat minima follow from the exhaustive actual partition table. A three-cell rare-pair merger can coarsen only to cut indices 0, 3, or 4, whose costs are t, q+r, and t. Every other three-cell merge costs at least a. Thus every hierarchy dominates one of (1, alpha) or (beta, 1); both are constructed using complete_from_middle. The finite minimum is min(alpha,beta).

Target full source claim: `phase4/publication/finite/manuscript/main.tex`, `prop:pareto`. Intermediate cost-order hypotheses are eliminated in eventual_exact_pareto.

## Leading deterministic total-risk limit

`RareSourcePriceLimits.lean` normalizes the near cost by w sqrt(L), the rare cost by w, and the one-anchor cost by w L. The positive baseline remains in every risk and is removed only asymptotically using the proved B0=o(w). Both alpha/sqrt(L) and beta/sqrt(L) tend to 1/(2 sqrt(log 2)); the actual finite minimum has that limit and is unbounded.

Target is the deterministic **total-risk component** of `thm:main`, not the whole theorem. The excess-loss analogue and both stochastic conclusions are separate obligations.

## Mixture hierarchy value

`RareSourceMixtures.lean` quantifies over all probability distributions on the finite actual hierarchy type, allowing zero probabilities. The objective is the maximum of expected normalized risks. The supporting line with positive normal (alpha-1,beta-1) gives a lower bound for every mixture. A distribution on two explicitly attained frontier hierarchies reaches it. This proves the exact infimum without replacing the feasible set by an assumed two-point model. Its leading coefficient is 1/(4 sqrt(log 2)).

Target full source claim: `prop:randomized`, conditional on checked Pareto and price-limit dependencies.

## Remaining original obligations

- `lem:stoch-lower`: construct the probability law of independent random function tables for every channel and every stochastic coarsening; recover the original joint law; prove conditioning/refinement risk comparisons; complete every at-most-two/at-most-three nested pair into a true complete hierarchy. A premise asserting a distribution of dominating hierarchies is not sufficient.
- `prop:stoch-upper`: construct the exact three-output channel with theta=1/2, calculate both actual output conditional entropies, prove their leading limits. Public randomization is not available to the predictor.
- Excess-loss versions require their own ratio treatment, especially the zero singleton distortion endpoint.
- `sharp_source_mass.tex`, `cor:sharp-mass-order`: needs an actual stochastic lower bound together with the already checked universal source-mass upper bound; deterministic growth alone does not close the stated paired deterministic/stochastic corollary.
