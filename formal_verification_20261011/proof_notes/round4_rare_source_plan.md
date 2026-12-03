# Original rare-source lower-bound continuation

Current source-mass upper bound is frozen and independently source-reviewed. Its theorem does not imply the sharp-order corollary by itself.

## Original targets

1. `F01-main-lem-enumeration`: the actual seven two-cell and six three-cell costs.
2. `F01-main-lem-asymptotics`: all six asymptotics and the vanishing baseline, with the original full-support noise `epsilon=w^2`.
3. `F01-main-prop-pareto`: actual complete-hierarchy lower bound and both attainable vectors.
4. `F01-main-lem-stoch-lower`: actual stochastic kernels, finite independent function-table sampling, conditioning and constructive completion. A mixture-of-hierarchies hypothesis is insufficient.
5. `F01-sharp-source-mass-cor-sharp-mass-order`: both deterministic and stochastic suprema over actual sources, matching the proved upper bound. The sharp leading constant for the family is a stronger distinct target.

## Active draft

`Project.RareSourceFamily` imports the frozen actual KL and partition model, plus binary entropy and asymptotic-equivalence libraries. It defines the exact law, six source costs, binary entropy identity, genuine centroid identity, exact pair costs, baseline and balanced label marginal. It proves candidate normalization/full-support/minimum-mass statements under an explicit sufficient threshold `L>=16`. These are draft proofs awaiting a compiler slot; no new declaration is counted checked.

## Analytic route

The source Taylor remainder can be replaced by the stronger elementary bound

`0 <= h(x) + x log x <= x`, for `0<=x<=1`.

It follows from `h(x)=-x log x + negMulLog(1-x)` and the library inequality `negMulLog(t)<=1-t`. Its mass-scaled form bounds the entire entropy error by the positive-label mass z. Thus no power-series remainder assumption is necessary.

For the original `w=exp(-L)`, `delta=sqrt(log 2/L)`, `epsilon=w^2`, establish explicitly:

- `w -> 0`, `delta -> 0`, `delta*L -> infinity`, `log(delta)/L -> 0`;
- `w/delta -> 0`, and the corresponding exponentially small baseline term;
- near-pair positive-label mass `z=c*w^2+w*delta ~ w*delta`, pair mass `1/2`;
- far-pair mass `z=c*w^2+w*(1-delta) ~ w`;
- one-anchor triple mass `(1+2w)/2`, positive-label mass `c*w^2+w ~ w`;
- `r/(2*w*log 2) -> 1`, `q -> log 2`, `0<=u-q<=w*log 2`;
- `B0/w -> 0`, not merely a distortion-only obstruction.

These estimates yield all strict cost orderings eventually, allowing the actual exhaustive partition comparison and the two Pareto vectors. For the order-only stochastic lower bound, the fully constructed random-table converse plus the deterministic obstruction already suffices up to a constant; the exact source stochastic coefficient additionally needs the explicit three-output channel in main.tex.

## Resource and scope status

No compiler is running for this draft. Root took the released source-mass slot for NeuralGradients; await explicit slot release. Frozen files `FiniteKLDistortion.lean`, `FourStatePartitions.lean`, and `SourceMassHierarchy.lean` are not edited. The original historical manuscript remains read-only.
