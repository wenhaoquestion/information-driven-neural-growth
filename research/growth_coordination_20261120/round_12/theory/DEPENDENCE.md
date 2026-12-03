# Independent pairs of hours can still give an invalid monthly test

Take a **fresh**, fully valid 64-hour panel. Let the incumbent issue \(p=1/2\) throughout, the nominated pair have product \(+1\) throughout, and the challenger add the registered offset \(+1\). The block's challenger-to-incumbent likelihood ratio reaches ten at 42 or more successes. Under independent fair labels this happens with probability **0.843%**. Even if every two labels in the panel are independent and every marginal is exactly calibrated at issue, the probability can be **13.64%**. With only the marginal condition, it can be **76.19%**. Both larger values are sharp for these issued trajectories. [Registered threshold](../BRIEF.md) · [Exact finite check](check_dependence.py)

## Three joint laws on the same issued forecasts

Let \(K=\sum_i Y_i\). The log gain is \(K-64[\log(1+e)-\log2]\), giving 1.312672 nats at 41 and 2.312672 at 42, on either side of \(\log10\). The history that nominated the challenger may be held fixed. Each following joint law can be drawn independently of that history and all preceding panels. To realize a given count law, draw \(K\) and choose a uniformly random set of \(K\) success positions.

| Assumption on this fresh panel | Pass probability | Proof or attaining law |
|---|---:|---|
| Independent fair labels | \(2^{-64}\sum_{k=42}^{64}\binom{64}{k}=0.0084290950\) | Binomial tail |
| Fair labels with pairwise independence | At most \(3/22=0.136364\) | Put probabilities \(1/2,4/11,3/22\) on counts \(30,31,42\) |
| Fair hourly marginals | At most \(16/21=0.761905\) | Put probabilities \(5/21,16/21\) on counts \(0,42\) |

For the last row, \(K/42\) majorizes the pass indicator and \(\mathbb E K=32\). For the middle row, pairwise independence also gives \(\operatorname{Var}K=16\). On every integer \(0\le k\le64\),

\[
{\bf1}\{k\ge42\}\le\frac{(k-30)(k-31)}{(42-30)(42-31)} .
\]

Taking expectations gives \([16+(32-30)(32-31)]/132=3/22\). The displayed count law attains equality and has the required moments. Exchangeability makes every one-label success probability \(\mathbb E K/64=1/2\) and every two-label success probability \(\mathbb E[K(K-1)]/(64\cdot63)=1/4\). The checker verifies the inequalities on every integer and the probabilities as exact fractions. Checking only pairwise dependence or the variance of the monthly count therefore cannot certify the nominal 10% bound. Delaying the release by another month leaves this construction intact. [General fresh-block guarantee](BLOCK_TEST.md)

## Why mean loss has a different interpretation

Suppose each hourly incumbent probability is conditionally correct given the issue information and the prespecified set of valid hours. For \(m>0\) such hours, let \(R_i\) be the sealed challenger-to-incumbent likelihood ratio for the observed binary label. Each has conditional mean one. Without imposing any within-month independence,

\[
\mathbb E\!\left[\exp\!\left(\frac1m\sum_i\log R_i\right)\middle|\text{issue information}\right]
\le\mathbb E\!\left[\frac1m\sum_i R_i\middle|\text{issue information}\right]=1 .
\]

This geometric mean would be a valid single-panel e-value under these weaker assumptions. For the registered dictionary the largest possible difference between any two logits at a common row is two. The Bernoulli log likelihood is 1-Lipschitz in the logit, so every \(R_i\le e^2<10\). Consequently the geometric mean **could never install any challenger** at the registered threshold. The actual test uses the **sum** of the paired log gains. The bank uses **mean expert loss** to update its weights. Those choices answer different questions even on the same panel. [Bank comparison and Round 5 relation](BANK.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_12/theory/check_dependence.py
~~~
