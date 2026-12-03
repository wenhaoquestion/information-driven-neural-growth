# What the first label teaches a new factor

Under the strong disjoint shift, a singleton initialized on either endpoint of the new \(CD\) interaction learns a mean \(CD\) coefficient of **−0.00177609** from its first label. A singleton initialized elsewhere has mean \(CD\) coefficient zero, although every realized update gives \(CD\) a nonzero coefficient. These numbers assume a parent that knows the warm logit exactly. They measure the newborn's change before it receives a second training label. [Study design](../BRIEF.md) · [Inherited optimizer](../../round_10/prototype/FACTOR.md)

## First update and the next query

At a qualifying review the incumbent trains on the closing label and installs \(v=ce_k\) afterwards, with \(c=(J-1)^{-1/2}\). The following route forecast still has \(Q(v,x)=0\). Let \(x,y,p\) be the features, label and issued probability on that first training row **after** birth. Write \(r=y-p\). All factor and main gradients use the old parameters and the common issued \(p\).

For a generic factor \(v\), the coordinate gradient is
\[
g_i=\operatorname{clip}_{[-2,2]}(r((v^\top x)x_i-v_i)-\lambda v_i),\qquad
G'_i=G_i+g_i^2,\qquad v'_i=v_i+\eta g_i/\sqrt{G'_i},
\]
with \(\eta=0.1,\ \lambda=10^{-4}\). The newborn has \(G_i=1\). Its anchor gradient is \(-\lambda c\), and its other gradients are \(rc x_kx_i\). Since \(c\le1\) and \(|r|\le1\), clipping leaves all newborn gradients intact. Set
\[
a=c-\eta\lambda c/\sqrt{1+\lambda^2c^2},\qquad
b(r)=\eta c r/\sqrt{1+c^2r^2}.
\]
Then \(v'_k=a\) and \(v'_i=b(r)x_kx_i\) for \(i\ne k\). The incremented accumulators are \(1+\lambda^2 c^2\) and \(1+c^2r^2\), respectively. The formula also gives the plain unregularized SGD step by taking \(a=c,\ b(r)=\eta cr\). [First derivatives at birth](../../round_10/checks/factor_birth.md)

For a query \(z\), write \(t_i=x_i z_i\) and \(T=\sum_{i\ne k}t_i\). The newborn's additional logit is exactly
\[
Q(v',z)=a b(r)t_kT+\tfrac12 b(r)^2\,[T^2-(J-1)].
\]
Thus each incident coefficient is \(a b(r)x_kx_j\). Every leaf-to-leaf coefficient is \(b(r)^2x_i x_j\), including pairs outside a route's nomination dictionary. Given the current features, history and \(q=\Pr(Y=1\mid x,\text{history})\), define \(K_\ell=q\,b(1-p)^\ell+(1-q)b(-p)^\ell\) for \(\ell=1,2\). For any fixed \(z\) the conditional expected additional logit is
\[
\boxed{aK_1 t_kT+\tfrac12K_2[T^2-(J-1)].}
\]
This formula integrates over the first training label. Conditioning on a random next input also requires that this input carry no further information about the label, or the corresponding conditional \(q\). The registered IID generator satisfies that condition. Averaging the displayed expression over \(x\) gives the expected logit at \(z\) before the first training row. A mean probability would require averaging the sigmoid of the complete updated logit.

The first update of the **incumbent** is shared by the trigger-matched arms. Its contribution to the change at the same query can also be included. Let \(u\) be the old factor, \(\delta u_i=\eta g_i/\sqrt{G_i+g_i^2}\) its clipped update above with its inherited accumulators, and \(d=0.2r/\sqrt{G_{\rm main}+r^2}\). The common logit change is
\[
d(1+x^\top z)+(u^\top z)(\delta u^\top z)-u^\top\delta u+Q(\delta u,z).
\]
Add this to \(Q(v',z)\) and average the two label outcomes to obtain the conditional mean change of the full predictor at a fixed query and exogenous offset. The one-explicit-pair control has the same incumbent term and contributes just \(\eta r x_i x_j z_i z_j/\sqrt{1+r^2}\) for its confirmed pair. The arms can issue different probabilities on this query and subsequently train different incumbents. [Implemented birth and update](../prototype/birth_head.py) · [Numerical contract](../prototype/API.md)

## Five laws on the full cube

Use \(H\) for the warm main-effect sign, \(U=z_Az_B,\ V=z_Cz_D\), and \(L=\pm0.4\) for the independent fair offset. Here \(p=\sigma(L+0.65H+1.2U)\) on the first training row, representing the exact warm rank-one parent. For example, main slope \(0.65\) on \(H\) and first-factor coordinates \(u_A=u_B=\sqrt{1.2}\) realize this logit. The fitted and adaptively selected production parent may issue a different \(p\). Each row below fixes the first post-birth training row's law and uses \(J=12\).

| Shift in logit | Raw score \(E[rU]\) | Raw score \(E[rV]\) | Mean \(AB\) if seed touches \(AB\) | Mean \(CD\) if seed touches \(CD\) | Mean \(H{\times}C\) if seed is outside \(H,C\) |
|---|---:|---:|---:|---:|---:|
| Strong disjoint, \(-1.2V\) | −0.04416843 | −0.19913007 | −0.0003652664 | −0.0017760872 | 0 |
| Weak disjoint, \(-0.6V\) | −0.01194909 | −0.10249027 | −0.0000792066 | −0.0009144593 | 0 |
| Linear, \(+1.2z_C\) | −0.04416843 | 0 | −0.0003652664 | 0 | −0.0000180162 |
| Reversal, \(-2.4U\) | −0.48659700 | 0 | −0.0043038077 | 0 | 0 |
| Stationary | 0 | 0 | +0.0000269283 | 0 | 0 |

These are coefficients contributed by the **new** factor. For any seed \(k\), all pair expectations outside the indicated columns and seed conditions are exactly zero. The expected additional logit at an arbitrary fixed \(z\) is obtained by multiplying the applicable coefficient entries by their query sign products and summing. For an independent uniform seed in the full dictionary, the strong-shift mean \(CD\) contribution is \(2/12\) times the touching-seed value. This averaging would require the seed to retain that distribution after any conditioning on a gate.

To see the zeros, on the disjoint laws the conditional outcome depends on \(L,H,U,V\) alone. An independent nuisance sign flip, or flipping both members of either planted pair, kills every pair character except \(U,V\) in a coefficient expectation. For the linear law the retained characters are \(U,H z_C\), and for reversal or stationarity only \(U\) remains. Negate the independent reduced signs \(L,H,U\) and the shift variable (\(V\) or \(z_C\), when present). This sends \((p,q,Y)\) to \((1-p,1-q,1-Y)\) in distribution. The conditional first moment \(K_1\) changes sign and \(K_2\) is invariant. As a result the leaf expectations of \(U,V\) vanish, while the incident expectation of \(H z_C\) vanishes. On a single realized row the corresponding coefficients still fluctuate.

The negative raw \(AB\) scores in the disjoint laws already occur at the probability level. Averaging \(\sigma(L+0.65H+1.2U\pm g)\) over a fresh fair sign changes its \(U\) coefficient even though the true logit retains \(+1.2U\). Optimizer weighting has a separate effect under stationarity. When \(q=p\), the conditional mean of \(r\) vanishes, but the unequal residual magnitudes \(1-p\) and \(p\) enter different AdaGrad denominators. At \(p>1/2\) this gives \(K_1>0\), with the sign reversing at \(p<1/2\). The resulting positive mean incident \(AB\) coefficient appears in the last row. The explicit control experiences a stronger reweighting with unit feature gradient. On a weak disjoint shift, a confirmed explicit \(AB\) would gain **+0.00128900** in expectation despite its negative raw score, while a confirmed explicit \(CD\) would gain **−0.00868817**. Later held-forward loss also depends on coefficient variability and future training.

The checker compares the formulas with native, preconditioned updates for both labels and every training-input/query combination on five signs, including inherited gradients that clip. For the registered laws it compares scalar sums over the five independent reduced signs with a separate unexpanded coordinate update over all 8,192 offset/sign cells, both labels, all twelve seeds and all 66 pair coefficients. [Executable checker](check_optimizer.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_11/theory/check_optimizer.py
~~~

## Fresh loss with a fair incumbent held fixed

Take independent fair signed inputs, hold the incumbent at \(p=1/2\), and let \(q(x)=1/2+m x_Cx_D\), \(|m|\le1/2\), on both the first training row and an independent query. Train only the addition. An outside seed **strictly increases expected log loss on the query** for every \(m\), including a strong target. The following calculation averages over the training input, its label and the fresh example. A separate experiment uses the jointly updated incumbent after an actual qualifying gate. [Joint-update example](FAILURE.md)

Write \(d=J-1,\ b=b(1/2)>0\), and retain the shrunk anchor \(a\) above. The training label sign \(\xi=2Y-1\) gives \(b(r)=b\xi\). The query agreements \(t_i=x_i z_i\) are IID fair and independent of the training data. Thus \(S=\xi t_k\) is fair and independent of the sum \(T\) of the \(d\) other agreement signs. The fresh logit \(F\) has the same marginal law for every \(m,k\), giving the finite curvature cost
\[
C_J=E_{S,T}\log\cosh\!\left(\frac{abST+b^2(T^2-d)/2}{2}\right)>0,\qquad
\Pr(T=2i-d)=2^{-d}{d\choose i}.
\]
Strict positivity follows at \(T=d\), where the two possible \(S\) values give distinct logits. A fixed logit \(F\) has conditional excess loss \(\log\cosh(F/2)-m z_Cz_D F\) over the fair forecast. Averaging \(z_Cz_D F\) over the query extracts the trained \(CD\) coefficient. When \(k\) is outside \(CD\), this coefficient is \(b^2 x_Cx_D\), whose mean is zero. When \(k\) touches \(CD\), its mean is \(ab E[\xi x_Cx_D]=2mab\). The respective excess risks are \(C_J\) and \(C_J-2m^2 ab\). An independent uniform seed has excess \(C_J-4m^2 ab/J\). A fresh explicit coefficient on \(CD\) has magnitude \(e=0.05/\sqrt{1.25}\) and excess \(\log\cosh(e/2)-2m^2e\).

| Width, \(m=1/4\) | Outside seed | Touching seed | Independent uniform seed | Explicit \(CD\) |
|---|---:|---:|---:|---:|
| 12 | +0.000028116 | −0.000533712 | −0.000065522 | −0.005340191 |
| 45 | +0.000007439 | −0.000134203 | +0.000001144 | −0.005340191 |

Entries are excess nats on one fresh prediction. At width 45 the uniform seed's \(2/45\) chance of touching \(CD\) leaves its mean loss slightly above the frozen fair forecast. Both rows use independent signs, including at the public model's width of 45. The checker compares the finite sum with direct enumeration of the native additions' trained logits on a five-sign cube for three values of \(m\). [Numerical checker](check_optimizer.py)
