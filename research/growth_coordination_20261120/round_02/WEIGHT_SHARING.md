# A prior for shared and independent split decisions

If the preferred weighting scheme varies across deployments, one forecast can stay within **0.6932 cumulative nats** of the better of the local and global schemes on every deployment prefix. This is a contingency model. Its cost includes maintaining the local gates even in deployments where global weighting suffices.

## Prior and online forecast

Start at the deployment cut with the trained partition. Draw one latent child-selection probability $\theta$ from $\{0,\tfrac12,1\}$ with probabilities $(\tfrac14,\tfrac12,\tfrac14)$. At each subsequent promotion draw a permanent stop/continue decision independently given $\theta$, with continue probability $\theta$. A stop serves the retained updating parent. A continue routes into the child. All choices use the same pre-label growth backbone and update all shadow predictors, regardless of the forecast served. Splits become usable on their next visit.

At $\theta=0$ this reproduces frozen routing $F$. At $\theta=1$ it reproduces hard growth $H$. At $\theta=\tfrac12$ the local recursive mixture $A$ marginalizes all the independent gate decisions. The two extreme components together form the usual equal-prior global mixture $G$. For every deployment prefix, with $Q_k=\exp(-L_k)$, its likelihood under component $k$, the hierarchical likelihood is

$$Q_*=\tfrac14 Q_F+\tfrac14 Q_H+\tfrac12 Q_A=\tfrac12 Q_G+\tfrac12 Q_A.$$

For label-one probabilities $p_k$, serve $\sum_k w_k p_k$, with $k=F,H,A$ and initial weights $(1/4,1/4,1/2)$. After scoring, multiply each weight by $p_k$ for a success or $1-p_k$ for a failure and normalize. The product of the pre-label probabilities assigned to the observed labels gives the displayed likelihood by telescoping. A new deployment starts with these prior weights. A later evaluation window inherits its opening posterior.

## Comparators and cost

The identity gives $L_*\le\min(L_G,L_A)+\ln2$ and $L_*\le\min(L_F,L_H)+\ln4$. A fixed pruning $T$ of the realized backbone exposes $a$ continue and $b$ stop decisions with subsequent visits. Its prior mass is at least $m_T=\sum_\theta \pi_\theta\theta^a(1-\theta)^b$, interpreting $0^0=1$. The unexposed gates integrate out. Therefore $L_*\le L_T-\ln m_T$ even for a pruning chosen in hindsight. For a mixed pruning this charge is $(a+b+1)\ln2$. The proof is pathwise since the shared backbone uses the same past labels for each possible pruning. A comparator that changes its mind at a gate has a different prior and penalty. [Local pruning derivation](../reversible/theory.md) · [Willems, Shtarkov and Tjalkens on recursive model weighting](https://doi.org/10.1109/18.382012) · [Koolen and de Rooij on priors over expert sequences](https://arxiv.org/abs/0802.2015)

The local implementation already computes $p_H$ at the hard leaf. The highest post-cut retained parent on the route supplies $p_F$. Before that deployment leaf first splits, all three probabilities coincide. A shared implementation thus adds two scalar log odds and constant arithmetic per affected observation to the local model, with the same searches, calibration updates and retained parents. The extra 16 bytes describe two float64 values and exclude runtime overhead. A global-only implementation can use fewer parent updates on nested splits. [Local code](../reversible/reversible.py) · [Work and storage counts](reversible/costs.md)

## A test that distinguishes the schemes

For exactly two disjoint post-cut gates, factor out common likelihoods and write $H_i,F_i$ for the hard and frozen likelihoods on gate $i$. Algebra gives $Q_A-Q_G=-(H_1-F_1)(H_2-F_2)/4$ on the remaining factors. Opposite branch preferences favor independent decisions. Agreement favors sharing. With one new gate the schemes tie identically. Nested gates require the recursive calculation. The hierarchical mixture incurs loss between $L_G$ and $L_A$ at each prefix, so consistently superior performance by either constituent would favor retaining that constituent alone.

In a fresh replay, lock the cut, growth rule and prior in advance. Record full-horizon loss, the first prefix with divergent probabilities, split locations, each disjoint gate's hard-minus-parent loss, and retained parent work. Check the likelihood identity against the prequential forecasts. The practical test is whether heterogeneity across deployments is large enough to justify running all the local gates for a one-bit bound. These guarantees concern forecast likelihood. Detection delay, operating expense and reversal time need separate measurements.

## Executable check

The secondary predictor uses the stated prior and one search backbone. A deterministic 240-observation fixture produces promotions at observations 32 and 115. With a deployment cut at 15, 62 forecasts visit both new gates. A cut at 40 exercises an already trained partition. Across all 425 scored prefixes the three extracted component probabilities exactly matched separately updated frozen, hard and local predictors. The largest cumulative likelihood-identity discrepancy was $4.27\times10^{-14}$ nats (rounded up). [Forecaster and self-check](checks/shared_prior.py)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_02/checks/shared_prior.py
```
