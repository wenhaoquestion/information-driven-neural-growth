# M5: the sharp order of the six-state total-risk hierarchy price

P09-M5-TOTAL-SHARP, 2026-10-25. All logarithms are natural. The four-cell proof strategy was supplied by the coordinator in [SEED_PROOF.md](SEED_PROOF.md); this document gives its complete proof, model interface, and matching-order theorem.

## 1. Main theorem

Let \(T_6(\gamma)\) denote the supremum of the optimal deterministic nested hierarchy price for capacities at most three and four, over all sources with exactly six distinct binary posteriors in \((0,1)\), masses \(p_i\ge\gamma\), and \(\sum_i p_i=1\). Every risk ratio uses the corresponding flat optimal **total** Shannon risk. Arbitrary noncontiguous cells are allowed.

For every admissible \(0<\gamma\le1/6\), set \(L=\log(1/\gamma)\). Then

\[
\boxed{\qquad
T_6(\gamma)\le
\sqrt{1+\frac{L+1}{\log(L+1)}}.
\qquad} \tag{1}
\]

Together with the already accepted M4 lower bound, this proves

\[
\boxed{\qquad
T_6(\gamma)=\Theta\!\left(
\sqrt{\frac{\log(1/\gamma)}{\log\log(1/\gamma)}}\right)
\quad\text{as }\gamma\downarrow0.
\qquad} \tag{2}
\]

More precisely, the proved bounds imply

\[
\frac1{2+2\log2}
\le \liminf_{\gamma\downarrow0}
\frac{T_6(\gamma)}{\sqrt{L/\log L}}
\le \limsup_{\gamma\downarrow0}
\frac{T_6(\gamma)}{\sqrt{L/\log L}}
\le1. \tag{3}
\]

This closes the growth order, not the optimal leading constant or the existence of a normalized limit. No overlap classification, M4 supplementary structural lemma, numerical experiment, or assumption that an optimal partition is contiguous is used in the upper bound.

## 2. Total-risk notation and elementary entropy bounds

Write

\[
h(x)=-x\log x-(1-x)\log(1-x).
\]

For a cell \(S\) of original states, define

\[
m_S=\sum_{i\in S}p_i,\qquad
x_S=\frac{\sum_{i\in S}p_i t_i}{m_S},\qquad
R(S)=m_Sh(x_S).
\]

For a partition \(\Pi\), its total risk is

\[
R(\Pi)=\sum_{S\in\Pi}R(S)=H_0+D(\Pi),
\qquad H_0=\sum_i p_i h(t_i),
\]

where \(D(\Pi)\) is its nonnegative Jensen excess. Define

\[
U=\min_{|\Pi|\le3}R(\Pi)=H_0+F_3,
\qquad V=\min_{|\Pi|\le4}R(\Pi)=H_0+F_4.
\]

Both minima exist because there are finitely many partitions. All posteriors are interior, so \(V>0\). The feasible sets are nested, hence \(U\ge V\).

Writing \(\Pi_4\preceq\Pi_3\) when every fine cell is contained in a coarse cell, the source's hierarchy price is precisely

\[
\tau=\min_{\Pi_4\preceq\Pi_3,\ |\Pi_4|\le4,\ |\Pi_3|\le3}
\max\left\{\frac{R(\Pi_3)}U,\frac{R(\Pi_4)}V\right\}.
\]

For two cells with masses \(a,b\) and posterior means \(x,y\), their merge increment is

\[
J(a,b;x,y)=(a+b)h\!\left(\frac{ax+by}{a+b}\right)-ah(x)-bh(y)\ge0. \tag{4}
\]

It is exactly the increase in total risk on merging those two cells. The masses are not renormalized.

The proof uses the elementary bounds, valid for \(0<x<1\),

\[
x\log(1/x)\le h(x)\le x\{\log(1/x)+1\},
\qquad h(x)\le\log2. \tag{5}
\]

The upper estimate follows from \(-(1-x)\log(1-x)\le x\); the lower follows by dropping the nonnegative second entropy term. Entropy is strictly concave because \(h''(x)=-1/[x(1-x)]<0\). It is symmetric about \(1/2\) and increases on \((0,1/2]\), because \(h'(x)=\log((1-x)/x)\). Therefore, if \(0<t\le1/2\) and \(x\in[t,1-t]\), then \(h(x)\ge h(t)\).

## 3. A four-cell entropy merge lemma

**Lemma.** Let four cells have masses \(m_i\ge\gamma>0\), with \(\sum_{i=1}^4m_i\le1\), and sorted means

\[
0<x_1\le x_2\le x_3\le x_4<1.
\]

Put \(H_i=m_i h(x_i)\), \(H=\sum_{i=1}^4H_i\), and let \(J_{ij}\) be their pair merge increments. With

\[
L=\log(1/\gamma)\ge1,\qquad
t=\frac1{L+1},\qquad
C_L=\frac{L+1}{\log(L+1)}, \tag{6}
\]

one has the finite, non-asymptotic inequality

\[
\boxed{\min\{J_{12},J_{23},J_{34}\}\le C_L H.} \tag{7}
\]

The mass assumptions themselves imply \(\gamma\le1/4\), so the stated condition \(L\ge1\) is automatic whenever four such cells exist.

**Proof: left-tail case.** Suppose \(x_2\le t\). Define

\[
M=m_1+m_2,\qquad z=m_1x_1+m_2x_2,\qquad
s=\log(1/x_2)\ge\log(L+1)>0.
\]

Since \(z\ge m_2x_2\ge\gamma x_2\) and \(M\le1\),

\[
\log(M/z)\le\log(1/z)\le L+s.
\]

Applying (5) to the merged mean gives

\[
Mh(z/M)\le z\{\log(M/z)+1\}\le z(L+s+1). \tag{8}
\]

For the original two cells, both means are at most \(x_2\), so

\[
H_1+H_2
\ge m_1x_1\log(1/x_1)+m_2x_2\log(1/x_2)
\ge zs. \tag{9}
\]

Subtracting this lower bound from the upper bound (8) has the required direction:

\[
\begin{aligned}
J_{12}
&=Mh(z/M)-(H_1+H_2)\\
&\le z(L+s+1)-(H_1+H_2)\\
&\le z(L+1)\\
&\le\frac{L+1}{s}(H_1+H_2)
\le C_L(H_1+H_2)\le C_LH.
\end{aligned} \tag{10}
\]

In particular the term \(zs\) is canceled by the original entropy. The estimate is for the merge **increment**, not just the merged risk.

**Proof: right-tail case.** If \(1-x_3\le t\), reflect the last pair. Its sorted reflected means are \(1-x_4\le1-x_3\le t\), with masses \(m_4,m_3\). The preceding argument applies. Entropy and the merge gap are invariant under reflection, giving

\[
J_{34}\le C_L(H_3+H_4)\le C_LH. \tag{11}
\]

**Proof: middle case.** If neither tail case applies, then

\[
t<x_2\le x_3<1-t.
\]

Thus \(H_2+H_3\ge(m_2+m_3)h(t)\). The merged mean has entropy at most \(\log2\), and subtracting the nonnegative original entropy can only decrease the gap. Therefore

\[
\begin{aligned}
J_{23}
&\le(m_2+m_3)\log2\\
&\le\frac{\log2}{h(t)}(H_2+H_3)\\
&\le(\log2)C_L(H_2+H_3)
\le C_LH.
\end{aligned} \tag{12}
\]

Here \(h(t)\ge t\log(1/t)=\log(L+1)/(L+1)\), and \(\log2<1\). The three cases exhaust all sorted means, including the threshold equalities. This proves (7). Equal means cause no issue; their pair gap is zero. \(\square\)

No positive lower bound on a posterior is needed. Even arbitrarily extreme interior centroids are covered by the tail cases. No assumption that the four selected masses sum to one is needed; the proof uses their original mass scale and only their upper sum bound.

## 4. Applying the lemma to a flat fine optimum

For six distinct original posteriors, an optimal partition at capacity four has exactly four nonempty cells. Indeed, any partition with fewer cells contains a cell with at least two distinct posteriors. Split off the state with the smallest posterior in that cell. Its posterior is strictly smaller than the mean of the remaining states, so strict concavity of h strictly decreases risk. The split still respects the capacity. This contradicts optimality. The same argument gives three nonempty cells for a coarse optimum.

Choose a fine optimum \(Q\). Its four aggregate masses satisfy

\[
m_S\ge\gamma,\qquad \sum_{S\in Q}m_S=1,
\]

because each cell contains at least one original state. Its means are interior. Sorting those means is simply relabeling the four cells and does not assume that their original members form intervals.

Most importantly, the entropy H in the lemma is exactly

\[
H=\sum_{S\in Q}m_Sh(x_S)=R(Q)=V=H_0+F_4. \tag{13}
\]

It is not \(F_4\). Merge the pair supplied by (7), retaining the other two cells. The resulting coarse partition \(Q^-\) is deterministic, has exactly three cells, is coarser than Q, and satisfies

\[
R(Q^-)=V+J\le(1+C_L)V. \tag{14}
\]

This construction applies to an arbitrary fine optimum and allows noncontiguous merged cells.

## 5. The two-hierarchy balance

Set

\[
u=U/V\ge1,\qquad K_L=1+C_L.
\]

There are two admissible deterministic hierarchies.

**Retain the coarse optimum.** Choose a coarse flat optimum P and split one nonsingleton cell to obtain four fine cells \(P^+\). Concavity of entropy gives \(R(P^+)\le U\), so

\[
\max\left\{\frac{R(P)}U,\frac{R(P^+)}V\right\}
\le u. \tag{15}
\]

**Retain the fine optimum.** Use Q and its coarsening \(Q^-\) from (14). Their price is at most

\[
\max\left\{1,\frac{K_LV}{U}\right\}
=\max\{1,K_L/u\}. \tag{16}
\]

The optimal hierarchy can choose either construction. Hence

\[
\tau\le\min\{u,\max(1,K_L/u)\}\le\sqrt{K_L}. \tag{17}
\]

For the last step, use (15) when \(u\le\sqrt{K_L}\); otherwise (16) is at most \(\sqrt{K_L}\), since both 1 and \(K_L/u\) are at most that quantity.

Each chosen pair of levels can be extended to a full deterministic hierarchy by merging below the coarse level and splitting above the fine level. Thus the construction satisfies the same-hierarchy requirement. Exact-capacity constructions are also feasible for at-most capacities. Nothing is assumed about other hierarchies; exhibiting these two possibilities gives a valid upper bound over the full unrestricted class.

Every six-state source has \(\gamma\le1/6\), so \(L\ge\log6>1\). Equation (17) proves the finite bound (1) for every admissible source and hence for its supremum.

## 6. Matching the accepted lower-bound interface

The only lower-bound input is the accepted M4 theorem in [round4_total_upper/THEORY.md](../round4_total_upper/THEORY.md): for every sufficiently large real L it supplies an admissible six-state source with minimum mass exactly \(\gamma=e^{-L}\), under the same deterministic at-most 3/4 total-risk model, with

\[
\tau(X_L)\sim\frac1{2+2\log2}\sqrt{\frac{L}{\log L}}. \tag{18}
\]

This result is used as an established input. Its family, pair certificates, and supplementary structural claims are not rederived or audited here. The exact minimum-mass identity permits choosing \(L=\log(1/\gamma)\) for every sufficiently small gamma, so (18) directly lower-bounds \(T_6(\gamma)\), rather than only a sparse subsequence or a differently normalized source.

On the upper side,

\[
\frac{1+(L+1)/\log(L+1)}{L/\log L}
=\frac{\log L}{L}
 +\frac{L+1}{L}\frac{\log L}{\log(L+1)}
\longrightarrow1. \tag{19}
\]

Combining (18)–(19) with (1) proves (2) and (3). The prior fourth-root proposal remains false; the correct general order includes the larger \(\sqrt{L/\log L}\) growth established here.

## 7. Why a three-cell fine level is different

The lemma needs four cells: after excluding a pair in either tail, it leaves **two** middle means, \(x_2,x_3\), that can be merged. With only three cells the same exclusion can leave just one middle mean. There is then no middle pair.

The following short example shows that this is a substantive boundary. Let \(w=e^{-L}\), \(a=(1-w)/2\), and take three aggregate atoms with masses

\[
(a,w,a),\qquad\text{means }(w^2,1/2,1-w^2).
\]

Their within-cell entropy is

\[
H=2a h(w^2)+w\log2\sim w\log2.
\]

A near pair has mass \(a+w\to1/2\) and label mass \(aw^2+w/2\sim w/2\). The elementary expansion
\(Mh(z/M)=z\log(M/z)+z+O(z^2/M)\), here with mass bounded away from zero, gives its merged risk \(\sim wL/2\). Its original entropy is \(O(w)\), so the gap is also \(\sim wL/2\). Reflection gives the other near pair, whereas the endpoint pair gap tends to \(\log2\). Consequently

\[
\frac{\min_{i<j}J_{ij}}H\sim\frac{L}{2\log2}, \tag{20}
\]

which exceeds every constant times \(L/\log L\). Thus the four-cell merge lemma has no analogous three-cell bound of this order. This is a boundary example for the merge lemma, not a new hierarchy lower-bound theorem.

The original Phase4 adjacent capacities 2/3 have only three cells at the fine level. Therefore the current four-cell proof cannot be applied there and does not conflict with the accepted square-root-logarithmic result for that setting. We do not reprove that earlier result.

## 8. Direct upper-only adjacent-capacity corollary

Let a finite binary source have n distinct interior posteriors, masses at least gamma, and let \(k\ge3\) with \(k+1\le n\). Consider the same unrestricted deterministic total-risk hierarchy objective at adjacent capacities \(k,k+1\).

A flat fine optimum has exactly \(k+1\ge4\) cells by the splitting argument. Select any four of them. Their masses remain at least gamma and their sum is at most one. Apply (7) to these four, with their original masses, and write \(H_{\rm sel}\) for their entropy sum. Because \(H_{\rm sel}\le V\), the merge has cost at most \(C_LV\). It reduces the fine partition by exactly one cell, giving capacity k and risk at most \((1+C_L)V\).

The same coarse-retaining construction and balance then prove

\[
\tau_{k,k+1}\le\sqrt{1+\frac{L+1}{\log(L+1)}}. \tag{21}
\]

If \(n\le k\), both levels may use all singleton cells and the price is one. This corollary is an upper bound only. We do not claim matching lower bounds at other capacities or state counts; M4 supplies such a bound specifically for six states at 3/4.

## 9. What is closed and what is not

Closed: the six-state minimum-mass worst-case total-risk growth order at deterministic adjacent capacities 3/4, including arbitrary noncontiguous cells and the Bayes baseline. Equation (1) is a finite-gamma bound, and (2) is the matched asymptotic order.

Not claimed: the optimal leading constant, convergence of the normalized envelope, matching lower bounds for every higher capacity, a result for excess-risk denominators obtained by dropping H0, other losses or random hierarchies, nonvanishing absolute-risk losses, or trainable-network performance. Internal proof checks do not establish external originality.

One concrete next question is whether a **single hierarchy simultaneously evaluated at capacities 3, 4, and 5**, in the same six-state model, retains the worst-case order \(\sqrt{L/\log L}\). The accepted 3/4 lower bound still applies to this stricter objective, but independently choosing good hierarchies for two adjacent pairs does not ensure a common middle partition. The new two-level proof therefore does not settle the upper side. This multilevel compatibility question is not investigated in the present batch.

## 10. Provenance and verification

- The coordinator's [SEED_PROOF.md](SEED_PROOF.md) supplied the threshold choice, four-cell case split, and hierarchy balance.
- The entropy inequalities and concavity facts used in the upper bound are elementary and are explicitly derived in Sections 2–3.
- M4's accepted counterexample theorem supplies (18) only. M4's unaccepted supplementary overlap reduction is not a dependency. M1, M2, and M3 are not needed to prove the new upper bound.
- [entropy_check.md](entropy_check.md), [hierarchy_check.md](hierarchy_check.md), and [scope_check.md](scope_check.md) independently examine the inequality, deterministic hierarchy interface, and edge cases. No blocking flaw was found.
- No numerical or training run, installation, upload, paid action, or old-certificate recomputation occurred. All new work is confined to round5_total_sharp.
