# Which population signals can pay for growth?

There is a direct connection between conditional information and the growth time for the implemented test. It is clearest at a root with a constant incoming forecast. It gives a sufficient condition for eventual growth and shows how a limited set of expert predictions can hide a real signal.

## Population growth rate

Assume independent, identically distributed pairs $(B,Y)$, where one candidate routing bit has both side probabilities $\pi_s>0$ and $Y\mid B=s$ is Bernoulli with success probability $p_s$. Write $m=\sum_s\pi_s p_s$, $q_g=\sigma(\operatorname{logit}b+g)$ for fixed $b\in(0,1)$, and $D(p\|q)$ for binary relative entropy in nats. The predictors use five possible offsets $G$, the null uses a 33-point grid $H$, and its continuous envelope charges $c=1/2048$ nats per observation. Imagine continuing to score the same candidate on the stream even after its first crossing. Its implemented score obeys

$$
\lim_{n\to\infty}\frac{S_n}{n}
= I(Y;B)
-\sum_s\pi_s\min_{g\in G}D(p_s\|q_g)
+\min_{h\in H}D(m\|q_h)-c
\qquad\text{almost surely}.
$$

For each side and each fixed offset, the strong law gives its empirical average log likelihood. A uniform mixture on five experts lies within $\log 5$ of their largest log likelihood. Taking a maximum over either finite grid commutes with the limit. Subtracting the common model’s limiting likelihood gives the display by $H(Y)-H(Y\mid B)=I(Y;B)$. The formula uses the actual grid correction in the code. If the true shared mean is reachable in the interval, the rounding inequality implies that its fine-grid approximation error is at most $c$ per observation.

If both side probabilities are in the expert family and $I(Y;B)>c$, the limiting slope is positive. At an eligible root with at least two available leaves the tree must eventually grow almost surely, since the sample requirements and the fixed evidence threshold will both be met. Another candidate may win first. The same argument holds after a finite warm-up followed by this stationary regime, provided that the root remains unsplit through warm-up. An earlier common regime can materially delay the decision.

## When the incoming probability varies across cases

Let the triples $(U,B,Y)$ be IID, with $U$ the incoming success probability from an already fixed predictor. Assume $U\in[\epsilon,1-\epsilon]$ for some $\epsilon>0$. Define $q_g(U)=\sigma(\operatorname{logit}U+g)$, $p(U)=\Pr(Y=1\mid U)$, and $p_s(U)=\Pr(Y=1\mid U,B=s)$. The best common and two-sided grid approximation errors are

$$
A_H=\min_{h\in H}\mathbb{E}D(p(U)\|q_h(U)),\qquad
A_G=\sum_{s=0}^1\pi_s\min_{g\in G}
  \mathbb{E}\big[D(p_s(U)\|q_g(U))\mid B=s\big].
$$

The same finite-grid strong law, applied to the conditional cross-entropies, gives

$$
 S_n/n\ \longrightarrow\ I(Y;B\mid U)+A_H-A_G-c.
$$

The sign of the two approximation terms matters. For example let $U=1/4$ or $3/4$ with equal probabilities and let $B=\mathbf1\{U=3/4\}$. Because the gate is determined by the incoming score, $I(Y;B\mid U)=0$ exactly. Set the true conditional logit offsets to $-1$ on the low score and $+1$ on the high score. The child experts represent both probabilities, so $A_G=0$. Symmetry gives the optimum common offset zero, which lies on the grid. Hence $A_H=D(1/(1+3e)\,\|\,1/4)=0.0627793$ nats and the evidence grows at **0.0622910 nats per visit**. Splitting here lets a limited predictor use information it already possessed. This example makes a pure conditional-mutual-information trigger unsuitable even when the conditional information is known exactly. Conversely the formula subtracts child approximation error if the extra information is hard for the deployed experts to use. The city's FTRL probabilities are updated on past labels, so this stationary fixed-predictor calculation is an explanatory model.

## A finite-sample sufficient condition for a constant incoming forecast

Suppose each side’s true offset $g_s$ belongs to $G$. The two side mixtures assign joint prior mass $1/25$ to the correct pair. For every $h\in H$ define the per-observation log likelihood ratio $Z_h=\log [f_{g_B}(Y)/f_h(Y)]$. Its expectation is $I(Y;B)+D(m\|q_h)\ge I(Y;B)$. The derivative of a Bernoulli log likelihood with respect to the logit offset has magnitude at most one. Offsets in both grids lie in $[-2,2]$, so $|Z_h|\le4$. Applying Hoeffding’s inequality to the independent observations and a union bound to 33 null grid members gives, with probability at least $1-\delta$,

$$
 S_n \ge n\big[I(Y;B)-c\big]-2\log 5
       -8\sqrt{\tfrac{n}{2}\log(33/\delta)}.
$$

If the right-hand side exceeds the node threshold, the probability that the node remains unsplit through visit $n$ and has room to grow throughout is at most $\delta+\sum_s\Pr\{\mathrm{Binomial}(n,\pi_s)<16\}$. The argument uses an IID prospective sequence at node birth. This is a joint event when capacity is shared with other nodes. The bound is conservative because it uses a single worst-case range for all likelihood ratios. The anytime false-split bound in [the companion theorem](THEORY.md) concerns a different event and allows the incoming forecast to change predictably.

For the controlled example with $b=1/2$, a fair gate, and side offsets $\pm 1$, both true probabilities occur on the expert grid and the common mean is exactly the zero-offset prediction. Hence the slope is exactly $\log2-H(\sigma(1))-1/2048$. The city forecasts use a changing fitted baseline and dependent hourly observations. The formula supplies a mechanism to test experimentally rather than a population rate estimate for either city.
