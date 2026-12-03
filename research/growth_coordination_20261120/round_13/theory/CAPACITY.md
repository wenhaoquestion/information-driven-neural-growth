# What a protected anchor can represent

If commissioning selects the warm truth \(+U=+z_Az_B\), an oracle protecting it saves **900.56 expected nats** over the best single entry when the \(-V=-z_Cz_D\) term appears alongside \(+U\). If \(-V\) replaces \(+U\), protecting the same anchor costs **933.04 nats** over the same 10,240 changed rows. An exact reversal to \(-U\) costs **4,249.24 nats**. These comparisons give each oracle its best allowed correction immediately on the changed law. The cost of learning which correction to serve enters separately. [Study laws](../BRIEF.md) · [Full-cube enumeration](check_capacity.py)

## Conditional risk and identifiability

Write \(h=L+0.65z_0\), with \(L=\pm0.4\) independent of the twelve fair signs. Relabel the four other hidden coordinates so \(U=z_1z_2,\ V=z_3z_4\). For the chosen law let \(t=h+gU+kV,\ p_*=\sigma(t)\), and \(\psi(s)=\log(1+e^s)\). Write \(A=(I,a)\) for the frozen edge and signed offset, \(B=(J,b)\) for its residual, with \(a=0\) or \(b=0\) for empty. A row issued at logit \(s\) has expected loss \(\psi(s)-p_*s\). Its excess over truth is the Bernoulli KL divergence. Let \(R(A,B)\) denote this risk averaged over the independent input law.

Every pair product is fair and independent of \(h\). Any two distinct pair products are jointly independent of each other and \(h\), including when the edges share a vertex. Their sign characters are distinct nonzero degree-two vectors over \(\mathbf F_2\), and their span has even parity, so it excludes the singleton \(z_0\). A third pair character outside \(U,V\) has zero conditional mean given \(h,U,V\), since their product \(UV\) has degree four and adjoining \(z_0\) yields odd parity. These observations give the exact reduction
\[
\begin{split}
 R(A,B)&=R(\varnothing,\varnothing)+C_{|a|,|b|}-a\mu_I-b\mu_J,\qquad
 \mu_e=E[p_*W_e],\\
 C_{\alpha,\beta}&=E[\psi(h+\alpha S+\beta T)-\psi(h)],
\end{split}
\]
where \(W_e\) is the product on edge \(e\) and \(S,T\) are independent fair signs independent of \(h\). Only \(\mu_U,\mu_V\) can be nonzero. This formula applies to every legal ordered pair of entries. It retains the nonlinear curvature cost of both offsets together.

Define \(K(A)=\min_{B\ {\rm legal}}R(A,B)\), and let \(S_1\) be the best single-entry risk. For any selected residual \(B_t\) and single-slot entry \(D_t\), the expected growth-minus-repair loss on a fresh row conditional on the preceding state is
\[
 [K(A)-S_1]+[R(A,B_t)-K(A)]-[R(\varnothing,D_t)-S_1].
\]
The last two brackets are nonnegative. They measure each policy's current selection loss, which can reflect its wait for release, validation outcome or initialization. The first bracket measures the cost or benefit of the protected class at this commissioned anchor. Apply the appropriate law before and after the change, and sum over issues. This expectation uses the registered independent fresh inputs and preselected entries.

On the full cube, equality to truth is equivalent to matching every signed pair coefficient, by positivity of Bernoulli KL, injectivity of the sigmoid, and orthogonality of the pair characters. A nonempty residual cannot change the frozen coefficient on the same pair. On the additive law exactly two commissioned anchors permit exact recovery, \(+U\) with residual \(-V\), or \(-V\) with residual \(+U\). On a one-edge law the valid anchors for exact recovery are empty and the correctly signed unit edge. Deletion can be represented exactly only with an empty anchor. A half-sized anchor does not leave the other half of its own pair available to the residual.

## All commissioned anchors and both oracle classes

Entries below are the best protected excess **in nats per row above the true entropy**. \(W\) is any of the other 64 edges. The first row also gives the single-slot oracle's excess at every law. Entropies are 0.503176479 for addition, 0.628820065 for deletion, and 0.551382712 for the three one-edge laws.

| Frozen anchor | Add \(+U-V\) | Replace with \(-V\) | Reverse to \(-U\) | Delete | Keep \(+U\) |
|---|---:|---:|---:|---:|---:|
| Empty | .087945 | 0 | 0 | 0 | 0 |
| \(+U\) | 0 | .091118 | .414964 | .106590 | 0 |
| \(+0.5U\) | .021495 | .023081 | .231829 | .027196 | .024347 |
| \(-0.5U\) | .200558 | .023081 | .024347 | .027196 | .231829 |
| \(-U\) | .358125 | .091118 | 0 | .106590 | .414964 |
| \(-V\) | 0 | 0 | .091118 | .106590 | .091118 |
| \(-0.5V\) | .021495 | .024347 | .023081 | .027196 | .023081 |
| \(+0.5V\) | .200558 | .231829 | .023081 | .027196 | .023081 |
| \(+V\) | .358125 | .414964 | .091118 | .106590 | .091118 |
| \(\pm0.5W\) | .111026 | .023081 | .023081 | .027196 | .023081 |
| \(\pm W\) | .179063 | .091118 | .091118 | .106590 | .091118 |

The minimizing residuals have a short description on these five laws. Take any correctly signed true unit term whose edge remains eligible. If two remain, they tie. If none remain, choose empty. For example, a wrong \(+V\) anchor on addition still acquires \(+U\) optimally, but its sign error on \(V\) remains. When \(+U\) is obsolete on reversal, every legal nonempty residual *increases* risk over retaining \(+U\) alone. The smallest nonzero excess over a tied or unique minimizing residual among the legal options exceeds 0.0101 nat per row. The checker verifies all \(265+264\times261=69{,}169\) legal configurations on each law. It compares the reduction above with direct cross-entropy sums over all 8,192 offset/sign cells, grouped by the two tested edge signs. [Comparison with a single unprotected slot](../../round_12/theory/CAPACITY.md)

If commissioning returns \(A\) with probabilities \(\pi_A\), independent of future IID observations given the hidden mapping, the changed-window structural difference is \(10{,}240\sum_A\pi_A[K(A)-S_1]\). One can average this expression over hidden mappings as well, using their conditional commissioning probabilities. For example, on addition, \(P(A\in\{+U,-V\})>0.754430\) suffices for a strict expected *oracle* advantage even if every other choice has the worst tabulated excess. The threshold follows from \(1-0.087945102/0.358125260\); it is sufficient, and weaker anchors can improve on a single slot too. This prices warm mistakes without assuming a gate immediately finds the best residual.

## What a probability bank can approximate

For a frozen anchor and history-dependent weights, the bank issues \(f(h,z)=\sum_jw_j\sigma(h+c_j(z))\), where \(c_j\) is the full anchor-plus-residual shift. Condition on the history and fix the feature vector. The two exogenous offsets give two distinct \(h\) values at this same \(z\), with the same weights. Treating \(h\) as a real variable temporarily gives
\[
 \frac{d}{dh}\operatorname{logit}f(h,z)
 =1-\frac{\operatorname{Var}_{w}[\sigma(h+c_j(z))]}{f(h,z)(1-f(h,z))}.
\]
If two positive-weight shifts differ, the derivative is strictly below one throughout. The resulting logit cannot agree with \(h+c_*(z)\) at both supplied offsets. Exact equality on the controlled distribution therefore requires every positive-weight expert to issue the truth on every sign vector. The converse is immediate. A bank with unrestricted block-fixed weights has an exact representation precisely when some allowed pure configuration does. With a 5% prior share giving every eligible ID positive mass, all five controlled laws incur positive approximation loss, even when a correct vertex exists. The finite feasible weight sets are compact and risk is continuous, so absence of equality implies a strictly positive minimum gap. These statements allow repeated changes of weights before fresh blocks.

Two quantitative examples illustrate the size and direction of approximation.

* With \(A=+U\) on addition, the correct \(-V\) expert gives the largest allowed residual shift on half the rows and the smallest on the others. For a forced prior component \(s=0.05\) with forecast \(b_0\), putting all free mass on the true expert makes \(s b_0+(1-s)p_*\) pointwise closest to the truth in the feasible interval. This is the exact constrained optimum. Its excess is **0.000254765211 nat per row**, or **2.61 nats** on the changed window. The unrestricted bank can put all mass on the true expert.
* With \(A=+U\) on reversal, the single-slot oracle's risk is **0.551382712**, the best protected pure risk is **0.966347103**, and the minimum unrestricted residual-bank risk is **0.895077784**. With the 5% prior floor, the bank minimum is **0.897232379**. To certify these minima, condition on \(h,U\). Every allowed nonempty residual sign is fair, and averaging a forecast given \(h,U\) reduces expected cross-entropy by convexity. The averaged forecasts are mixtures of \(f_d=[\sigma(h+U+d)+\sigma(h+U-d)]/2\) for \(d=0,0.5,1\). Each such forecast is attained by symmetric residual weights. The registered prior gives \(b_0=f_0/2+(f_{0.5}+f_1)/4\). At \(f=s b_0+(1-s)f_1\), the derivatives toward putting the free mass on \(f_0,f_{0.5}\) are 0.062745 and 0.046182 for \(s=0\), and 0.060091 and 0.044231 for \(s=0.05\). Positive derivatives prove the stated global minima. The bank softens the obsolete term through probability mixing; the wrong protected sign still costs more than an oracle allowed to reverse it. [Finite derivative check](check_capacity.py)

When \(A\) is empty, the protected residual family coincides with the one-slot family. Under addition their best pure risk is 0.591121580, while the best unrestricted probability mixture attains 0.538969236 and the 5%-floor mixture attains 0.543111226. Both still exceed the two-edge entropy 0.503176479. [Empty-anchor bank certificate](../../round_12/theory/CAPACITY.md)

On a restricted calendar or a finite panel, pure states with different IDs are equivalent exactly when their **summed signed offsets** agree on every relevant row with positive weight. For fixed \(A\) this reduces to equality of the residual columns, including signed offsets and empty. For example, \(+z_1z_2\) and the allowed residual \(-z_1z_3\) cancel on a panel where \(z_2=z_3\). At one base per observed feature pattern the two-offset bank proof need not apply. On that finite support exact bank representation amounts to a feasible weighted average of the experts' probability columns equal to the target column, with any applicable prior-share constraints. Equality on one panel need not persist on the next. All bank optima above describe feasible forecasts. The delayed bank weight updates and actual gate decisions must be evaluated on their issued paths.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_capacity.py
~~~
