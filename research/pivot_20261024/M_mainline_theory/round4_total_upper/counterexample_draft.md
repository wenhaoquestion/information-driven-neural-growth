# M4 counterexample: symmetric polarized six-state total risk

Status: proved analytic counterexample to the uniform fourth-root upper conjecture. The family below is frozen; no parameter tuning or numerical experiment was used. All logarithms are natural. The exact general order remains open.

## 0. Risk notation and a uniform small-centroid expansion

For \(x\in(0,1)\), write
\(h(x)=-x\log x-(1-x)\log(1-x)\). For a partition \(R\), its total risk and excess are

\[
\mathcal R(R)=\sum_{S\in R}p(S)h(\bar q_S),\qquad
H_0=\sum_i p_i h(q_i),\qquad D(R)=\mathcal R(R)-H_0,
\]

where \(p(S)=\sum_{i\in S}p_i\) and \(\bar q_S=\sum_{i\in S}p_iq_i/p(S)\).
The flat total optimum at capacity \(k\) is
\(H_0+F_k=\min_{|R|\le k}\mathcal R(R)\). For two original states,

\[
J_{ij}=(p_i+p_j)h\!\left(\frac{p_iq_i+p_jq_j}{p_i+p_j}\right)
-p_i h(q_i)-p_jh(q_j).
\]

The same definition applies to aggregate cells using their masses and posterior means.
For a coarse partition \(S\) and its fine refinement \(R\), the hierarchy price is

\[
\max\left\{\frac{\mathcal R(S)}{H_0+F_3},
\frac{\mathcal R(R)}{H_0+F_4}\right\},\qquad |S|\le3,\quad |R|\le4,
\]

and \(\tau(X)\) is its minimum over deterministic nested hierarchies.

It is essential to keep the total cell mass in the entropy remainder. Define

\[
\Phi(M,z)=M h(z/M),\qquad 0<z<M.
\]

For every \(M>0\) and \(0<z\le M/2\),

\[
0\le z\{\log(M/z)+1\}-\Phi(M,z)\le z^2/M. \tag{A}
\]

Indeed, with \(t=z/M\), the difference divided by \(M\) equals
\(\sum_{n\ge2}t^n/[n(n-1)]\), which is between zero and
\(t^2/[2(1-t)]\le t^2\). Therefore

\[
\Phi(M,z)=z\log(M/z)+z+O(z^2/M) \tag{B}
\]

with an absolute uniform remainder bound, even when \(M\to0\). In particular the later cells of mass \(w(L+1)\) do not require any fixed-positive-mass assumption.

## 1. Definition and claimed asymptotic

Let \(L\to\infty\), set

\[
w=e^{-L},\qquad v=wL,\qquad \eta=L^{-2},\qquad
\delta=(L\log L)^{-1/2},\qquad \varepsilon=w^2,
\qquad a=\frac{1-2v-2w}{2},
\]

and abbreviate

\[
\sigma_L=\sqrt{\frac{\log L}{L}}.
\]

Then \(\delta\log L=\sigma_L\), \(\delta L=1/\sigma_L\), and the six-state source is

\[
\begin{array}{c|rrrrrr}
\text{state}&A&E&C&D&F&B\\
\text{mass}&a&v&w&w&v&a\\
\text{posterior}&\varepsilon&\eta&\delta&1-\delta&1-\eta&1-\varepsilon.
\end{array} \tag{9}
\]

For all sufficiently large \(L\), the six posteriors are strictly increasing and interior: \(\varepsilon/\eta=L^2e^{-2L}\to0\), \(\eta/\delta=\sqrt{\log L}/L^{3/2}\to0\), and \(\delta\to0\). The masses sum to one, \(a\to1/2\), \(v/w=L>1\), and hence their minimum is exactly \(\gamma=w\), attained by \(C,D\). In particular \(L=\log(1/\gamma)\), as required by the model. The construction exists for every sufficiently small \(\gamma\), by taking \(L=\log(1/\gamma)\). This is not a parameter adjustment of the M3 family: both sides now contain a medium-mass state near the corresponding endpoint, and the optimal fine partition consists of two same-end pairs.

**Theorem.** For (9), the unique flat three-cell and four-cell optima, up to cell labels, are eventually

\[
P=AE\mid CD\mid FB,\qquad Q=A\mid EC\mid DF\mid B,
\]

and the optimal unrestricted deterministic nested \(3/4\) total-risk price satisfies

\[
\boxed{
\tau(X_L)\sim\frac{1}{2+2\log2}\sqrt{\frac{L}{\log L}}.
} \tag{10}
\]

Consequently,

\[
T_6(\gamma)=\Omega\!\left(
\sqrt{\frac{\log(1/\gamma)}{\log\log(1/\gamma)}}\right),
\]

which is asymptotically larger than \(\log^{1/4}(1/\gamma)\). The preexisting \(O(\sqrt{\log(1/\gamma)})\) upper bound still leaves a factor of order \(\sqrt{\log\log(1/\gamma)}\).

## 2. Pair costs: certificate for arbitrary partitions

For two original states, use \(J_{ij}\) for their merge excess as defined in Section 0. Reflection of (9) exchanges \(A\leftrightarrow B\), \(E\leftrightarrow F\), and \(C\leftrightarrow D\). The complete table of fifteen pair costs, grouped by this symmetry, is

\[
\begin{array}{c|c|c}
\text{pair}&\text{reflected pair}&\text{asymptotic cost}\\\hline
AE&FB&w\\
AC&DB&w/\sigma_L\\
AD&CB&wL\\
AF&EB&wL^2\\
AB&AB&\log2\\
EC&DF&w\sigma_L\\
ED&CF&w\log L\\
EF&EF&2wL\log2\\
CD&CD&2w\log2
\end{array} \tag{11}
\]

In this table an entry \(r_L\) means \(J/r_L\to1\).

Here are explicit derivations covering every row. Each use of
\(h(t)=t(\log(1/t)+1)+O(t^2)\) below is an application of the uniform expansion (B), with the total mass displayed or tending to a positive constant.

* For \(AE\), the merged label-one mass is
  \(a\varepsilon+v\eta\sim w/L\), while the total cell mass tends to \(1/2\). The merged entropy is therefore asymptotic to \((w/L)L=w\). The original contributions are \(a h(\varepsilon)=O(w^2L)=o(w)\) and \(v h(\eta)=O(w\log L/L)=o(w)\).
* For \(AC\), the label-one mass is \(a\varepsilon+w\delta\sim w\delta\). Its logarithmic factor is asymptotic to \(L\), so the merged entropy is \(w\delta L=w/\sigma_L\). The original terms are lower order.
* For \(AD\), the label-one mass is \(a\varepsilon+w(1-\delta)\sim w\), so the merged entropy is \(wL\); the original terms are lower order.
* For \(AF\), the label-one mass is \(a\varepsilon+v(1-\eta)\sim v=wL\). Its logarithmic factor is \(L-\log L+O(1)\sim L\), yielding \(wL^2\); the original terms are lower order.
* For \(AB\), equal masses and reflected posteriors give exactly
  \(J_{AB}=2a\{\log2-h(\varepsilon)\}\to\log2\).
* For \(EC\), put
  \[
  b=v+w=w(L+1),\quad z=v\eta+w\delta=w/L+w\delta,\quad q=z/b.
  \]
  Then \(z\sim w\delta\), \(q\sim\delta/L\), and
  \(\log(1/q)\sim(3/2)\log L\). Thus
  \(b h(q)\sim(3/2)w\delta\log L=(3/2)w\sigma_L\).
  More explicitly, (B) has remainder
  \(O(z^2/b)=O(w\delta^2/L)=O(w/(L^2\log L))=o(w\sigma_L)\); its linear term \(z=O(w\delta)\) is also \(o(w\sigma_L)\). This justifies the expansion despite \(b\to0\).
  Also \(w h(\delta)\sim(1/2)w\delta\log L=(1/2)w\sigma_L\), whereas \(v h(\eta)=o(w\sigma_L)\). Subtraction gives \(J_{EC}\sim w\sigma_L\).
* For \(ED\), the merged label-one mass is
  \(z'=v\eta+w(1-\delta)\sim w\), its total mass is \(b\sim wL\), and its centroid is asymptotic to \(1/L\). Expansion (B) has remainder \(O((z')^2/b)=O(w/L)=o(w\log L)\) and linear term \(O(w)=o(w\log L)\). Hence its merged entropy is asymptotic to \(w\log L\). Both original entropy terms are lower order.
* For \(EF\), the equal masses and reflection give
  \(J_{EF}=2v\{\log2-h(\eta)\}\sim2wL\log2\).
* For \(CD\), similarly,
  \(J_{CD}=2w\{\log2-h(\delta)\}\sim2w\log2\).

The following elementary certificate makes the table sufficient for **all** deterministic partitions, including noncontiguous ones. If two states \(i,j\) lie in the same cell of a partition \(R\), then

\[
D(R)\ge J_{ij}. \tag{12}
\]

Indeed, first merge \(i,j\), then merge the resulting aggregate with the other states in that cell, and finally account for all other cells. Every subsequent Jensen gap is nonnegative. This proof also covers cells containing more than two states; no interval restriction is imposed.

## 3. Total baseline and the exact flat optima

The original Bayes baseline is

\[
\begin{aligned}
H_0&=2a h(\varepsilon)+2v h(\eta)+2w h(\delta)\\
&\sim w\sigma_L. \tag{13}
\end{aligned}
\]

The first contribution is \(O(w^2L)\); the second is asymptotic to
\(4w\log L/L=o(w\sigma_L)\); the third is asymptotic to \(w\sigma_L\).

For \(Q=A\mid EC\mid DF\mid B\), (11) and (13) give

\[
\mathcal R(Q)=H_0+J_{EC}+J_{DF}\sim3w\sigma_L=o(w). \tag{14}
\]

Every pair except \(EC\) and \(DF\) has cost at least \((1+o(1))w\), uniformly over this finite pair set. Any partition of the six states into at most four cells that is not \(Q\) must place one such forbidden pair in a common cell: otherwise its only possible nonsingleton cells are \(EC\) and \(DF\), and reaching at most four cells requires both. By (12), every other at-most-four partition has excess at least \((1+o(1))w\). Comparing with (14) proves that \(Q\) is eventually the unique flat optimum and

\[
V=H_0+F_4\sim3w\sigma_L. \tag{15}
\]

For \(P=AE\mid CD\mid FB\), the total risk is

\[
\mathcal R(P)=H_0+J_{AE}+J_{CD}+J_{FB}
\sim c_0w,\qquad c_0=2+2\log2. \tag{16}
\]

Every nonadjacent original pair, in the order \(A,E,C,D,F,B\), has cost \(\omega(w)\) by (11). An at-most-three-cell partition with no nonadjacent pair in any cell has cells of size at most two, with each size-two cell an adjacent pair. Covering all six states then forces three pairs, and the path on six ordered vertices has the unique perfect matching \(AE,CD,FB\). Thus every other at-most-three partition contains a nonadjacent pair and has excess \(\omega(w)\) by (12). This proves eventual uniqueness of \(P\) and

\[
U=H_0+F_3\sim c_0w. \tag{17}
\]

## 4. All possible coarsenings of the optimal fine partition

The four aggregate cells of \(Q\), in order, have masses and centroids

\[
(a,b,b,a),\qquad (\varepsilon,q,1-q,1-\varepsilon),
\quad b=w(L+1),\quad q=\frac{w/L+w\delta}{w(L+1)}\sim\frac{\delta}{L}.
\]

Writing \(H=EC\) and \(K=DF\) only in this subsection, their six pair gaps satisfy

\[
\begin{array}{c|c|c}
\text{aggregate pair}&\text{reflected pair}&\text{asymptotic cost}\\\hline
AH&KB&w/\sigma_L\\
AK&HB&wL^2\\
HK&HK&2wL\log2\\
AB&AB&\log2
\end{array} \tag{18}
\]

For \(AH\), the total mass is exactly \(a+b=1/2\), and its label-one mass is
\(a\varepsilon+z\sim w\delta\). The merged entropy is therefore asymptotic to \(w\delta L=w/\sigma_L\). Its original cell entropies sum to \(O(w\sigma_L)=o(w/\sigma_L)\). For \(AK\), its label-one mass is asymptotic to \(b=wL\), giving merged entropy \(wL^2\); again original contributions are lower order. The remaining two rows follow exactly from reflection:
\(J_{HK}=2b\{\log2-h(q)\}\) and \(J_{AB}=2a\{\log2-h(\varepsilon)\}\).

Any coarsening from four cells to at most three cells contains at least one aggregate pair in a common cell and hence, by the same argument as (12), costs at least the smallest gap in (18). Merging a minimizing pair attains that lower bound. Therefore the minimum extra cost is

\[
\Delta_Q\sim w/\sigma_L. \tag{19}
\]

In particular, preserving \(Q\) and merging either near-anchor pair yields hierarchy price

\[
\max\left\{1,\frac{V+\Delta_Q}{U}\right\}
\sim\frac{1}{c_0\sigma_L}. \tag{20}
\]

## 5. Exhausting all unrestricted hierarchies

Let an arbitrary admissible deterministic nested hierarchy have fine partition \(R\) and coarse partition \(S\).

* If \(R=Q\), nestedness makes \(S\) a coarsening of \(Q\); its price is at least \((V+\Delta_Q)/U\sim1/(c_0\sigma_L)\), attained asymptotically by (20).
* If \(R\ne Q\), the fine-partition certificate from Section 3 gives
  \[
  \frac{\mathcal R(R)}{V}\ge\frac{H_0+(1+o(1))w}{V}
  =\frac{1+o(1)}{3\sigma_L}. \tag{21}
  \]
  This lower bound is uniform over all fine partitions because (11) is a finite pair table.

Since \(c_0=2+2\log2>3\), the leading constant \(1/c_0\) in (20) is strictly less than \(1/3\). Equations (20) and (21) therefore establish (10). This exhausts every deterministic at-most-\(3/4\) hierarchy and never restricts the admissible hierarchy to intervals.

## 6. What this settles and what remains open

The candidate universal fourth-root upper bound is false. The new source proves the stronger general lower bound in Section 1 while leaving the stated Shannon target, six distinct interior posteriors, minimum-mass constraint, total-risk denominators, and unrestricted deterministic nested model unchanged. The family is polarized: \(q\to0\) and \(1-q\to1\), so it lies exactly outside every fixed-\(b<1\) version of the conditional theorem in adversarial_draft.md.

The remaining general-order question is the gap between
\(\Omega(\sqrt{L/\log L})\) and the accepted \(O(\sqrt L)\). Nothing here asserts a matching uniform upper bound for the new lower order.
