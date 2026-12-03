# How long repeated weak-signal opportunities take

Let $p$ be the post-change probability that the label matches a fair gate. After $W$ quiet visits, the delay until promotion grows as a power of $W$ with exponent approximately **0.34779** at $p=0.60$ and **0.01067** at $p=0.63$. These are asymptotic log-scale predictions. The epoch length, fixed threshold and mixture penalty still affect the delay on a finite deployment.

## Assumptions and result

Use a single unsplit root with spare capacity, one gate, constant incoming probability $1/2$, and base threshold $b_0=\log 40$. Visits are independent. On each post-change visit draw a fair bit $B$ and an independent match indicator $A\sim\mathrm{Bernoulli}(p)$. Set $Y=B$ on a match and $Y=1-B$ otherwise. The pre-change stream uses $p=1/2$. Condition on survival to the start of epoch $j$, when the change takes effect. The first promotion counts its triggering label. The search resets at every epoch and runs through its final label. [Detector implementation](../prototype/epoch.py) · [Boundaries and strong signals](EPOCHS.md)

Write $K_g=\log\cosh(g/2)$, $c=1/2048$, $a=1/2+K_1+c$, and $b=a+2/128=0.6362277882\ldots$. Define

$$
u_g(t)=\frac{\exp[t(g/2+K_g+c)]-1}{\exp(tg)-1},\qquad
v(t)=\frac{1-\exp(-ta)}{1-\exp(-t)} .
$$

Let $p_*=u_1(1/2)=0.5608512019\ldots$. The unique solution to $v(t_s)=b$ is $t_s=0.13348436\ldots$, giving $p_s=u_1(t_s)=0.6048092165\ldots$. On $p_*<p<b$, the probability of a promotion in a single clean epoch $j$ is $P_j=j^{-\gamma(p)+o(1)}$, with

$$
\gamma(p)=
\begin{cases}
2\theta,\quad u_1(\theta)=p, & p_*<p\le p_s,\\
128 D(b\Vert p), & p_s<p<b .
\end{cases}
$$

Here $D(b\Vert p)=b\log(b/p)+(1-b)\log[(1-b)/(1-p)]$. In the first range a successful excursion can reach threshold within the epoch. In the second, the epoch endpoint limits how long the excursion can accumulate evidence. Both expressions agree at $p_s$.

## Bounding the implemented score

Epoch $j$ has $N_j=\lceil128(1+\log j)\rceil$ visits and threshold $h_j=b_0+\log[j(j+1)]$. Relative to offset zero, the aligned pair of child offsets $(-1,+1)$ earns $Z_n=\sum_{i=1}^n(A_i-a)$, including the grid allowance. When the pooled null grid is maximized at zero, the implemented score is at least $Z_n-2\log 5$ by the mixture mass of this pair.

At a prefix chosen using the match indicators alone, conditional on that match sequence the bits are IID fair, and the labels are separately IID fair. Thus, as the chosen length increases, both sides reach 16 and the pooled fine-grid maximum is at zero with conditional probability tending to one. The latter follows because the finite grid contains zero and every other point has strictly worse population likelihood under a fair label. This argument applies even at rare match-count excursions.

Conversely the score is at most the maximum over the 25 offset pairs of their gain over offset zero minus $nc$, because the fine-grid null includes zero. For an aligned offset of magnitude $g$, the per-visit exponential moment at $t>0$ is

$$
M_g(t)=\exp[-t(g/2+K_g+c)](1-p+p\exp(tg)),\qquad M_0(t)=\exp(-tc).
$$

Reversing an offset's sign reduces its moment for $p>1/2$. A pair with different magnitudes on the two sides has the average of their corresponding moments. Set $m=\max(1,M_0,M_1,M_2)$. For each pair, its exponentiated cumulative gain over zero including the allowance, raised to power $t$ and divided by $m^n$, is a nonnegative supermartingale. The maximal inequality and a union bound give $P_j\le25\exp(-t h_j)m^{N_j}$.

**Excursions with time to spare.** At $t=\theta$ in the first range, $M_1=1$ and $M_2<1$. To see the second assertion, $M_g(t)<1$ iff $p<u_g(t)$, and each $u_g$ decreases with $t$. It is the CDF at $(g/2+K_g+c)/g$ of a density proportional to $\exp(tgx)$ on $[0,1]$. On $[0,1/4]$, $u_2(1/4)>0.6648>u_1(0)$, with $u_1(0)=a$ by continuity. On $[1/4,1/2]$, $u_2(1/2)>0.6102>u_1(1/4)$. Hence the upper bound has exponent $2\theta$.

For the lower bound, tilt the match stream by $\exp(\theta Z_n)$. Under this law the match probability is $v(\theta)$, increasing with $\theta$, and the walk has drift $v(\theta)-a\ge 2/128$. Let $T$ first hit $h_j+2\log5$. Under strict inequality the probability $T\le N_j$ tends to one by the law of large numbers. At equality the central limit theorem gives an endpoint crossing probability tending to one half. At a hit, $Z_T\le h_j+2\log5+1-a$ and $T\to\infty$ uniformly since the increments are bounded. Changing measure back at $T$ and imposing the side-count and null-grid conditions above gives $P_j\ge C\exp(-\theta h_j)$ for some $C>0$ and all large $j$.

**Excursions limited by the endpoint.** Take $t=\operatorname{logit}(b)-\operatorname{logit}(p)>0$. Here $t<t_s$, $M_2<1$ since $u_2(1/4)>b$, and $M_1>1$. For the last inequality, the tilt taking $u_1(t)$ to $v(t)$ has log-odds increment $t$, and $v(t)<b$, so $u_1(t)<p$. The maximal bound then has exponent $2t-128\log M_1(t)=128D(b\Vert p)$. For a matching lower bound it suffices to finish the epoch with exactly $k=\lceil aN_j+h_j+2\log5\rceil$ matches. Since $k/N_j\to b$, the binomial probability of this count is $\exp[-N_jD(b\Vert p)+o(N_j)]$ by Stirling's formula. The fair-bit and pooled-null checks cost a multiplicative $1-o(1)$.

## From one epoch to delay quantiles

Imagine scoring all future epochs even after the first crossing. Their crossing events are independent and conditional survival to the change leaves their laws intact. For every fixed $0<\varepsilon<\min(\gamma,1-\gamma)$, the next $\lfloor j^{\gamma-\varepsilon}\rfloor$ epochs have total crossing probability tending to zero by a union bound. Among the next $\lceil j^{\gamma+\varepsilon}\rceil$, the probability that all miss tends to zero by the product bound $\prod(1-P_i)\le\exp(-\sum P_i)$. Both windows have length $o(j)$, so their individual epoch sizes are asymptotic to $128\log j$. The previous $j-1$ epochs consumed $W\sim128j\log j$ visits. Consequently for delay $D_W$ in labeled visits, $\log D_W/\log W\to\gamma(p)$ in probability conditional on survival. Each fixed delay quantile strictly between 0 and 1 has the same log-scale exponent.

## Numerical check

Run this in Python 3. The first calculation solves $M_1(\theta)=1$ by bisection. The second evaluates the endpoint rate directly.

```python
from math import cosh, expm1, log

a = 0.5 + log(cosh(0.5)) + 1 / 2048
b = a + 2 / 128
lo, hi = 0.0, 0.5
for _ in range(60):
    mid = (lo + hi) / 2
    if expm1(mid * a) / expm1(mid) > 0.60:
        lo = mid
    else:
        hi = mid
print(f"{lo + hi:.8f}")  # p = 0.60, twice the positive root
kl = b * log(b / 0.63) + (1 - b) * log((1 - b) / (1 - 0.63))
print(f"{128 * kl:.8f}")  # p = 0.63
```

The outputs are `0.34778517` and `0.01067396`.
