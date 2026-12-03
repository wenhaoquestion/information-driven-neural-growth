# What fitting the coefficient changes

With the correct warm pair, a true coefficient of −0.25 lies just beyond the population threshold at which the coarse grid leaves empty. The coarse optimum is **−0.5**, and its expected gain over empty is only **0.00328 nat per 64 rows**. Both the fine grid and continuous fitting recover −0.25 at the population optimum, gaining **0.36971 nat** on the same block. With a half-strength warm pair, coarse instead stays empty on this weak law. [Registered stream and models](../BRIEF.md) · [Numerical verification](check_fit.py)

## One physical tuple on a frozen history

Let \(x_i=\operatorname{logit}(q_i)+A_i\) be the original base plus frozen anchor on a valid row, \(z_i\in\{-1,1\}\) the proposed product, and \(y_i\) its outcome. Give row \(i\) weight \(w_i\), one for ordinary ranking or its discounted warm weight for the fixed warm fit. Set \(u_i=z_i x_i\) and \(r_i=(1+z_i(2y_i-1))/2\). Reversing both outcome and logit when \(z_i=-1\) preserves binary log loss. With \(N=\sum w_i\), \(T=\sum w_i r_i\) and \(\psi(v)=\log(1+e^v)\), the loss at coefficient \(b\) and its derivatives are

\[
 L(b)=\sum_i w_i[\psi(u_i+b)-r_i(u_i+b)],\quad
 L'(b)=\sum_i w_i\sigma(u_i+b)-T,\quad
 L''(b)=\sum_i w_i\sigma(u_i+b)[1-\sigma(u_i+b)].
\]

With positive evidence weight and finite original logits, \(0<L''(b)\le N/4\). If \(L'(-1)\ge0\), the unique constrained optimum is −1. If \(L'(1)\le0\), it is +1. Otherwise the unique zero of \(L'\) is interior. Bisection needs at most 41 halvings from \([-1,1]\) for a width ≤\(10^{-12}\). Its midpoint has coefficient error ≤\(5\times10^{-13}\). At an interior optimum the resulting excess historical loss is ≤\(N(5\times10^{-13})^2/8\), at most \(8\times10^{-24}\) nats on 256 rows in exact arithmetic. Floating-point evaluation contributes separate error. With zero evidence all states tie and the incumbent stays.

For grid points \(a<b\), define
\[
 S(a,b)=\frac{1}{b-a}\sum_i w_i[\psi(u_i+b)-\psi(u_i+a)].
\]
Then \(L(b)-L(a)=(b-a)[S(a,b)-T]\). The successive secants strictly increase. A grid coefficient minimizes the raw loss exactly when \(T\) lies between its left and right secants, using an infinite bound at the respective endpoint. Equality gives both adjacent minimizers. In particular, if the nearest grid points on either side of zero are \(-d_-,d_+\), empty minimizes on this tuple exactly when

\[
 S(-d_-,0)\le T\le S(0,d_+).
\]

For empty to minimize across the library, this inequality must hold on every tuple. The negative and positive bounds generally sit at different distances from \(\sum w_i\sigma(u_i)\). Selecting the coefficient nearest the continuous fit can therefore give a different answer. For instance, on 40 rows with \(x_i=z_i=1\) and 30 positives, the zero-score reference is 29.24234 and the two coarse secants are 27.13478 and 31.05213. This history favors a positive coefficient by its derivative. The fitted optimum is \(\log(3)-1=0.0986123\), the coarse optimum is empty and the fine optimum is +0.125.

The registered ranking includes the explicit current coefficient, even when the tuple's new optimum differs from it. Zero on every tuple denotes the same empty function. Grid arms score their finite coefficients. Fitted arms compute a raw bounded optimum for each tuple and compare these full-precision candidates with empty and the incumbent. They round the **total loss** to ten decimal places and retain the incumbent on any tie for best. Other ties go to empty, then to lexicographic tuple and increasing coefficient. A strict rounded improvement can therefore require more evidence than a strict raw loss difference. A loss difference greater than \(10^{-10}\) suffices to separate two rounded totals in exact arithmetic. Refitting the same tuple to a different coefficient is subject to the same confirmation rule as a new tuple. [Numerical ranking and tie contract](../prototype/API.md)

## Population optima on the controlled cube

Write \(h=0.4E+0.65M\), \(U=AB\), \(V=ABC\), and \(p_*=\sigma(h+U-sV)\), where \(s\) is 0, 0.25, 0.625 or 1. Here \(E,M,U,V\) are independent fair signs. For frozen pair \(aW_I\), let \(\alpha=|a|\), and let \(X,Y\) be independent fair signs independent of \(h\). For any eligible nonempty residual product \(W_J\), define \(m_J=E[p_*W_J]\). Its population loss in excess of serving just this anchor is

\[
 F_\alpha(b)-F_\alpha(0)-b m_J,\qquad
 F_\alpha(b)=E[\psi(h+\alpha X+bY)].
\]

The even function \(F_\alpha\) has strictly increasing derivative. The fitted coefficient solves \(F'_\alpha(b)=m_J\) with clipping at the endpoints. For a grid, replace \(T\) in the preceding secant criterion by \(m_J\) and use secants of \(F_\alpha\). This reduction also covers a triple equal to the product of the main coordinate and the frozen pair. Its three signs are dependent, but reversing all three signs makes the two complementary parity classes have the same mean curvature. The other cases follow from independence of distinct characters. [Curvature proof and full-support identifiability](../../round_16/theory/POPULATION.md)

The following results condition on the correctly commissioned unit \(+U\). All gains are **expected nats over empty per fresh 64-row block at the population optimum**. A named-tuple learner still has to estimate its coefficient using arrivals. The pulse uses the medium row for its 16 active blocks, then returns to the stationary row.

| True coefficient | Coarse choice | Fine choice | Fitted choice | Coarse gain | Fine gain | Fitted gain | Best fitted pair and its gain |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | Empty, 0 |
| −0.25 | −0.5 | −0.25 | −0.25 | 0.003276 | 0.369708 | 0.369708 | \(+0.064461\,MC\), 0.024656 |
| −0.625 | −0.5 | −0.5 | −0.625 | 2.181238 | 2.181238 | 2.270653 | \(+0.151373\,MC\), 0.135829 |
| −1 | −1 | −1 | −1 | 5.628487 | 5.628487 | 5.628487 | \(+0.215711\,MC\), 0.275483 |

The coarse-grid excess over truth per row is 0.005725501 on the weak law and 0.001397099 on the medium law. The fitted oracle saves **58.62913** and **14.30630** nats respectively against the coarse oracle over the 10,240 persistent changed rows. Over the 1,024 active pulse rows the saving is **1.43063**. These comparisons give both classes their population minimizers immediately at every change. With frozen true −0.25 versus empty, eight fresh panels have expected cumulative evidence 2.95766 nats if all eight are scored. The coarse −0.5 has only 0.02621. These averages do not give the probability of hitting a boundary before the review stops.

On the true tuple with correct anchor, the magnitude at the first coarse transition is **0.249444369** and the next transition is 0.748328428. The fine grid switches from empty at 0.062491304, then at 0.187473910, 0.374791272 and 0.748328428. At each threshold the adjacent coefficients tie. These numbers solve \(F'_1(s)=[F_1(d_2)-F_1(d_1)]/(d_2-d_1)\). A magnitude of 0.2497 already strictly favors 0.5 even though it is closer to zero. At 0.25 the same preference persists.

**Which other features can help?** After averaging the exogenous sign, the centered truth is odd in the joint signs \((M,U,V)\). Only \(M,U,V,MUV\) can have nonzero nonconstant target moments. The last character equals the pair \(MC\) and has moments +0.011953970, +0.028052534 and +0.039942215 across the three nonzero strengths. Every other triple has a fitted optimum of zero. At a warm anchor on the physical pair \(AB\), its own pair is excluded, so the best fitted pair uses \(MC\) in every active phase. Here the pair catches a nonlinear association generated by the logistic link even though its coefficient in the true logit is zero. No pair residual can give whole-function equality in an active phase. At a warm anchor on another pair or at empty, the fitted pair arm instead optimally chooses \(AB\) itself.

**Effect of a wrong or empty anchor.** For a fixed magnitude \(\alpha\), the optimal fitted triple coefficient depends only on the target moment and \(\alpha\). The frozen sign and identity still affect absolute forecast risk. For weak, medium and full truth the fitted triple coefficients at \(+0.5U\) are −0.220731, −0.552547 and −0.886231. The respective coarse choices are 0, −0.5 and −1. At empty the fitted choices are −0.211705, −0.530026 and −0.850356, with the same three coarse choices. A unit pair with the wrong sign or coordinates permits the correct triple coefficient to minimize risk while retaining an error on the frozen pair. Full-cube equality in any active phase requires both the correct unit anchor and the correct signed triple coefficient.

## Computation and verification

The controlled flat dictionary has 220 physical triples. Coarse scores 881 fixed states including empty, and fine scores 1,761. Continuous fitting uses up to 220 scalar root searches, with 41 bisections plus at most two endpoint derivative evaluations apiece. After fitting it compares up to 220 new coefficients, empty and the previous incumbent. Endpoint solutions avoid interior bisection. A ranking with no valid rows bypasses the fits. For a fixed tuple the likelihood needs only its total weighted oriented outcomes and the weighted histogram of its oriented offsets, with the outcome-dependent additive constant retained when comparing tuples. A fixed synthetic anchor gives at most eight different oriented offsets per tuple. On public inputs the number of distinct offsets can grow with the panel.

The structural bank combines the **probabilities** of all 1,761 fine-grid states. At issue the prototype reads up to four archived vectors of 1,761 losses, adds log prior weights and normalizes. It evaluates eight shifted sigmoid values per row, grouping expert weights by the sign of each triple to form the same mixture. A single best grid coefficient does not describe this mixture's population risk. The fixed warm fitted arm uses the same scalar solution on its weighted warm archive. Search, scoring, discarded shadows and actual issue work are separately charged by the implementation. [Bank and fitting interface](../prototype/API.md)

The checker verifies direct row losses on finite examples, both endpoint choices, secant selection and a rounded incumbent tie. For 220 physical triples with and without row weights it independently checks the coefficients and losses returned by the prototype’s grouped fit. Across all 265 possible anchors and 75,791 legal anchor/residual physical configurations, it explicitly totals conditional Bernoulli loss on all 8,192 full-cube inputs at every grid coefficient and each bounded continuous optimum. It checks the independent full-cube derivative at the fitted coefficient, with the appropriate one-sided inequality at either endpoint. The largest discrepancy in population risk was below \(2.5\times10^{-15}\) nat per row. [Executable checker](check_fit.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_17/theory/check_fit.py
~~~
