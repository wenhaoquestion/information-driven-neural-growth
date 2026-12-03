# What a replacement gains from each component

When \(U\) has retired and \(V\) remains true, the replacement \(UV\to Vj\) gains **4.35432 expected nats per 64 rows**, even though \(j\) is an unrelated half-sized term. Removing \(U\) gains 5.83152 nats and adding \(j\) costs 1.47720. Replacing \(U\) by half of **itself** gives exactly the same three population means. Yet the separate gate cannot install that same-pair shrinkage on **any** 64-row validation block. The two requirements impose incompatible bounds on its realized gains. [Review contract](../BRIEF.md) · [Finite checker](check_staged.py)

## Expected gains under the phase law

Use the registered \(h=L+0.65z_0\), \(U=+z_1z_2\), \(V=-z_3z_4\) and independent fair signs, with \(L=\pm0.4\) equiprobable and independent. Let \(u=U/2,\ v=V/2\), and let \(j=J/2,\ w=W/2\) for two nuisance signed products on separate unused coordinates. A state such as \(UV\) serves both terms. The first 32 scored blocks have truth \(U\). The middle 64 and final 96 have \(U,UV\), or \(V\) as specified by the continuation. The two retirements are symmetric under exchanging the oriented \(U,V\) characters. [Native generator](../../round_14/prototype/study.py) · [Five continuations](../BRIEF.md)

Write \(D=G(S,K)\) for removal, \(I=G(K,T)\) for incremental addition and \(G=G(S,T)=D+I\). The cut \(K=S\cap T\) uses full signed IDs. If an offset changes on the same pair, the old term is completely absent from \(K\). For true success probability \(p_*\), a state with logit \(x\) has row risk \(R(x)=E[\psi(x)-p_*x]\), \(\psi(x)=\log(1+e^x)\). Suppose the signed terms \(d_oW_o,d_nW_n\) distinguish \(S,T\) from the shared logit \(x_K\). For \(n\) fresh rows, the exact population means are
\[
\begin{aligned}
 E D/n &=E[\psi(x_K+d_oW_o)-\psi(x_K)-p_*d_oW_o],\\
 E I/n &=E[p_*d_nW_n-\psi(x_K+d_nW_n)+\psi(x_K)] .
\end{aligned}
\]
The corresponding observed gains use the actual labels and the original issued logits. The means below integrate over the entire 8,192-cell signed-input and exogenous-offset distribution, with all 64 labels valid. Each proposal is fixed before the fresh panel.

| Phase truth | \(S\) | \(K\) | \(T\) | Removal \(ED\) | Increment \(EI\) | Joint \(EG\), nats/64 rows |
|---|---|---|---|---:|---:|---:|
| \(UV\) | \(U\) | \(U\) | \(UV\) | 0 | +5.62849 | +5.62849 |
| \(V\) | \(UV\) | \(V\) | \(V\) | +5.83152 | 0 | +5.83152 |
| \(UV\) | \(UV\) | \(V\) | \(V\) | −5.62849 | 0 | −5.62849 |
| \(UV\) | \(UV\) | \(V\) | \(Vj\) | −5.62849 | −1.47720 | −7.10569 |
| \(V\) | \(UV\) | \(V\) | \(Vj\) | +5.83152 | −1.47720 | +4.35432 |
| \(V\) | \(UV\) | \(V\) | \(VJ\) | +5.83152 | −5.83152 | 0 |
| \(V\) | \(UV\) | \(V\) | \(uV\) | +5.83152 | −1.47720 | +4.35432 |
| \(UV\) | \(UV\) | \(V\) | \(uV\) | −5.62849 | +4.25280 | −1.37569 |
| \(UV\) | \(Uv\) | \(U\) | \(UV\) | −4.25280 | +5.62849 | +1.37569 |
| \(U\) | \(Uv\) | \(U\) | \(UV\) | +1.47720 | −5.83152 | −4.35432 |
| \(V\) | \(U\) | Empty | \(V\) | +6.82178 | +6.45708 | +13.27886 |
| \(UV\) | \(U\) | Empty | \(V\) | −4.63823 | +4.63823 | 0 |
| \(U\) | \(U\) | Empty | \(V\) | −6.45708 | −6.82178 | −13.27886 |
| \(V\) | \(Vj\) | \(V\) | \(Vw\) | +1.47720 | −1.47720 | 0 |
| \(UV\) | \(Uj\) | \(U\) | \(Uv\) | +1.47720 | +4.25280 | +5.73000 |

In the final \(V\)-only phase, \(Vj\) and \(uV\) both beat the obsolete \(UV\) on average, yet serving either instead of \(V\) costs 1.47720 nats per future block. If both interactions persist, removing the old unit costs 5.62849 nats. A half-term in its place recovers 4.25280. An equal-risk change can also conceal two sizable, opposing contributions, as in \(Vj\to Vw\) or \(U\to V\) under additive truth.

## Why a same-sign unit can fall directly to zero

On a same-pair unit-to-half replacement the logits of \(K,T,S\) are \(x-s/2,x,x+s/2\), respectively, for \(s=\pm1\) on each row. The sum \(G+I\) cancels the label. With \(p=\sigma(x)\), its row contribution is
\[
 \psi(x-1/2)+\psi(x+1/2)-2\psi(x)
 =\log[1+2(\cosh(1/2)-1)p(1-p)]\le 2\log\cosh(1/4).
\]
The bound is sharp at midpoint logit zero. Installing the half coefficient would require \(G+I\ge\log20+\log10=\log200=5.298317\). For 64 valid rows the maximum sum is **3.959015**. Even 85 valid rows cannot reach the joint requirement. On such a proposal the separate rule can only retain \(S\) or install \(K\) as a fallback. The no-fallback rule must retain \(S\). This is a property of the full-ID cut and the registered offset sizes for any labels and features.

In the opposite half-to-unit edit, \(S\) is the logit midpoint between \(K\) and \(T\). Concavity of Bernoulli log likelihood in the logit gives \(I\ge 2G\) on the actual masked panel. Therefore every \(\log20\) joint pass automatically meets the incremental \(\log10\) condition. For full installation the separate and stricter joint rules agree on every same-direction strengthening. A failed joint test may still trigger a fallback. A later direct half insertion from \(K\) uses the ordinary insertion rule and its own fresh block.

## Three forecasts on one specified validation design

To illustrate the dependence of the decisions on the same 64 labels, condition on one row for each of the 64 sign assignments of \(L,z_0,U,V,J,W\), with independent native Bernoulli outcomes given those rows. This fixes a balanced, possible design and has the same mean losses as the full IID cube for these states. The resulting **pass probabilities condition on this design**. They can differ from probabilities averaged over random panels.

Given the features, the two gains are affine functions of the integers \(\sum_i Y_iW_{o,i}\) and \(\sum_i Y_iW_{n,i}\). The checker computes their joint distribution by summing both Bernoulli outcomes at each row with 45-digit decimal arithmetic. If both terms use the same physical pair, the two totals can coincide exactly. It checks the reachable thresholds and reproduces the whole-cube gain means independently. The full and fallback columns below are mutually exclusive outcomes of separate-with-fallback, with remaining probability retaining \(S\).

| Phase, proposal | Standard full, \(G\ge\ln10\) | Stricter full, \(G\ge\ln20\) | Separate full | Separate fallback |
|---|---:|---:|---:|---:|
| \(V,\ UV\to Vj\) | 71.9924% | 62.6873% | 1.3648% | 75.5016% |
| \(V,\ UV\to uV\) | 90.4809% | 76.6332% | 0% | 76.6332% |
| \(UV,\ UV\to Vj\) | 0.6839% | 0.3193% | 0.0561% | 0.3457% |
| \(UV,\ Uv\to UV\) | 26.8006% | 17.5842% | 17.5842% | 0.0004% |
| \(V,\ U\to V\) | 98.0150% | 98.0150% | 85.9802% | 11.4542% |
| \(V,\ Vj\to Vw\) | 15.1412% | 15.1412% | 1.2351% | 15.2048% |
| \(UV,\ Uj\to Uv\) | 91.8141% | 91.8141% | 85.0816% | 1.6202% |

For the useful \(U\to V\) switch in the \(V\)-only phase, the incremental rule sometimes accepts removal and leaves the slot empty despite the new unit's positive population contribution. For the nuisance \(UV\to Vj\) after retirement, rejecting the new half term often allows the actually correct state \(V\) to serve. Comparing the two joint thresholds alone misses both outcomes.

## What the release delay costs

On a review opened at issue \(t\), the incumbent serves until issue \(t+L\), where \(L=1\) or 2 is the release lag. If the phase stays fixed for those \(L\) blocks, the expected cost of waiting relative to serving \(K\) immediately is \(L\,ED\), and relative to serving \(T\) immediately is \(L\,EG\), using the per-block figures above. For \(UV\to Vj\) after retirement, waiting two issues costs **11.66304 nats relative to \(V\)** or **8.70864 relative to \(Vj\)**. For the useful direct \(U\to V\), the corresponding cost relative to \(V\) is **26.55772 nats**. A phase boundary within the lag requires summing the risk at each issue under its own law.

After that fixed review closes, let \(p_T,p_K\) be its full and fallback probabilities. If the following independently drawn 64-row service block has the same phase law, expected improvement over continuing \(S\) is \(p_T EG+p_K ED\). For \(UV\to Vj\) after retirement on the balanced review design, this is **4.46232** nats for separate-with-fallback, **3.13478** for standard, **2.72960** for stricter, and **0.05943** for separate without fallback. For \(U\to V\) under \(V\) truth, the corresponding figures are **12.19856**, **13.01527**, **13.01527**, and **11.41719**. Over \(H\) remaining same-law issues including the review, a single-decision comparison with no later edits multiplies the improvement by \(\max(0,H-L)\). Actual heads rerank and can change again. A terminal qualification has zero subsequent service. [First-release chronology](../../round_14/theory/WINDOW.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_15/theory/check_staged.py
~~~
