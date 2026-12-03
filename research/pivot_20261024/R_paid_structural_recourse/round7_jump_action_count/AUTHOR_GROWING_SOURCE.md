# R7 participating author: a growing alternating source

P09-R7-JUMP-ACTION-COUNT · author construction · 2026-10-27.

This is participating-author work, not an independent review. It consolidates the construction already in progress when the human finish-current-batches-then-pause instruction arrived. No successor direction, numerical evaluation, parameter scan, simulation, training, external search, installation, payment, upload, or user-chat action was performed. The live STOP file was initially absent; its later active `finish_current_batches_then_pause` contents were read before this consolidation. Only this author file is changed.

## 1. Claim and exact quantifiers

There is a recursively specified family of normalized, strictly ordered, positive, interior binary Shannon sources with

\[
N=2a\longrightarrow\infty,\qquad a\ge3,
\]

such that the unique exact interval optima at capacities \(a\) and \(a+1\) are

\[
P_a=12\mid34\mid\cdots\mid(2a-1)(2a),
\]

\[
Q_{a+1}=1\mid23\mid45\mid\cdots\mid(2a-2)(2a-1)\mid2a,
\tag{1}
\]

and

\[
U_{a+1}<U_a/2.
\tag{2}
\]

The accepted flat-report intervalization theorem identifies these exact interval values with the original unrestricted deterministic at-most values. Uniqueness here means uniqueness within the finite sets \(O_a,O_{a+1}\), which are precisely the endpoint sets used by the frozen question; uniqueness among unrestricted noninterval representations is neither needed nor asserted.

The adjacent target is automatically the first strict-half capacity. The two cut sets in (1) are disjoint. Consequently every ordered injection, and therefore every truly minimum-cost ordered injection, moves all \(a-1\) old tokens.

For completeness the unique target meets the required mass condition directly. The two injections from even cuts to their left or right odd neighbors have costs

\[
L=\sum_{i=1}^{a-1}m_{2i},\qquad
R=\sum_{i=1}^{a-1}m_{2i+1},\qquad L+R=\beta.
\]

Hence \(D(P_a,Q_{a+1})\le\min(L,R)\le\beta/2\). These are only cost certificates; the frozen execution still uses a genuine minimum injection. Since \(O_{a+1}=\{Q_{a+1}\}\), they cover the entire outer qualified-target set, and disjointness covers all of its minimum injections. Thus

\[
\boxed{J_{\rm jump}(P_a;a,a+1)=a-1,\qquad
\frac{J_{\rm jump}}{(a+1)-a}=a-1\longrightarrow\infty.}
\tag{3}
\]

The main proof obligation is the real-source extension below; an alternating abstract cut pattern alone would not suffice.

## 2. Four-atom seed, with all interval competitors checked

Use the seed only to start induction; the reported legal family starts after its first extension and therefore has \(N\ge6\). For \(\varepsilon>0\) sufficiently small set

\[
\mu_1=\mu_4=(1-2\varepsilon)/2,\quad
\mu_2=\mu_3=\varepsilon,
\]

\[
t_1=\varepsilon^2,\quad t_2=1/4,\quad
t_3=3/4,\quad t_4=1-\varepsilon^2.
\tag{4}
\]

All masses are positive, sum to one, and the posteriors are strictly increasing and interior. Write \(H_i=\mu_i h(t_i)\), and \(r(A)\) for the unnormalized TOTAL entropy of a cell.

The elementary rare-class formula

\[
Mh(z/M)=z\bigl[\log(M/z)+1\bigr]+O(z^2/M)
\quad(z/M\to0)
\tag{5}
\]

gives the following complete list for two interval cells, with \(L=\log(1/\varepsilon)\):

| Cut | Exact risk | Asymptotic risk |
|---|---|---|
| 1 | \(H_1+r(234)\) | \(\varepsilon L(1+o(1))\) |
| 2 | \(r(12)+r(34)\) | \(\tfrac12\varepsilon L(1+o(1))\) |
| 3 | \(r(123)+H_4\) | \(\varepsilon L(1+o(1))\) |

For example, the minority mass in 12 is \(\varepsilon/4+O(\varepsilon^2)\); that in 234 is \(\varepsilon+O(\varepsilon^2)\). Reflection gives the other entries. The strict limiting gaps prove the unique two-cell optimum is \(P_2=12\mid34\).

Every exact three-cell interval partition merges exactly one adjacent pair. Its complete list is:

| Nonsingleton pair | Exact risk | Asymptotic risk |
|---|---|---|
| 12 | \(r(12)+H_3+H_4\) | \(\tfrac14\varepsilon L(1+o(1))\) |
| 23 | \(H_1+r(23)+H_4\) | \(2\varepsilon\log2+o(\varepsilon)\) |
| 34 | \(H_1+H_2+r(34)\) | \(\tfrac14\varepsilon L(1+o(1))\) |

Here \(r(23)=2\varepsilon\log2\) exactly, and \(H_1+H_4=O(\varepsilon^2L)=o(\varepsilon)\). Thus \(Q_3=1\mid23\mid4\) is uniquely optimal and \(U_3/U_2\to0\). In particular (2) holds for small enough positive \(\varepsilon\). Its first-cell mean \(q_Q=t_1\) is strictly below the first-cell mean \(q_P\) of 12. All quantities retain the singleton entropy baseline; no excess-risk ratio is used.

## 3. Two-atom extension lemma

Suppose a finite normalized legal source has \(n\) atoms \((\mu_i,t_i)\). Suppose its unique exact interval optima \(P\in O_k\) and \(Q\in O_{k+1}\) obey

\[
U_{k+1}<U_k/2,\qquad q_Q<q_P,
\tag{6}
\]

where \(q_P,q_Q\) are the means of their first cells. Here \(2\le k<k+1\le n-1\), as in every induction step. Put

\[
\kappa(q)=-\log(1-q),\qquad
c=\frac{\kappa(q_P)+\kappa(q_Q)}2.
\tag{7}
\]

Then \(0<\kappa(q_Q)<c<\kappa(q_P)\). Choose a fixed \(\lambda>0\) sufficiently small, and subsequently choose \(v>0\) sufficiently small with \(\lambda\) held fixed. Define the new source by prepending

\[
\begin{array}{c|c|c}
\text{new index}&\text{mass}&\text{posterior}\\ \hline
1&1-\lambda-v&v^2\\
2&v&c/\log(1/v)\\
i+2&\lambda\mu_i&t_i\quad(1\le i\le n).
\end{array}
\tag{8}
\]

For small enough \(v\),

\[
0<v^2<c/\log(1/v)<t_1,
\]

so this is a positive normalized strictly ordered interior source.

**Extension conclusion.** At capacities \(k+1\) and \(k+2\), respectively, its unique exact interval optima are:

* \(P'\): the new pair 12, followed by the unchanged old partition \(P\);
* \(Q'\): new atom 1 singleton, with new atom 2 attached to the old first cell of \(Q\), followed by the other old cells of \(Q\).

They satisfy \(R(Q')<R(P')/2\), and their first-cell means again satisfy \(q_{Q'}<q_{P'}\).

### 3.1. The large first-cell barrier: choose lambda first

Any first cell meeting an old atom contains old atom 1. Its entropy is at least the entropy of the two-atom subset consisting of new atom 1 and old atom 1. This uses \(r(A\cup B)\ge r(A)+r(B)\ge r(A)\), valid by entropy concavity and nonnegativity.

Let \(A=\mu_1t_1>0\). One explicit sufficient fixed choice is

\[
\lambda=\exp\{-4-4\log2/A\}.
\tag{9}
\]

At \(v=0\), the subset in question has mass \(M=1-\lambda+\lambda\mu_1>1/2\) and positive-class mass \(z=\lambda A\). Since \(Mh(z/M)\ge z\log(M/z)\), its risk is at least

\[
\lambda A\bigl[\log(1/\lambda)-\log2-\log A\bigr]
>4\lambda\log2.
\tag{10}
\]

The strict inequality follows from (9), \(0<A<1\), and \(4-\log2-\log A>0\). By continuity, for all sufficiently small positive \(v\) this subset risk remains greater than \(2\lambda\log2\). Meanwhile the candidate \(P'\) has risk at most \(\lambda\log2+o(1)\), and so does the analogous pair-prepending candidate at capacity \(k+2\). Thus a first cell reaching any old atom is excluded at both relevant capacities. The point \(v=0\) is only a limit used to prove a strict inequality for positive parameters; it is not a member of the source family.

This step must precede the \(v\to0\) step. It does not assume uniformity in changing \(\lambda\), nor replace a positive source by a zero-mass one.

### 3.2. Exhaustion of the remaining partitions

Consider either new capacity \(s+1\), for \(s=k\) or \(s=k+1\). After the first-cell barrier, every exact interval partition is in one of the following three types:

1. **Pair type:** first cell is exactly new 12, followed by an exact \(s\)-cell partition \(T\) of the old source.
2. **Attachment type:** new atom 1 is singleton, and new atom 2 joins the first cell of an exact \(s\)-cell old partition \(T\).
3. **Two-singleton type:** both new atoms are singletons, followed by an exact \(s-1\)-cell old partition.

This list is exhaustive: if the first cell is not singleton, its only remaining possibility is 12; if it is singleton, the cell beginning at new atom 2 either ends there or includes a nonempty initial old interval.

For pair type, the unique best old partition is the unique old optimum at \(s\). For attachment type, every fixed old partition \(T\) has risk tending to \(\lambda R(T)\) as \(v\to0\). There are finitely many old exact-\(s\) interval partitions, and every nonoptimal one has a strictly positive gap from the unique optimum. Therefore for all sufficiently small \(v\), simultaneously for \(s=k,k+1\), the unique best attachment type uses the same old optimum. This is a finite strict-gap argument; it is not a uniform-in-\(n\) asymptotic assertion.

Two-singleton type has risk at least \(\lambda U_{s-1}\). Strict posterior order permits a strict split, so \(U_{s-1}>U_s\). The pair candidate tends to \(\lambda U_s\), excluding all two-singleton candidates for sufficiently small \(v\).

Thus the only remaining comparison at each capacity is the pair and attachment candidate built from its unique old optimum.

### 3.3. The strict switch between pair and attachment

Let \(F(v)\) be the entropy of the new pair. Its total mass is exactly \(1-\lambda\), and its positive-class mass is

\[
z_v=(1-\lambda-v)v^2+\frac{cv}{\log(1/v)}.
\]

Formula (5), with fixed \(\lambda\), gives

\[
\boxed{F(v)/v\longrightarrow c.}
\tag{11}
\]

Indeed \(z_v/v\sim c/\log(1/v)\) and \(\log(1/z_v)/\log(1/v)\to1\). The new atom 1 singleton entropy satisfies

\[
H_{\rm new,1}(v)=(1-\lambda-v)h(v^2)=o(v).
\tag{12}
\]

For an old first cell of original mass \(w>0\) and mean \(q\in(0,1)\), attaching new atom 2 changes its risk by

\[
\delta_q(v)=(\lambda w+v)
h\!\left(\frac{\lambda wq+vc/\log(1/v)}{\lambda w+v}\right)
-\lambda wh(q).
\]

Differentiability of the entropy perspective at fixed positive \(\lambda w\), or its first-order Taylor formula, gives

\[
\delta_q(v)
=v\left[-x_v\log q-(1-x_v)\log(1-q)\right]+o(v),
\qquad x_v=c/\log(1/v),
\]

and hence

\[
\boxed{\delta_q(v)/v\longrightarrow\kappa(q).}
\tag{13}
\]

No vanishing denominator is hidden in this derivative: the old source and then \(\lambda\) were fixed before letting \(v\) tend to zero.

At new capacity \(k+1\), the pair and attachment risks are respectively

\[
\lambda U_k+cv+o(v),\qquad
\lambda U_k+\kappa(q_P)v+o(v).
\]

Because \(c<\kappa(q_P)\), the pair candidate \(P'\) uniquely wins. At new capacity \(k+2\), the corresponding risks are

\[
\lambda U_{k+1}+cv+o(v),\qquad
\lambda U_{k+1}+\kappa(q_Q)v+o(v).
\]

Because \(\kappa(q_Q)<c\), the attachment candidate \(Q'\) uniquely wins. Sections 3.1–3.2 have already excluded all other candidates, so these are unique global interval optima.

The old strict-half margin is positive. Therefore

\[
R(P')/2-R(Q')
=\lambda(U_k/2-U_{k+1})+O(v)>0
\]

for sufficiently small positive \(v\). Finally the first cell of \(Q'\) is singleton new 1 with mean \(v^2\), whereas the first cell of \(P'\) is the positive-mass mixture of posteriors \(v^2\) and \(c/\log(1/v)>v^2\). Thus \(q_{Q'}<q_{P'}\) strictly. This proves every assertion of the extension lemma.

## 4. Iteration and a deterministic parameter prescription

Start with the seed (4) at a sufficiently small fixed positive \(\varepsilon\). Apply the extension lemma successively. Each application adds two original indivisible atoms and one cell to both relevant capacities. It sends old cuts \(p\) to \(p+2\), prepends cut 2 to \(P\), and prepends cut 1 to \(Q\). Consequently the even/odd patterns (1) hold by induction. The new first means meet the hypothesis for the next extension, so this is an unbounded finite-source induction, not a fixed-\(N\) parameter limit.

The asymptotic proof permits a deterministic exact-real specification, if a single canonical member for every even \(N\) is wanted. It is useful to distinguish this prescription from a claim of efficient or numerically executed parameter selection:

1. Take \(\varepsilon=e^{-B}\), where \(B\) is the least integer at least 2 for which the source (4) is legal, the exact risks in the two complete seed tables make cut 2 and pair 23 uniquely optimal, and \(2R(Q_3)<R(P_2)\).
2. At each step compute \(c\) from the explicit first-cell means by (7), and set \(\lambda\) by the closed formula (9).
3. Take \(v=e^{-T}\), where \(T\) is the least integer at least 2 for which (8) is legal, its stated \(P',Q'\) have strictly smaller elementary entropy sums than every other interval cut mask at their two capacities, and \(2R(Q')<R(P')\).

All predicates here are finite explicitly given elementary expressions: for a cut mask use

\[
\sum_{(l,r]\text{ a cell}}
\left(\sum_{i=l+1}^r m_i\right)
h\!\left(\frac{\sum_{i=l+1}^r m_ix_i}
{\sum_{i=l+1}^r m_i}\right).
\]

The seed limits and extension lemma prove these sets of integers are nonempty before the least-integer prescription is invoked. Thus the prescription is not an assumption that desired optima exist. It supplies one fully determined recursively specified real source for each \(N\); a closed expression with a uniform elementary threshold in \(N\) is not claimed. No such integer search, risk table evaluation, or numerical scan was actually run in this work. Exact comparison complexity, source description and precision costs are separate and may be very large.

The first reported member is the first extension: \(N=6,a=3,b=4\). All reported members satisfy \(2\le a\le N-2\), \(a<b\le N-1\), positive masses, strict interior posterior order, normalization, and \(H_0>0\).

## 5. Failed preliminary idea and retained correction

The initial attempt used equal-scale gaps to make coarse adjacent pairs and shifted fine pairs optimal. It did not certify a source: cheap shifted pairs together with one triple can defeat the proposed coarse matching, and a roughly uniform total entropy baseline does not support a high-capacity strict half. No equal-scale candidate is claimed.

The successful extension resolves that obstacle through a sequential hierarchy. First \(\lambda\) makes any cell connecting the new heavy first atom to an old atom too costly. Then \(v\) is much smaller still, so all old strict finite optimum gaps persist. The small new middle posterior is chosen to put the pair's coefficient \(c\) strictly between the two attachment coefficients \(\kappa(q_Q),\kappa(q_P)\). The total old half margin survives because the perturbation is \(o(\lambda)\), while the sign of a difference of order \(v\) decides the extra boundary shift. Treating these two parameter choices as an unspecified simultaneous limit would leave a real gap; the proof deliberately fixes them in order.

During drafting the claimed first-cell barrier was made quantitative with (9)–(10), and the classification explicitly retained the two-singleton case. These are author consolidation details before formal review, not an erased failure or a second formal review. No gate construction or other new research direction was pursued after the pause instruction.

## 6. Scope and resources

Equation (3), if accepted, negates only the frozen universal \(C(b-a)\) guarantee for a fixed old exact optimum, qualified exact target and true minimum injection. It does not negate paths using nonminimum injections, larger single-jump mass, or arbitrary factor-2 outputs. Nor is it a lower bound for a shared anchor list starting at 2, or for the R5 full-path mass infimum. Here even the old optimum is unique at the constructed capacity, but no claim is made that that capacity must occur as an anchor of every trajectory from capacity 2.

The mass certificate is fully consistent with R6: the many compulsory moved tokens cross very small masses. On the frozen reconstruction each is one nontrivial E; there remains one S because \(b-a=1\). The true before/merge/after risk reporting, buffer residence, permanent token identities, original new-stage denominators, and separate exact-source/optimum/injection/precision costs remain those of the accepted protocol. No transient-quality estimate, cheap computation claim, or training claim follows from this endpoint construction.

All work was analytic. External originality, whole-history final review, and actual neural-network quality, scale, or total-cost benefit were not established. This author stops after current-batch consolidation as instructed; the parent controls the already permitted unique formal review and final intake.
