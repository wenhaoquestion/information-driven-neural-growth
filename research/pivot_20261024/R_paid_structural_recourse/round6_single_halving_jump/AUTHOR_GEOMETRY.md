# R6 author geometry: a direct injection bound for arbitrary capacity gaps

P09-R6-SINGLE-HALVING-JUMP · 2026-10-27 · AUTHOR proof, not an independent formal review.

**Claim proved below:** for every fixed exact old optimum \(P\in O_a\) and every \(b>a\), one can choose an exact target \(Q\in O_b\) such that

\[
D(P,Q)\le \frac12\sum_{B\text{ changed}}\beta_B\le\frac\beta2.
\tag{G1}
\]

Thus the frozen single-halving question has the explicit positive constant \(K_0=1/2\). The first-halving condition is not needed for this endpoint geometry. This does not prove a source-independent bound on the number of halving anchors or on total anchor movement.

The new input is a two-switch strict-Monge argument: between two common endpoints, if two exact local optimal partitions have strictly different cell counts, the more numerous partition has a cut before, between, and after all cuts of the less numerous partition. It may have extra cuts in these gaps. R5's accepted no-deficit selection and local value convexity are used as tools, not counted as new results.

## 1. Frozen setting and accepted inputs

All masses, strictly ordered interior posteriors, the original unrestricted Shannon TOTAL minima \(U_k\), fixed old token identities, and the definition of \(D\) are exactly as in QUESTION.md. Write

\[
c(u,v)=r((u,v]),\qquad z_j=\sum_{i\le j}m_i.
\]

Use the accepted strict interval inequality

\[
c(s,t)+c(u,v)>c(s,v)+c(u,t)
\quad(s<u<v<t).
\tag{G2}
\]

For any source interval \(B=(l,r]\), let \(V_B(k)\) be its exact \(k\)-cell contiguous optimum with original, unnormalized masses. The accepted R5 inputs are:

1. \(V_B(k)\) is discretely convex.
2. Given the actual fixed \(P\in O_a\), choose \(Q\in O_b\) maximizing the number of common cuts. On every block between consecutive common endpoints, its local counts satisfy \(q_B\ge p_B\); if equal, the two restrictions are identical and the block has \(p_B=q_B=1\).
3. Restrictions of exact global optima to these blocks are exact local optima at their respective counts.

The selected maximum-overlap class is nonempty because the full target set \(O_b\) is finite and nonempty. It is a legitimate existence selection from all exact targets; no claim is made that the optimization defining the question is restricted to this class.

## 2. Local ordered geometry

Consider two exact local optimal partitions on \(B=(l,r]\), with \(p<q\) cells, and no common internal cuts. Write their vertices as

\[
l=v_0<v_1<\cdots<v_p=r,\qquad
l=w_0<w_1<\cdots<w_q=r.
\]

The \(v\)-vertices are old (P) and the \(w\)-vertices are fine (Q). Let \(d=q-p>0\). Read all internal vertices in spatial order, writing P or Q. Start a walk at zero, subtracting one for P and adding one for Q. Its final height is \(d\). A consecutive QQ or PP pair is called a defect, and its center height is the walk height just after the first letter of that pair. Consecutive here means consecutive in the merged word, so a same-color pair is a strict edge nesting.

### Lemma G1: every defect has center height strictly between 0 and d

For a QQ defect, there are indices \(i,j\) such that

\[
v_i<w_j<w_{j+1}<v_{i+1},\qquad h=j-i.
\]

Replace the two edges \((v_i,v_{i+1})\), \((w_j,w_{j+1})\) by \((v_i,w_{j+1})\), \((w_j,v_{i+1})\), and exchange the following suffixes. The result consists of two valid interval paths with cell counts

\[
q-h\quad\text{and}\quad p+h.
\tag{G3}
\]

Their combined cost is strictly less than \(V_B(p)+V_B(q)\) by (G2). The same formula holds for a PP defect with

\[
w_j<v_i<v_{i+1}<w_{j+1},\qquad h=j-i.
\]

The new counts in (G3) are valid, since the construction gives actual nonempty interval paths. If \(h\le0\) or \(h\ge d\), these two counts are at least as separated as \(p,q\), with the same sum. Discrete convexity gives

\[
V_B(p+h)+V_B(q-h)\ge V_B(p)+V_B(q).
\tag{G4}
\]

For completeness, if \(h=-t\le0\), then

\[
V_B(p-t)-V_B(p)
=\sum_{s=0}^{t-1}g_B(p-s)
\ge\sum_{s=1}^{t}g_B(q+s)
=V_B(q)-V_B(q+t),
\]

where \(g_B(k)=V_B(k-1)-V_B(k)\) is nonincreasing. The case \(h\ge d\) follows by writing the same unordered count pair as \(\{p-t,q+t\}\), with \(t=h-d\). This includes equality at \(h=0,d\). But every pair of paths with these counts has combined cost at least the left side of (G4), contradicting the strict improvement. Therefore \(0<h<d\). ∎

### Lemma G2: a QQ defect and a later PP defect cannot have the same center height

Suppose the QQ defect has the indices \(i,j\) above and the later PP defect has indices \(k,\ell\), so

\[
v_i<w_j<w_{j+1}<v_{i+1},\qquad
w_\ell<v_k<v_{k+1}<w_{\ell+1},
\]

\[
j-i=\ell-k=h.
\tag{G5}
\]

Because the QQ pair precedes the PP pair in the merged word, \(k\ge i+1\) and \(\ell\ge j+1\). Thus the two affected edges from each path are distinct. They can be adjacent, which causes no problem: the intermediate segment can then have zero edges.

Make both uncrossings at once. Define the first new path by: original P prefix through \(v_i\); edge to \(w_{j+1}\); original Q segment through \(w_\ell\); edge to \(v_{k+1}\); original P suffix. Define the second by: original Q prefix through \(w_j\); edge to \(v_{i+1}\); original P segment through \(v_k\); edge to \(w_{\ell+1}\); original Q suffix. Every new edge goes strictly to the right, so both are valid interval partitions of the same source block.

Their exact cell counts are respectively

\[
i+1+(\ell-j-1)+1+(p-k-1)
=p+(\ell-k)-(j-i)=p,
\tag{G6}
\]

\[
j+1+(k-i-1)+1+(q-\ell-1)
=q+(j-i)-(\ell-k)=q.
\tag{G7}
\]

All unaffected edges occur with exactly their old total multiplicity. Each of the two replaced nested edge pairs strictly reduces the summed risk by (G2). Hence the new combined risk is strictly less than \(V_B(p)+V_B(q)\), impossible for a pair with exactly \(p,q\) cells. ∎

### Theorem G3: the cut word begins Q, ends Q, and has no PP

Suppose a PP defect has center height \(h\). By Lemma G1, \(1\le h\le d-1\). Immediately before that PP pair the walk is at \(h+1\). Starting at zero, the walk therefore reached \(h+1\) earlier. Before its first arrival at \(h+1\), consider its last visit to \(h-1\). The next two steps are necessarily QQ: the first reaches \(h\), and any following P would revisit \(h-1\), contrary to the chosen last visit. This gives an earlier QQ defect centered at exactly \(h\), contradicting Lemma G2. Thus there is no PP.

If the word starts P, the walk first reaches \(-1\), and eventually reaches \(1\), since its endpoint is \(d\ge1\). Between its last visit to \(-1\) before its first subsequent arrival at \(1\), it makes a QQ pair centered at zero. Lemma G1 forbids that pair. Hence the word starts Q.

If the word ends P, it is at \(d+1\) before that final step. Before its first arrival at \(d+1\), its last visit to \(d-1\) is followed by a QQ pair centered at \(d\). Lemma G1 again forbids this. Hence the word ends Q. ∎

The theorem is equivalently the following concrete geometry: there is a fine cut before the first old cut, at least one fine cut between each two old cuts, and a fine cut after the last old cut. Extra consecutive fine cuts are allowed. If \(p=1\), there are no old internal cuts and the assertion is interpreted in the evident empty-list sense. The result concerns actual local exact optima, not abstract masks or individually optimal edges.

## 3. Endpoint injection with no capacity-gap factor

Return to the fixed actual \(P\in O_a\) and choose a maximum-overlap \(Q\in O_b\) using the accepted R5 selection. Fix all their common boundary tokens. On every changed block \(B=(l,r]\), one has \(q_B>p_B\) and no common internal cuts. Apply Theorem G3 to their exact local restrictions.

If the block has \(n=p_B-1\ge1\) old internal cuts \(v_1<\cdots<v_n\), select one fine cut in each of the \(n+1\) gaps guaranteed by the theorem. Denote them

\[
s_0<v_1<s_1<v_2<\cdots<s_{n-1}<v_n<s_n.
\tag{G8}
\]

There are two valid ordered injections of the old internal tokens into these fine cuts: \(v_i\mapsto s_{i-1}\) and \(v_i\mapsto s_i\). Their costs satisfy

\[
L_B+R_B
=\sum_{i=1}^{n}\bigl[(z_{v_i}-z_{s_{i-1}})+(z_{s_i}-z_{v_i})\bigr]
=z_{s_n}-z_{s_0}
\le z_{r-1}-z_{l+1}
=\beta_B.
\tag{G9}
\]

The minimum injection for this block is therefore at most \(\min(L_B,R_B)\le\beta_B/2\). A block with \(p_B=1\) has no old internal token and costs zero.

Choose the less expensive of these two injections separately on each changed block; combine them with the identity mapping on all common cuts. Since every block target lies strictly between that block's fixed common endpoints, this is one globally ordered injection of the original \(a-1\) tokens into the actual target \(Q\)'s cuts. Different blocks use disjoint target cuts, and common tokens are never reassigned. Thus

\[
D(P,Q)\le\frac12\sum_{B\text{ changed},\ p_B\ge2}\beta_B
\le\frac\beta2.
\tag{G10}
\]

The last inequality uses disjoint source intervals; every counted atom lies strictly inside its block and is therefore neither global extreme atom. This proves (G1). The argument gives the same bound for every maximum-overlap target selected by R5, not merely for a further special tie-break. It establishes existence inside the full target set and hence the desired minimum over all \(Q\in O_b\).

## 4. Scope, execution, and remaining obligations

The result applies to each fixed old optimum and arbitrary larger target capacity. In particular it covers every frozen first strict-halving pair with \(K_0=1/2\). The proof uses no replacement of the old endpoint, no change to the original unrestricted denominator, and no uniqueness assumption.

For the frozen halving anchor sequence, recursively retain the selected target as the actual next old endpoint. This produces genuinely shared endpoints with

\[
M\le\tfrac12\beta L,
\qquad J\le T=\sum_{s<L}(a_s-1),
\qquad S=N-3.
\]

These are consequences only when the endpoints are executed by the accepted R4 minimum-injection early-birth avoidance construction. The local comparison paths and the two-switch witnesses in this note are proof objects, not free physical actions. Actual early S births refine the actual old anchor, reconstruction occurs at the next anchor, all E movement is charged, and every true merge/buffer state retains the original new-stage \(U_K\) denominator. No new transient ceiling is imposed. Residency retains the accepted stage bound.

In particular, the left/right injections in (G8)-(G9) are cost witnesses only. Actual early-birth execution selects a true minimum global injection into the chosen target \(Q\), as required by R4: unmatched extra fine cuts can obstruct execution of an arbitrary witness injection. The bound follows because this true minimum costs no more than the exhibited global witness.

The theorem removes capacity-gap dependence from one jump. It does not remove the source-dependent number \(L\) of jumps, prove a universal constant \(C_{\rm anchor}\), or reduce \(T\) to a linear bound. Only the separately accepted restricted mass domain gives the stated R5/R6 \(O(\log\log N)\) cumulative-mass consequence; output quality remains the fixed factor 2. Source access, exact optimum/report computation, maximum-overlap selection, injection construction, proposal rejection, logs/storage, and routing remain separate costs.

## 5. Author audit and resource record

Read this round's QUESTION.md and OPERATION_PROTOCOL.md and R5 AUTHOR_STRUCTURE.md. The live research/continuous_20261012/STOP.json was absent at intake and immediately before this file was created. Only this AUTHOR file was edited. Scientific numerical evaluations, scans, simulations, training, external searches, installations, paid actions, and uploads: zero. No user-chat messages, additional agents, or formal independent review were started by this author.

Author proof development: the initial question was whether a fine cell could contain several old cuts. The successful argument uses two defects with equal prefix-height, and explicitly accounts for the cell counts after both exchanges. Merely observing that a single nested pair lowers combined risk would be insufficient: its two path counts generally change. Lemma G1 uses accepted local convexity only when those counts become at least as separated as the original pair; Lemma G2 treats the remaining interior heights by a count-preserving double exchange. Edge-adjacent defects were checked explicitly through the zero-length middle segments in (G6)-(G7). This is author self-checking, not formal-review acceptance.

Preformal terminology/execution clarification (one item; no proof change): the parent author's check prompted correction of the restricted-domain consequence to cumulative mass, with quality still fixed at 2, and an explicit distinction between the left/right cost witnesses and the true minimum global injection used by actual R4 early-birth execution. Both clarifications were made before formal review.
