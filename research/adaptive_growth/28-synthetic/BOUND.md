# A sharp ceiling on the value of a second input

Use the [two-sign process and audit rules](PROTOCOL.md) with any positive integer horizon $T$, any batch size $1\le b\le T$, known prior $\pi\in[0,1]$ and signal $0\le\rho\le1$. Let $G$ denote the **expected total squared error saved** by always reading both signs instead of adaptively reading one. Average over the prior and all observations. Exclude charges from $G$.

Write $m=b\lfloor T/b\rfloor$ and $r=T-m$. Then

$$
0\le G\le \pi(1-\pi)\left[
\frac{b(1-2^{-m})}{1-2^{-b}}+r2^{-m}
\right].
$$

With $\pi=1/2$, the upper bound is attained by $\rho=1$ for **every** horizon and batch size. In particular, immediate feedback caps total savings at $(1-2^{-T})/2$, however long the deployment lasts. Even if additional reads were free, the registered installation fee of $1/2$ would exceed those savings. With no usable feedback the sharp ceiling is $T/4$.

## 1. What the extra input predicts

Let $p$ be the probability of the copy world I after the latest release. Fresh signs $X,Z$ are independent, centered, of unit variance and independent of the released history. Squared loss is minimized by the conditional mean. With both signs this is $\rho[pX+(1-p)Z]$. With just $X$ it is $\rho pX$, and with just $Z$ it is $\rho(1-p)Z$. Randomizing a single read cannot improve on the smaller of its two conditional risks. The policy One therefore achieves the minimum even among nonlinear predictors with one read.

By orthogonality, the reduction from the second input is

$$
h(p)=\rho^2\min(p,1-p)^2.
$$

The reduction is the same conditional on either value of the selected sign, since the other sign remains independent. The current decision cannot influence the next audit. Thus the fixed predictor Skip minimizes expected loss plus read costs by taking a second read exactly when $h(p)>c$. Even after charging it the same fee as Add, its expected bill is at most Add's. This comparison averages over the specified prior. Conditioning on a particular world need not preserve it.

## 2. How much a batch teaches

Let $P_t$ be the posterior from the first $t$ complete triples. Only batch endpoints are used for prediction. Conditional on the history at a batch start with posterior $p$, let $P'$ be the posterior at its end. For a batch of length $k$,

$$
\mathbb E[(P'-p)^2\mid\text{history}]\ \ge\ (1-2^{-k})h(p).
$$

To see this, first disclose only the position of the first disagreement $X\ne Z$ in the batch and its vote, if any. The position has no information about W. The probability of at least one disagreement is $1-2^{-k}$. At that position set $U=+1$ for $Y=X$ and $U=-1$ for $Y=Z$. Conditional on a disagreement,

$$
\Pr(U=u)=\frac{1+u\rho(2p-1)}{2},
\qquad
\Pr(\mathrm{I}\mid U=u)-p
=\frac{2u\rho p(1-p)}{1+u\rho(2p-1)}.
$$

For $0<p<1$, averaging the squared update over the two votes gives

$$
\frac{4\rho^2 p^2(1-p)^2}{1-\rho^2(2p-1)^2}
\ \ge\ \rho^2\min(p,1-p)^2,
$$

because $4\max(p,1-p)^2\ge1$. At a degenerate prior the posterior stays fixed and the gain vanishes, so the inequality holds directly without division. The reduced observation is a function of the full batch. Its posterior is the conditional expectation of $P'$ given that observation and the prior history. Conditional Jensen gives the inequality for the full batch.

## 3. Sum over releases, including a short final batch

Set $J(t)=\mathbb E[(P_t-\pi)^2]$. Posterior updates have conditional mean zero, so a batch starting after $t$ requests contributes $J(t+k)-J(t)$ to the cumulative mean squared updates. All $k$ predictions use the old posterior. Their expected combined gain is at most

$$
K_k[J(t+k)-J(t)],\qquad K_k=\frac{k}{1-2^{-k}}.
$$

Since the event of no disagreement up to $t$ is independent of the world and leaves the prior unchanged, the expected posterior variance is at least $2^{-t}\pi(1-\pi)$. The law of total variance gives $J(t)\le(1-2^{-t})\pi(1-\pi)$.

Summing the bounds for full batches gives $K_b J(m)$. If $r>0$, adding the bound for the last batch gives $(K_b-K_r)J(m)+K_rJ(T)$. Both coefficients are nonnegative because $K_k$ is increasing in positive integers (equivalently $2^{k+1}>k+2$). Substitution proves the claimed ceiling, including the case $r=0$ by the full-batch sum alone.

At $\rho=1$ the first disagreement reveals the world perfectly. Until a disagreement has been released, $p=1/2$ under a balanced prior and the second read saves $1/4$ per request. Afterwards it saves zero. At index $i$ starting from zero, the probability of no released disagreement is $2^{-b\lfloor i/b\rfloor}$. Summing gives exactly the stated ceiling.

## Implications and scope

For fixed $b$, gross savings are bounded above by $b\pi(1-\pi)/(1-2^{-b})$ even over an arbitrarily long deployment. A positive per-read fee eventually defeats permanent access. At $T=64$ and the registered total charge $5/2$, the ceiling rules out an advantage at **every** signal strength for $b\le9$, since $K_9/4<5/2$. At $b=10$, a noiseless signal permits a positive saving. The [finite check](check.py) compares the sharp formula with the deterministic sum for all 2,080 pairs $1\le b\le T\le64$.

The bound uses the same unobserved world throughout a deployment and the later release of both signs even if one was skipped. Endogenous logging, changing worlds and unknown noise can invalidate the calculation. A bounded posterior's variance accounting is standard. As a related example in a continuous-time pricing model, Lukyanov and Azova, [Informational Inertia and Staggered Prices](https://publications.ut-capitole.fr/id/eprint/51596/1/wp_tse_1685.pdf#page=18), §6.2, Theorem 6(ii), Eqs. (48)–(49), bound total expected quadratic belief changes. The argument here connects the prediction gain to the **first disagreement** in a batch, which supplies the factor $1-2^{-k}$ and the attainable finite-horizon ceiling.
