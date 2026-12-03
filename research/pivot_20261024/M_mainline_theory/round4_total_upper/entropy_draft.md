# M4 entropy lemmas and their limitation

Analytical draft, 2026-10-25. No numerical experiment. These lemmas do not establish the proposed uniform fourth-root upper bound. The independently checked six-state obstruction is recorded in `review_counterexample_entropy.md`.

All logarithms are natural. Write

\[
h(t)=-t\log t-(1-t)\log(1-t),\qquad
J(a,b;x,y)=(a+b)h\!\left(\frac{ax+by}{a+b}\right)-ah(x)-bh(y).
\]

Here masses are not renormalized: a merge contributes exactly this quantity to total risk.

## 1. A cheap same-pole merge when the outer cell is lighter

If \(0\le x\le y\le1/4\) and \(a\le b\), then

\[
J(a,b;x,y)\le \frac43\,b h(y)
\le \frac43\{ah(x)+bh(y)\}.
\]

Indeed, evaluating the weighted KL objective at the second posterior gives

\[
J(a,b;x,y)\le a\,\mathrm{KL}(\operatorname{Ber}(x)\Vert\operatorname{Ber}(y)).
\]

For fixed \(y\), this KL is convex in \(x\in[0,y]\), so its maximum on that interval is \(-\log(1-y)\). Consequently

\[
J\le-a\log(1-y)\le\frac43ay\le\frac43by\le\frac43bh(y),
\]

where the last inequality follows from \(h(y)\ge y\log(1/y)\ge y\log4\ge y\). Reflection gives the corresponding result for two means in \([3/4,1]\): the merge is cheap when the farther-right cell is lighter.

Thus, for polarized four-cell centroids \(x_1<x_2<1/4<3/4<x_3<x_4\), any failure of a constant-baseline same-pole coarsening bound requires both outer masses to exceed their neighboring inner masses. This is only a necessary condition; it does not rule out a hard hierarchy.

## 2. An extreme-tail merge bound

Suppose \(a,b\ge\gamma\), \(a+b\le1\), and \(x,y\le e^{-\theta}\), where \(\theta>0\). Put \(L=\log(1/\gamma)\). Then

\[
J(a,b;x,y)\le\frac{L+1}{\theta}\{ah(x)+bh(y)\}.
\]

Proof. Put \(M=a+b\), \(U=ax+by\), and \(q=U/M\). The contribution of the positive-label coordinate to the Jensen gap is

\[
ax\log(x/q)+by\log(y/q)
=U\,\mathrm{KL}\!\left((ax/U,by/U)\Vert(a/M,b/M)\right)
\le U\log\frac{M}{\min(a,b)}\le UL.
\]

For the other label, let \(f(t)=(1-t)\log(1-t)\le0\). Its contribution is

\[
af(x)+bf(y)-Mf(q)\le-Mf(q)\le Mq=U.
\]

Finally \(ah(x)+bh(y)\ge ax\log(1/x)+by\log(1/y)\ge\theta U\). Combining the three inequalities proves the claim. Zero coordinates follow by continuity. Reflection gives the right-tail version.

In particular, two centroids in the same \(e^{-\sqrt L}\) tail admit a merge costing at most \((\sqrt L+1/\sqrt L)\) times their total entropy. This is a valid baseline-sensitive improvement in that regime.

## 3. A baseline-only four-cell lemma is false

For comparison, take four masses \(((1-2\gamma)/2,\gamma,\gamma,(1-2\gamma)/2)\) and four posterior probabilities

\[
(\gamma^2,L^{-1},1-L^{-1},1-\gamma^2),\qquad L=\log(1/\gamma).
\]

Their total entropy is \((2+o(1))\gamma\log L/L\), while their cheapest pair merge costs \((1+o(1))\gamma\). Thus the ratio is \((1+o(1))L/(2\log L)\), exceeding \(O(\sqrt L)\). A proof for six-state optimal partitions cannot use a baseline-only assertion for arbitrary four aggregate posteriors.

The six-state construction in the companion review goes further: even allowing the flat-six structure and all alternate compatible hierarchies, the proposed \(O(L^{1/4})\) uniform bound is false.
