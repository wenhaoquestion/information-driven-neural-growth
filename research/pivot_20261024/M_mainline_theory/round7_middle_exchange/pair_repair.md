# M7: a local exchange theorem eliminating flat-four/five incompatibility from the hard band

2026-10-25. Pure analysis. This note proves the local assertions needed here rather than invoking the stronger M6 flat-four/five classification as a black box. Only this new file was written; no M4–M6 certificate was rerun or re-audited.

Status update: the five-cell continuation interface identified below has now been proved in [greedy_draft.md](greedy_draft.md) and independently verified in [greedy_check.md](greedy_check.md). Together with this note's exchange theorem, it gives the uniform bound tau345<=sqrt(8K), matching the accepted lower order. Section 6 retains the earlier gap as the historical interface that was subsequently resolved.

## 1. Model and main result

Keep the six-state binary Shannon model, with positive masses p_i>=gamma summing to one and distinct interior posterior probabilities. For a cell S let

\[
R(S)=p(S)h(\bar t_S),\qquad
h(t)=-t\log t-(1-t)\log(1-t),
\]

\[
H_0=\sum_i p_i h(t_i),\qquad
D(S)=R(S)-\sum_{i\in S}p_i h(t_i),\qquad
d_{ij}=D(\{i,j\}),\quad d_* =\min_{i<j}d_{ij}.
\]

Let U3,U4,U5 be the flat optimal **total** risks at at-most capacities 3,4,5. Put

\[
u=U_3/U_4\ge1,\qquad v=U_4/U_5\ge1,
\qquad C=\frac{L+1}{\log(L+1)},\quad K=1+C,
\quad L=\log(1/\gamma).
\]

An exact-five partition retains one original pair, so U5=H0+d*. A flat-five optimum refines a flat-four optimum exactly when some flat-four optimum contains a globally cheapest original pair.

**Main conditional theorem.** Suppose there do not exist nested flat-four and flat-five optima. Then there is a single deterministic exact 3/4/5 hierarchy whose price is at most

\[
\boxed{\tau_{345}\le\max\{u,v\}.} \tag{1}
\]

Combining this with the accepted M6 complete-chain constructions gives the finite uniform bound

\[
\boxed{\tau_{345}\le\sqrt K} \tag{2}
\]

for every source satisfying that incompatibility condition. Thus a source remaining in the unresolved scalar hard band can be restricted to the opposite case: **some flat-four and flat-five optima are already compatible**. The difficulty then concerns their connection to a competitive coarse level, not an unavoidable conflict between their two flat optima.

The proof actually establishes a slightly more local sufficient condition for (1): a flat-four optimum consisting of two contiguous pairs immediately flanking a globally cheapest pair. No uniqueness assumption is required for that local theorem.

## 2. Necessary local facts, proved here

Order the original posteriors as t1<...<t6. Write the two-atom Jensen gap as

\[
J(a,b;x,y)=(a+b)h\!\left(\frac{ax+by}{a+b}\right)-ah(x)-bh(y).
\]

### A globally cheapest pair is adjacent

Take x<y<z with positive masses a,b,c and set q=(ax+cz)/(a+c). Binary KL gives

\[
J(a,c;x,z)=a\,d(x\Vert q)+c\,d(z\Vert q).
\]

If y<=q, evaluation of the x,y merge at report y and monotonicity of d(x||r) for r>x imply

\[
J(a,b;x,y)\le a\,d(x\Vert y)
\le a\,d(x\Vert q)<J(a,c;x,z).
\]

The last inequality is strict because z!=q. If y>=q, evaluation of the y,z merge at report y similarly gives

\[
J(b,c;y,z)\le c\,d(z\Vert y)
\le c\,d(z\Vert q)<J(a,c;x,z).
\]

Here \(\partial_r d(x\Vert r)=(r-x)/(r(1-r))\). Hence any nonadjacent pair has a strictly cheaper pair using an intervening point; every global minimizer is adjacent, regardless of the masses.

### Monotonicity and removing an endpoint

For x<z and \(\mu=(mx+nz)/(m+n)\), direct differentiation yields

\[
\partial_m J(m,n;x,z)=d(x\Vert\mu)>0,
\quad \partial_n J(m,n;x,z)=d(z\Vert\mu)>0,
\]

\[
\partial_xJ=m[h'(\mu)-h'(x)]<0,
\qquad \partial_zJ=n[h'(\mu)-h'(z)]>0.
\]

Thus increasing either endpoint mass or increasing endpoint separation increases its gap.

In an ordered cell S={i1<...<ir}, removing its leftmost atom has risk reduction

\[
D(S)-D(S\setminus\{i_1\})
=J(p_{i_1},p(S\setminus\{i_1\});t_{i_1},\bar t_{S\setminus\{i_1\}})
\ge d_{i_1i_2}\ge d_* . \tag{3}
\]

The first comparison uses both the larger remaining mass and the remaining mean at least t_i2. The right-endpoint statement follows by reflection. It does not require the cell to be contiguous in the full source order.

For three ordered distinct points a<b<c, merging a,b first gives, strictly,

\[
D(abc)=d_{ab}+J(p_a+p_b,p_c;\bar t_{ab},t_c)
>d_{ab}+d_{bc}. \tag{4}
\]

Indeed the aggregate left mass is larger than p_b and its mean is smaller than t_b. This supplies the three-point inequality needed below without assuming an unproved overlap or Monge classification.

### A contiguous flat optimum can be selected

For k=3 or 4, a flat optimum has exactly k nonempty cells: otherwise split off the smallest-posterior atom of a nonsingleton cell. Strict concavity of h lowers risk within the capacity.

Two distinct cells cannot have equal centroids in an optimum. Merging equal-centroid cells would preserve risk, after which a strict split would improve the result within the original capacity. Fix the therefore-distinct reports of an optimum. Every atom must minimize its KL distance among those reports; otherwise reassignment with fixed reports followed by refitting would strictly reduce total risk. For q1<q2,

\[
d(t\Vert q_1)-d(t\Vert q_2)
=t\log(q_2/q_1)+(1-t)\log((1-q_2)/(1-q_1))
\]

is strictly increasing in t. A smaller atom cannot prefer the larger report while a larger atom prefers the smaller report, even allowing equality at a single boundary. Thus the report cells are contiguous. In particular we may select contiguous P3 and Q4 flat optima. This is only a construction fact; the allowed hierarchy class remains unrestricted.

## 3. The local flanking-pair exchange theorem

**Lemma.** Suppose a flat-four optimum Q has the two nonsingleton cells {a,b} and {c,d}, where a,b,c,d are four consecutive original states in that order, and e={b,c} is globally cheapest. Its other two cells are singleton atoms. Then either

1. a flat-three optimum P' contains e, and there is a complete chain of price at most u; or
2. Q refines a flat-three optimum P, and there is a complete chain of price at most v.

In particular (1) holds.

**Proof.** Choose a contiguous flat-three optimum P. If b,c already lie in one P-cell, P contains e. The exact-five partition retaining e and splitting all other atoms refines P. Insert a four-cell partition between them by merging suitable whole fine cells inside P. Its risk is at most U3. Thus the three ratios are respectively 1, at most u, and 1, proving the first branch.

Otherwise b,c belong to the two P-cells bordering their cut. If b is a singleton and the c-cell T has at least two atoms, replace {b},T by {b,c},T\{c}. Contiguity makes c the leftmost atom of T. By (3), splitting c from T reduces risk by at least d*, while merging b,c increases it by exactly d*. The new three-cell partition P' has risk at most U3, so it is flat optimal and contains e. The symmetric case where c is singleton is identical.

For completeness, if both b and c were singleton cells, first merge them and then split an endpoint from a nonsingleton third cell. The latter split saves at least d* by (3), so again one obtains an optimal three-cell partition containing e. In the present contiguous flanking configuration both-singleton placement is in fact impossible because original atoms occur on both sides of e, but the argument does not need that observation.

The only remaining case is that neither endpoint is a singleton in P. Since P is contiguous and cuts between b and c, the P-cell ending at b includes its immediate predecessor a; the P-cell starting at c includes its immediate successor d. Therefore both Q pairs lie inside P-cells. Q's remaining cells are singleton atoms, so Q refines P. Keep P and Q, and refine Q to five by retaining its cheapest internal original pair. That refinement has risk at most R(Q)=U4. The coarse and middle ratios are one, and the fine ratio is at most v. This proves the second branch. Each branch is one deterministic complete hierarchy; no independently selected pairwise hierarchies are joined. \(\square\)

## 4. Why the no-nested-flat-four/five condition implies the local lemma

This subsection proves only the reduction required for (1), without claiming a general uniqueness classification.

Assume no flat-five optimum refines any flat-four optimum. Choose a contiguous flat-four optimum Q and any globally cheapest pair e. By the assumption, e is not contained in a Q-cell. Q has either one triple or two disjoint pairs.

If Q has a contiguous triple abc, adjacency of e implies e is either disjoint from the triple or touches one of its endpoints. It cannot touch only its middle point, because an adjacent partner would be one of the two other triple atoms.

- If e is disjoint, keep the cheaper of ab,bc as a pair of cost r and replace the triple by that pair and e. Equation (4) gives
  \(D(abc)>d_{ab}+d_{bc}\ge r+d_*\), a strict improvement at capacity four.
- If e touches endpoint a, replace the triple by e and bc. Equation (4) gives \(D(abc)>d_{ab}+d_{bc}\ge d_*+d_{bc}\), again a strict improvement. The other endpoint is symmetric.

Both contradict flat optimality. Therefore Q has two pairs f,g. If e is disjoint from g, replacing f by e and retaining g costs d*+d_g<=d_f+d_g, so yields another flat-four optimum containing e. Its flat-five refinement retaining e contradicts the no-nested assumption. The analogous argument applies if e is disjoint from f.

Consequently e meets both f and g. Because e is adjacent and f,g are contiguous pairs, they must be two consecutive pairs with e joining their inner endpoints: exactly the flanking configuration of Section 3. That lemma proves (1).

No part of this argument assumes uniform masses, interval-only admissible hierarchies, a particular flat-three size shape, or a unique cheapest pair.

## 5. Consequence for the unresolved scalar hard band

The accepted complete-chain bounds in M6 give a price at most sqrt K outside

\[
1\le u<\sqrt K,\qquad1\le v<\sqrt K,
\qquad uv>\sqrt K. \tag{5}
\]

For clarity, the three elementary selections are:

- If uv<=sqrt K, retain a coarse flat optimum and refine twice.
- If v>=sqrt K, retain a fine flat optimum, threshold-coarsen to three and insert a compatible four-cell level; its price is at most max(1,K/v)<=sqrt K.
- Otherwise, if u>=sqrt K, retain a flat-four optimum, apply M5 for its coarse merge, and refine to five; its price is at most max(K/u,v)<=sqrt K.

Inside (5), the new exchange theorem gives max(u,v)<sqrt K whenever flat-four and flat-five optima cannot be nested. This proves (2) for that source class at every admissible gamma, not merely asymptotically.

After this exchange reduction, the hard-band sources still requiring the five-cell continuation argument may be restricted to those admitting compatible exact flat-four/five optima. If any flat-three optimum contains a globally cheapest pair, that source is also already solved inside (5), since its optimal-five refinement plus any compatible middle gives price at most u. Similarly, if any flat-three and flat-four optima are nested, the price is at most v. A source not handled by these preliminary constructions must avoid those two additional easy connections.

This reduction intersects, rather than replaces, the accepted M6 restrictions: threshold counts 221/212/122 and non-small baseline outside the retained pair. It does not prove that the remaining intersection is nonempty or forces a larger price.

## 6. Historical interface, now resolved by the five-cell lemma

In the remaining case, choose nested flat-five S and flat-four Q. On the five aggregate cells of S, Q is a globally cheapest single pair merge, because otherwise a less costly merge would produce a better original flat-four partition.

A sufficient quantitative interface would be:

> Starting from any five aggregate binary cells of entropy H, after a cheapest pair merge there is a compatible three-cell coarsening of total risk at most c K H, with a universal c (or an appropriate existential choice among cheapest merges).

Applied with H=U5, that would bound the coarse risk above the compatible optimal Q by c K U5. It is narrower than the M6-disproved assertion for an arbitrary exact flat-four optimum: here Q must itself contain a globally cheapest original pair and arise as the cheapest merge of its flat-five refinement.

At the time of the exchange proof, that inequality was the remaining gap. The threshold partition of the five input cells may be crossed by the cheapest first merge; then the threshold coarse partition is no longer a coarsening of Q. Its entropy cost alone does not bound the cost of repairing that crossing. Directly applying M5 after the first merge only bounds the final risk by K times the enlarged four-cell risk, reintroducing the unwanted factor. A same-group first merge was already covered, leaving a cheapest pair crossing a threshold boundary in the 221/212/122 configurations.

The subsequent widened-threshold and central-KL argument in [greedy_draft.md](greedy_draft.md), independently checked in [greedy_check.md](greedy_check.md), proves this interface with c=8 for every fixed cheapest first merge. It is not an input needed for the local exchange proof in Sections 1–5, but it supplies the compatible-flat-four/five branch required to finish the general theorem.

## 7. Scope, provenance and cost

The finite exchange theorem and hard-band reduction are the proved new contribution. They use only the necessary local KL and entropy facts supplied above, plus accepted M6 complete-chain upper constructions. They do not rely on M6's unaccepted stronger uniqueness classification or reuse its counterexample as a new result.

The exchange theorem by itself is conditional; combined with the now-proved five-cell continuation lemma it closes the unrestricted three-level growth order via tau345<=sqrt(8K) and the accepted lower bound. Neither an optimal constant nor external originality is certified. No numeric run, parameter sweep, training, installation, upload, payment, old-certificate rerun, or user-chat contact occurred. This subtask wrote pair_repair.md and its separate follow-up verification greedy_check.md.
