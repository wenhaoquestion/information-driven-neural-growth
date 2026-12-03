# R10 author note: one full exact path with outward-only token motion

P09-R10-FULL-PATH-MASS. Participating-author derivation; not an independent or formal review. Pure analytic; scientific numerical runs, scans, simulations, training and external search: zero.

## 1. Result and precise scope

Fix any pivot atom \(\rho\in\{1,\ldots,N\}\). There is **one actual complete physical path**, starting with any fixed exact two-cell interval optimum, with exact-optimal outputs at every capacity \(2,\ldots,N-1\), such that:

* no E crosses atom \(\rho\);
* every token born strictly to the left of atom \(\rho\) only moves left during its entire lifetime;
* every token born to the right of atom \(\rho\) only moves right during its entire lifetime.

Here a cut at site \(b<\rho\) lies on the left, while a cut at site \(b\ge\rho\) lies on the right. The two sites adjacent to the pivot, when they exist, belong to the corresponding two sides. No token changes sides.

Define the source-dependent moment
\[
F_\rho=\sum_{i<\rho}(i-1)m_i+\sum_{i>\rho}(N-i)m_i.
\tag{1}
\]
The same physical path satisfies
\[
\boxed{M\le F_\rho,\qquad
M_{\rm full}(\mu)\le\min_{1\le\rho\le N}F_\rho.}
\tag{2}
\]
More strongly, Section 4 gives an exact weighted potential identity that deducts all initial and S-birth positions. This is a global directional construction, not a sum of independently chosen favorable jumps, nor the old \(\beta L/2\) halving-anchor bound. It permits an arbitrary designated atom to be protected for the **entire** history.

This is a **partial R10 result**. Formula (2) is not an absolute constant: for equal masses,
\[
F_\rho=\frac{(\rho-1)(\rho-2)+(N-\rho)(N-\rho-1)}{2N}
\ge\frac{(N-1)(N-3)}{4N}.
\tag{3}
\]
Thus this certificate alone grows with N. Equation (3) concerns this upper-bound certificate, not the true minimum path mass; it is not a negative answer to R10.

## 2. Accepted endpoint geometry used here

For the actual current exact interval optimum \(P\in O_k\), choose \(Q\in O_{k+1}\) maximizing common cut sites with P. This uses the fixed-current selection in accepted R5 Section 2 and R6 Sections 2–4; the old physical state is not reselected.

On blocks between common boundaries, R5 gives new cell count at least old cell count, and equality blocks are unchanged. The total count increases by one. Consequently there is exactly one changed block, with r old cells and r+1 new cells. All cuts outside it are common and remain fixed.

R6 says the cut word inside this changed block starts and ends with Q and contains no consecutive old cuts. For a count difference of one, its defect-height condition also prohibits consecutive Q cuts. Hence its internal sites strictly alternate:
\[
s_0<v_1<s_1<v_2<\cdots<v_{r-1}<s_{r-1},
\tag{4}
\]
where the \(v_j\) are old internal cuts and the \(s_j\) are new internal cuts. For r=1 this is just the single new cut \(s_0\).

All assertions concern original unrestricted deterministic at-most-k TOTAL minima: accepted exact interval realizability and these accepted source-based optimality results provide the endpoints. No continuous-only surrogate denominator is introduced.

## 3. Adjacent-stage outward matching and real execution

Let t be the number of old internal cuts in (4) below \(\rho\), with \(0\le t\le r-1\). Match
\[
v_j\mapsto s_{j-1}\quad(1\le j\le t),\qquad
v_j\mapsto s_j\quad(t<j\le r-1).
\tag{5}
\]
The first group strictly moves left and the second strictly moves right. Because the old cuts are sorted, these groups are consecutive. Their targets are distinct and preserve the order. The sole unmatched target is \(s_t\).

Every left move lies strictly below atom \(\rho\), since its starting cut is below \(\rho\). Every right move has starting cut at least \(\rho\), and so also avoids that atom. The unmatched site lies between the two groups; from (4), it is outside every closed movement interval of every matched old token. This avoidance is explicit and does not require claiming that (5) is a minimum-cost injection.

At stage \(k\to K=k+1\):

1. Move left movers in increasing order of their old cut sites.
2. Move right movers in decreasing order of their old cut sites.
3. Perform the stage's unique S at \(s_t\).

For a left mover \(v_j\to s_{j-1}\), its target is to the right of the previous old cut \(v_{j-1}\), when that exists; any earlier left move has only moved that neighboring token farther left. Its right neighbor remains strictly to the right. The move therefore stays between actual current neighbors and is a legal E. The reflected reasoning handles a right mover. Common block endpoints remain fixed throughout. The final S lies in an existing current cell because its target is distinct from every placed target, and the resulting geometry is exactly Q.

There are no preparatory changes in another stage, no copied partition, no deletion, no token renaming, and no passage through another token. The target cuts are offline records until their actual E/S commits. At r=1, there is no E and the stage is S only.

Retain this actual Q as the next current state and repeat at every capacity. The pivot \(\rho\) stays fixed. Since no token can cross it, the side on which each token is born never changes; (5) consequently makes each individual token permanently unidirectional. This supplies the one shared full-path witness required for the following amortization.

## 4. Exact whole-history weighted potential

For a cut site b define
\[
\phi_\rho(b)=
\begin{cases}
\displaystyle\sum_{b<i<\rho}m_i,&b<\rho,\\[1ex]
\displaystyle\sum_{\rho<i\le b}m_i,&b\ge\rho.
\end{cases}
\tag{6}
\]
This is the mass distance away from the pivot, with the pivot mass omitted. For an actual set of token locations C, let
\[
\Phi_\rho(C)=\sum_{b\in C}\phi_\rho(b).
\tag{7}
\]
On every E in the constructed path, (6) increases by exactly that E's true moved mass. This holds for left and right moves separately; there is no cancellation or ignored reversal, because the construction has no reversals. An S at site s contributes exactly \(\phi_\rho(s)\) to the potential and contributes zero to M.

Let c be the one initial cut, let \(s_1^{\rm birth},\ldots,s_{N-3}^{\rm birth}\) be the **actual** S locations in chronological order, and let g be the one missing cut site in the final exact \((N-1)\)-cell output. Since all other N−2 cut sites are occupied,
\[
\sum_{b=1}^{N-1}\phi_\rho(b)=F_\rho.
\tag{8}
\]
Telescoping only along this one executed history gives
\[
\boxed{
M=F_\rho-\phi_\rho(g)-\phi_\rho(c)
-\sum_{j=1}^{N-3}\phi_\rho(s_j^{\rm birth})
\le F_\rho.
}
\tag{9}
\]
Every deduction is nonnegative. A token may be moved in many distinct stages; all its actual E costs contribute to its accumulated outward displacement in (9). Later-born tokens are included on equal terms. In particular, (9) is stronger than merely writing \(M=\sum_i m_i n_i\): the actual construction removes both directional cancellation and lifetime ambiguity, and supplies a final bounded inventory from which every birth is deducted.

Equivalently, let \(C_i^{<}(P)\) count actual cut tokens at sites below i, and let \(B_i^{<}\) count S births at such sites. For \(i<\rho\), every crossing goes left and enters that prefix, so
\[
n_i=C_i^{<}(P_{N-1})-C_i^{<}(P_2)-B_i^{<}
\le i-1.
\tag{10}
\]
For \(i>\rho\), use the suffix of sites at least i and obtain
\[
n_i=C_i^{\ge}(P_{N-1})-C_i^{\ge}(P_2)-B_i^{\ge}
\le N-i.
\tag{11}
\]
Also \(n_\rho=0\). These integer conservation laws give (2), and their fully expanded versions reproduce (9).

## 5. Phase quality, action finiteness, occupancy, and real risk

Every committed output is exact: \(R(P_k)=U_k\), so the original factor-two requirement holds at every capacity. The free initial state is chosen once; the theorem in fact permits any fixed exact P2. No risk-halving anchors or replacement initializations enter the construction.

There are r−1 E actions in a stage's changed block. This is at most k−1. The union of all old and new cut sites has size \(k+r-1\), hence \(k+r-1\le N-1\), so also \(r-1\le N-k-1\). Therefore the actual constructed path has
\[
J\le\sum_{k=2}^{N-2}\min\{k-1,N-k-1\}
=\left\lfloor\frac{(N-2)^2}{4}\right\rfloor,
\qquad S=N-3.
\tag{12}
\]
This finite quadratic ceiling is compatible with R9's general superlinear lower bound; no linear-J claim is made.

All E actions occur before S, on q=k=K−1 complete cells. A single merge buffer produces resident counts
\[
q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q.
\tag{13}
\]
Thus W≤K throughout these E transactions, and final S produces K complete cells. This particular witness is inside the original W≤K+1 class; the proof does not restrict the admissible path class when taking \(M_{\rm full}\).

For every actual E on adjacent cells A,B, with resplit children A′,B′, its exact TOTAL risk log is
\[
R(P),\qquad
R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),
\]
\[
R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\tag{14}
\]
Buffer creation serves P; merged-route commit, old-cell releases and report preparation serve the true P−; resplit commits P′. The S serves its previous state until the refinement commits. All those states, including stage entry and repeated buffer states, use original new-stage \(U_K>0\) as denominator; only the initial state uses U2. No transient risk ceiling is asserted. The risk formulas specify the exact reports for the selected finite path; no atom entropy or outside-cell risk is omitted.

Source access and normalization, prefixes, exact-optimum and maximum-overlap selection, target certification, proposed or rejected comparisons, real-number precision, refitting, risks, token records, reports, routing and logs/storage all remain separate offline costs. A small M does not make these operations or J free.

## 6. Exploration boundaries and author provenance

The earlier observation that exact singleton atoms can persist is already covered by accepted R5 compatibility, and is **not** claimed as new R10 science. Likewise, per-jump protection of a chosen atom alone would not amortize repeated moves. The added result is the fixed-pivot **full adjacent-capacity physical path**, permanent directions for all old and later-born tokens, and the whole-history weighted potential with birth deductions.

The fixed-pivot route and prefix-inventory proposal were supplied by the coordinating participating author during this round. This note checked the matching, exact endpoint geometry, physical ordering, buffer occupancy, all-phase quality, final missing-site correction, and weighted potential. It is collaborative author development, not formal independence.

No absolute bound on \(M_{\rm full}\) is established here, and no all-approximate-path divergent family is established. The mass moment may remain large even though the true best approximate path may have very small mass. New mass-aware target choices, persistent barriers beyond one atom, or another summable mechanism are still required for the complete R10 endpoint.

Sources read within the allowed bounded scope: frozen R10 QUESTION/OPERATION_PROTOCOL/DISPATCH; R9 THEORY/FAILED/COORDINATOR_ACCEPTANCE; R5/R6 COORDINATOR_ACCEPTANCE and the pertinent THEORY geometry and execution. The prescribed live STOP path was absent when checked; any subsequently received human pause or live STOP has priority. This author note makes no frozen-input, old-delivery, global-control or user-chat modifications.
