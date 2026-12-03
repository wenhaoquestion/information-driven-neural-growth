# M4 adversarial analysis: conditional fourth-root bound and generic merge obstruction

Status: these are valid conditional and obstruction results. The subsequently proved six-state family in [counterexample_draft.md](counterexample_draft.md) **refutes** the proposed uniform fourth-root upper bound, with price of order \(\sqrt{\log(1/\gamma)/\log\log(1/\gamma)}\). The exact general order remains open. All logarithms are natural. No numerical experiment was used.

## 1. Entropy merge notation

Write

\[
h(x)=-x\log x-(1-x)\log(1-x),\qquad
d(x\Vert y)=x\log\frac{x}{y}+(1-x)\log\frac{1-x}{1-y}.
\]

For aggregate cells of masses \(m_i,m_j\) and posterior means \(x_i,x_j\), let

\[
J_{ij}=(m_i+m_j)h\!\left(\frac{m_ix_i+m_jx_j}{m_i+m_j}\right)
-m_ih(x_i)-m_jh(x_j).
\]

This is the increase in total Shannon risk when merging the two cells. It is also the minimum, over a common report \(q\), of
\(m_i d(x_i\Vert q)+m_jd(x_j\Vert q)\). In particular,
\(J_{ij}\le m_jd(x_j\Vert x_i)\).

Let \(L=\log(1/\gamma)\). Every nonempty aggregate cell of a source whose atom masses are at least \(\gamma\) has mass at least \(\gamma\).

## 2. Three-centroid entropy lemma

**Lemma.** Fix \(b\in[1/2,1)\). Suppose

\[
0<x_1\le x_2\le x_3\le b,\qquad x_2\le\tfrac12,
\qquad m_i\ge\gamma,\qquad m_1+m_2+m_3\le1.
\]

Put \(H_i=m_ih(x_i)\), \(H_{12}=H_1+H_2\), and

\[
C_b=\frac12\sqrt{\frac{b}{h(b)}\left(1+\frac{2}{\log2}\right)}.
\]

Then

\[
\boxed{\quad \min\{J_{12},J_{23}\}\le
C_b\sqrt{L+1}\,(H_1+H_2+H_3).\quad}
\]

**Proof.** Set \(s=\log(1/x_2)\ge\log2\), \(M=m_1+m_2\), and
\(z=m_1x_1+m_2x_2\). Since \(z\ge\gamma x_2\) and \(M\le1\),

\[
\log(M/z)\le\log(1/z)\le L+s.
\]

The elementary bound \(h(t)\le t(\log(1/t)+1)\) gives

\[
Mh(z/M)\le z(L+s+1).
\]

On the other hand, \(h(t)\ge t\log(1/t)\), and both \(x_1,x_2\le x_2\), so

\[
H_{12}\ge zs.
\]

Subtracting the latter lower bound in the Jensen gap yields

\[
J_{12}\le z(L+1)\le\frac{L+1}{s}H_{12}. \tag{1}
\]

For the other merge, evaluate the common report at \(x_2\). Using
\(-\log(1-x_2)\le2x_2\) when \(x_2\le1/2\), we obtain

\[
\begin{aligned}
J_{23}
&\le m_3d(x_3\Vert x_2)\\
&=m_3\{-h(x_3)+x_3s-(1-x_3)\log(1-x_2)\}\\
&\le m_3\{x_3s+2x_2\}\\
&\le m_3x_3(s+2).
\end{aligned}
\]

Concavity of \(h\), with \(h(0)=0\), implies
\(h(t)\ge t h(b)/b\) for \(0\le t\le b\). Consequently,

\[
J_{23}\le\frac{b}{h(b)}(s+2)H_3. \tag{2}
\]

Combining (1) and (2), then using \(s\ge\log2\) and
\(\sqrt{H_{12}H_3}\le(H_{12}+H_3)/2\), proves the claim:

\[
\begin{aligned}
\min(J_{12},J_{23})
&\le\sqrt{\frac{b}{h(b)}\frac{(L+1)(s+2)}{s}H_{12}H_3}\\
&\le C_b\sqrt{L+1}\,(H_{12}+H_3).
\end{aligned}
\]

Equal centroid values cause no difficulty; the corresponding merge gap is zero. \(\square\)

## 3. Conditional fourth-root hierarchy theorem

**Theorem.** Consider any source in the M4 model. Suppose it admits a flat optimal partition \(Q\) into four nonempty cells whose posterior centroids, after sorting, satisfy

\[
x_1\le x_2\le x_3\le x_4,
\qquad x_3\le b\quad\text{or}\quad x_2\ge1-b, \tag{3}
\]

for some fixed \(b\in[1/2,1)\). Let

\[
U=H_0+F_3,\qquad V=H_0+F_4.
\]

The optimal unrestricted deterministic nested \(3/4\) total-risk price obeys

\[
\boxed{\quad \tau(X)\le\sqrt{1+C_b\sqrt{L+1}}=O_b(L^{1/4}).\quad} \tag{4}
\]

**Proof of the coarsening step.** First assume \(x_3\le b\). If \(x_2\le1/2\), apply the lemma to cells \(1,2,3\). If \(x_2>1/2\), apply it to reflected cells \(4,3,2\), with centroids
\(1-x_4\le1-x_3\le1-x_2<1/2\le b\). Reflection preserves entropy and Jensen gaps. Either way there is a pair of cells whose merging costs at most
\(C_b\sqrt{L+1}\,V\). If instead \(x_2\ge1-b\), reflect all four cells and apply the case just proved. Thus a coarsening of \(Q\) to three cells has risk at most

\[
KV,\qquad K=1+C_b\sqrt{L+1}. \tag{5}
\]

**Proof of the balance step.** Put \(u=U/V\ge1\). Preserve a coarse flat optimum and refine one of its nonsingleton cells if needed: this gives a hierarchy whose coarse ratio is one and whose fine total risk is at most \(U\). Its price is at most \(u\). Alternatively preserve \(Q\) and use (5) at the coarse level: its price is at most \(\max\{1,K/u\}\). Therefore

\[
\tau(X)\le\min\{u,\max(1,K/u)\}\le\sqrt K.
\]

For the last inequality, use the first hierarchy if \(u\le\sqrt K\), and the second otherwise. Both are admissible unrestricted hierarchies; the argument does not impose interval cells on all admissible hierarchies. \(\square\)

For six distinct interior posteriors, a flat optimum at capacity four has four nonempty cells: any smaller partition has a nonsingleton cell containing unequal posteriors and can be strictly improved by an appropriate split. This is only to justify the four-cell notation; the argument itself uses no restriction on whether the four-cell optimum contains a triple or two pairs.

**Concrete structural consequence.** Take \(b=3/4\). The only configuration not covered by the fixed-constant theorem is

\[
\boxed{x_2<1/4,\qquad x_3>3/4.} \tag{6}
\]

Thus every failure of this particular fourth-root proof must have two optimal fine centroids close to zero and two close to one. If there are multiple fine optima, it is enough that one satisfies (3).

**Instance-dependent version.** Every four-centroid optimum satisfies (3) with

\[
b_* = \max\{1/2,\min(x_3,1-x_2)\}.
\]

Consequently (4) always holds with \(C_{b_*}\). This constant is not uniform as \(b_*\to1\). In the polarized case, put
\(\epsilon_{\rm pol}=\max\{x_2,1-x_3\}\); then \(b_*=1-\epsilon_{\rm pol}\), and
\(C_{b_*}\) grows on the order of
\([\epsilon_{\rm pol}\log(1/\epsilon_{\rm pol})]^{-1/2}\). This records the precise missing endpoint control, rather than establishing the uniform candidate bound.

## 4. A rigorous obstruction to a generic cheap-merge lemma

The following tempting statement is false: every four-cell Bernoulli aggregate source with cell masses at least \(\gamma\) has a pair merge costing \(O(\sqrt{\log(1/\gamma)})\) times its total within-cell entropy.

To see this, let \(L\to\infty\), and set

\[
w=e^{-L}=\gamma,\qquad \delta=L^{-1},\qquad \varepsilon=w^2,
\qquad c=(1-2w)/2.
\]

Take the four states

\[
\begin{array}{c|cccc}
\text{mass}&c&w&w&c\\
\text{posterior}&\varepsilon&\delta&1-\delta&1-\varepsilon.
\end{array}
\]

All posteriors are distinct and interior for sufficiently large \(L\), and all masses are at least \(\gamma\). Their singleton total risk is

\[
H=2c h(\varepsilon)+2w h(\delta)
\sim\frac{2w\log L}{L}. \tag{7}
\]

Here and below use the elementary expansion
\(h(t)=t(\log(1/t)+1)+O(t^2)\) as \(t\downarrow0\).

There are four pair types, with reflection identifying two pairs of types:

1. **A heavy state and the nearer rare state.** Their total mass is exactly \(1/2\), and their label-one mass is
   \(z=cw^2+w/L\sim w/L\). The merged risk is
   \(\tfrac12 h(2z)=z(\log(1/(2z))+1)+O(z^2)\sim w\), while both original entropy contributions are \(o(w)\). Thus
   \(J_{12}=J_{34}\sim w\).
2. **A heavy state and the farther rare state.** Their total mass is again \(1/2\), and, after reflection if needed, their label-one mass is
   \(z=cw^2+w(1-1/L)\sim w\). The merged risk is \(\tfrac12 h(2z)\sim wL\), and the original contributions are \(o(wL)\). Thus
   \(J_{13}=J_{24}\sim wL\).
3. **The two rare states.** Their merged centroid is exactly \(1/2\), giving
   \(J_{23}=2w\{\log2-h(\delta)\}\sim2w\log2\).
4. **The two heavy states.** Their merged centroid is exactly \(1/2\), giving
   \(J_{14}=2c\{\log2-h(\varepsilon)\}\to\log2\).

Since \(2\log2>1\), the cheapest pair merge satisfies

\[
\Delta:=\min_{i<j}J_{ij}\sim w.
\]

Together with (7),

\[
\boxed{\quad \frac{\Delta}{H}\sim\frac{L}{2\log L},\qquad
\frac{\Delta/H}{\sqrt L}\to\infty.\quad} \tag{8}
\]

Because entropy cannot decrease under further coarsening, the optimal reduction from these four singleton cells to at most three cells costs exactly \(\Delta\). Thus even the cheapest such reduction has total-risk inflation
\(1+\Delta/H\sim L/(2\log L)\).

This is an obstruction to the generic coarsening inequality only. It is **not** a counterexample to the uniform six-state nested \(3/4\) fourth-root conjecture. It supplies only four original states, and its optimal three-cell partition directly coarsens its four-cell singleton optimum, so its hierarchy price is exactly one. Making four aggregated centroids difficult to merge is insufficient: a six-state counterexample must also make that fine optimum incompatible with a significantly cheaper three-cell flat optimum.

## 5. Bottleneck identified before constructing the counterexample

The proved theorem controls every six-state source admitting a nonpolarized fine optimum in the sense of (3), with a uniform fourth-root constant when \(b<1\) is fixed. The remaining candidate upper-bound step was to use the original six-state flat-optimum and overlap geometry when every relevant fine optimum is polarized as in (6). Equation (8) shows that such a step cannot be replaced by a statement concerning only the four aggregate masses, centroids, and their entropy. The source now proved in [counterexample_draft.md](counterexample_draft.md) exploits precisely this polarized case and shows that a uniform fourth-root conclusion is false. This paragraph records the historical interface that led to that construction; it is no longer a proposed route to a uniform fourth-root theorem.
