# R6: a capacity-gap-free injection bound

P09-R6-SINGLE-HALVING-JUMP · 2026-10-27.

**The frozen single-jump question has a positive answer: K_0=1/2 is valid.** In fact the endpoint theorem below holds for every larger capacity, without the risk-halving condition. That condition remains necessary for the stated delayed execution's factor-2 intermediate outputs.

## 1. The result and its scope

Keep the original unit-mass strictly ordered interior binary Shannon source, unrestricted deterministic at-most-k TOTAL minima U_k, exact interval optimum sets O_k, permanent tokens, and ordered injection cost D. Let β=1−m_1−m_N.

**Theorem.** For every legal source, every 2≤a<b≤N−1, and every fixed actual P∈O_a, there is Q∈O_b such that
\[
\boxed{D(P,Q)\le\beta/2.}
\tag{1}
\]
Thus the full minimum over O_b is at most β/2, and the frozen supremum is at most 1/2. The old P is never replaced. No uniqueness, favorable old tie-break, or restriction of the minimization to a target subclass is imposed. The value 1/2 is a proved sufficient constant; sharpness is not asserted.

Applying (1) recursively at the fixed first strict-halving anchors gives actual shared exact endpoints and, through the accepted minimum-injection execution,
\[
\boxed{M\le\beta L/2,\qquad J\le T,\qquad S=N-3,\qquad W\le K_{\rm stage}.}
\tag{2}
\]
Every output meets the original factor 2. Equation (2) does not remove the source-dependent L or make T linear. It therefore does not prove a universal constant C_anchor or finish R4's joint objective.

The proof uses accepted R5 local value convexity and fixed-current maximum-overlap selection. The new step is a double exchange that removes every consecutive pair of old cuts inside a changed common-boundary block. It eliminates the capacity-increase factor d_B from the former local mass certificate.

## 2. Accepted local tools and a legitimate target selection

For an interval B=(l,r], let V_B(k) be its exact-k interval optimum with the original unnormalized masses. The accepted tools are:

- strict interval Monge: for s<u<v<t,
  \[
  c(s,t)+c(u,v)>c(s,v)+c(u,t),\qquad c(u,v)=r((u,v]);
  \tag{3}
  \]
- discrete convexity of V_B, equivalently nonincreasing gains g_B(k)=V_B(k−1)−V_B(k);
- for each fixed P∈O_a, an exact Q∈O_b maximizing common cut sites has q_B≥p_B on every block between consecutive common cuts; equality blocks are identical.

Both restrictions on a common-boundary block are local exact optima. On a changed block, p_B<q_B and there are no shared internal cuts. The finite nonempty target set guarantees existence of a maximum-overlap Q; use lexicographic tie-breaking if a deterministic choice is desired.

This selects a convenient witness inside the full O_b. A bound for that witness is an upper bound for the minimum over **all** exact targets. We do not assert that every mass-minimizing target maximizes overlap.

## 3. A single defect and its cardinalities

Work on one changed block, with exact local optimal paths
\[
l=v_0<v_1<\cdots<v_p=r,\qquad
l=w_0<w_1<\cdots<w_q=r,\qquad d=q-p>0.
\]
The v cuts are old (P), and the w cuts are fine (Q). Read their distinct internal cuts in spatial order as a word. Give Q increment +1 and P increment −1; the height starts at 0 and ends at d.

Call consecutive QQ or PP letters a defect. Its center height is the height just after its first letter. A QQ defect has
\[
v_i<w_j<w_{j+1}<v_{i+1},\qquad h=j-i.
\]
Uncross its nested edges and exchange suffixes. The resulting valid paths have counts q−h and p+h, and strictly smaller summed cost by (3). A PP defect
\[
w_j<v_i<v_{i+1}<w_{j+1},\qquad h=j-i
\]
gives the same unordered count pair.

If h≤0 or h≥d, the new counts are at least as far apart as p,q, with the same sum. Local discrete convexity gives
\[
V_B(p+h)+V_B(q-h)\ge V_B(p)+V_B(q).
\tag{4}
\]
For example, h=−t≤0 gives the pair p−t,q+t, and nonincreasing gains imply
\[
V_B(p-t)-V_B(p)
=\sum_{s=0}^{t-1}g_B(p-s)
\ge\sum_{s=1}^{t}g_B(q+s)
=V_B(q)-V_B(q+t).
\]
The counts are valid because the uncrossed paths exist; every marginal index used above is therefore in range. The h≥d case is the same pair with t=h−d. Equality at h=0 or d is included.

The strict cost decrease contradicts (4), since the original paths attain V_B(p),V_B(q). Therefore every defect satisfies
\[
0<h<d.
\tag{5}
\]
The single exchange generally changes the two counts. It is only a mathematical comparison; it is neither a legal physical action nor a comparison against optima at the wrong capacities.

## 4. Equal-height double exchange

Suppose a QQ defect is followed by a PP defect with the same center height:
\[
v_i<w_j<w_{j+1}<v_{i+1},\qquad
w_\ell<v_k<v_{k+1}<w_{\ell+1},\qquad
j-i=\ell-k.
\tag{6}
\]
Their order implies k≥i+1 and ℓ≥j+1. Thus the two affected edges on each path are distinct; adjacent edges may share an endpoint.

Construct the first replacement path from the P prefix through v_i, then the edge to w_(j+1), the Q segment through w_ℓ, the edge to v_(k+1), and the P suffix. Its cell count is
\[
i+1+(\ell-j-1)+1+(p-k-1)
=p+(\ell-k)-(j-i)=p.
\tag{7}
\]
The second path uses the Q prefix through w_j, the edge to v_(i+1), the P segment through v_k, the edge to w_(ℓ+1), and the Q suffix. Its count is
\[
j+1+(k-i-1)+1+(q-\ell-1)
=q+(j-i)-(\ell-k)=q.
\tag{8}
\]
All edges point strictly right. If k=i+1 or ℓ=j+1, the respective middle segment has zero edges; neither path contains an empty cell. This covers the minimal adjacent QQPP case.

All unaffected edges retain their total multiplicity. Each of the two replaced nested pairs strictly reduces combined cost by (3). Equations (7)–(8) restore exactly p,q, contradicting the two local optimum values. Hence an earlier QQ and a later PP cannot have equal center height.

Now a PP defect has integer center height 1≤h≤d−1 by (5). Just before it, the walk is at h+1. Before the first arrival at that height, take the last visit to h−1. The next two letters must be QQ, centered at h; a P at the second step would revisit h−1. This produces the forbidden earlier QQ. Thus **there is no PP**.

If the word begins P, it visits −1 and must later reach 1, since its endpoint is d≥1. Its last visit to −1 before that first arrival at 1 is followed by QQ centered at 0, contrary to (5). If the word ends P, it previously reaches d+1; the corresponding first-arrival argument gives QQ centered at d, also forbidden.

We have proved the new local geometry:

> Between the common endpoints of two exact local optima with p<q and no common internal cuts, the word begins Q, ends Q, and contains no consecutive P. There is a fine cut before, between, and after all old internal cuts.

The statement is vacuous for an empty old internal-cut list (p=1). Extra consecutive Q cuts are permitted. The proof is source-based strict-Monge optimality, not an assumed pattern for abstract cut sets.

## 5. Direct injection cost, without the capacity-gap factor

Return to the selected global Q. In a changed block B=(l,r] with n=p_B−1≥1 old internal cuts, select one fine cut in each gap supplied by Section 4:
\[
s_0<v_1<s_1<v_2<\cdots<s_{n-1}<v_n<s_n.
\tag{9}
\]
There are two ordered injections, v_i↦s_(i−1) and v_i↦s_i. Using global mass coordinates z_j=Σ_(i≤j)m_i, their costs satisfy
\[
L_B+R_B
=\sum_{i=1}^{n}\bigl[z_{v_i}-z_{s_{i-1}}+
z_{s_i}-z_{v_i}\bigr]
=z_{s_n}-z_{s_0}
\le\beta_B,
\tag{10}
\]
where β_B=Σ_(l+1<i<r)m_i excludes the block's two extreme atoms. Choose the cheaper injection. Blocks with p_B=1 have no old internal tokens and cost zero.

Keep all common cut tokens fixed and combine the chosen internal injections. They have distinct targets within their disjoint blocks and preserve the global order, so they give a valid full injection. Hence
\[
D(P,Q)\le\frac12
\sum_{\substack{B\text{ changed}\\p_B\ge2}}\beta_B
\le\frac{\beta}{2}.
\tag{11}
\]
Every counted atom lies inside a disjoint block and is neither global extreme atom. This proves (1). In particular, it proves the desired statement for every first strict-halving pair, while also covering all larger capacities.

The left/right injections in (9) are **cost certificates only**. Other unmatched fine cuts may lie on their movement spans, so one must not automatically insert all those cuts early and execute those particular injections. The actual schedule below chooses a true minimum global injection, which costs no more than (11).

## 6. One actual first-halving epoch

Fix the actual P∈O_a and its first strict-half b. Select Q as above and choose a minimum-cost global ordered injection of the a−1 old tokens into Q. This exists because the cut sets are finite. Let V be its b−a unmatched fine cuts.

The accepted minimum-injection avoidance lemma has a direct proof: if an unmatched cut lay in a closed movement interval of an old token, reassigning that old token to it would strictly reduce distance. Sorting the new injection cannot increase total absolute distance. This contradicts minimality. In particular, V is disjoint from the old cut set.

At each capacity t=a+1,…,b−1, perform one S at the next cut of V in increasing order. These real outputs refine the same P, so
\[
R(P_t)\le U_a\le2U_t
\tag{12}
\]
by the fixed first **strict** half rule. Equality U_t=U_a/2 remains admissible and does not change the anchor.

At stage b−1→b, keep the early-born tokens fixed and move the a−1 old tokens to their assigned targets: right movers from right to left, then left movers from left to right. Ordered targets and closed-span avoidance make every move a legal E between neighboring boundaries. Each E truly merges its current adjacent cells and resplits with the same token; charge its full mass displacement. Finish with the final S at the one remaining unmatched cut, committing exactly Q.

This epoch has mass D(P,Q)≤β/2, at most a−1 nontrivial E actions, and b−a S actions, one per stage. All old and early-born tokens survive. The final geometry and identities carry into the next epoch with no transaction or buffer left open. If a is an arbitrary noninitial capacity, this is a continuation from that actual endpoint; no free reset is asserted.

## 7. Full shared-anchor path and all resource clocks

Choose one exact P_2 once. Apply the fixed-current theorem at every actual frozen anchor, retaining each chosen target as the next old endpoint. Section 6 executes the same list. After the last anchor, insert unused cuts with S only through capacity N−1. These outputs refine the final anchor; the absence of another strict halving gives their original factor-2 bounds. If L=0 the entire path is S-only.

The total charges satisfy
\[
M=\sum_{s<L}D(P_{a_s},P_{a_{s+1}})
\le\frac{\beta L}{2},\quad
J\le\sum_{s<L}(a_s-1)=T,\quad S=N-3.
\tag{13}
\]
Repeated movement in different epochs is charged again in this sum. This is one actual shared path, not a sum of independently selected endpoint minima.

At an early S stage the resident count rises from K−1 to K. At a rebuild stage K=b, E operates on q=b−1 complete cells. The successive resident counts are
\[
q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q;
\]
the final S then produces b=K cells. Thus W≤K, within the frozen K+1 ceiling, and the global peak is at most N−1.

For every actual E on current adjacent cells A,B, with resplit children A',B', the risks are
\[
\begin{aligned}
R(P^-)&=R(P)-r(A)-r(B)+r(A\cup B),\\
R(P')&=R(P)-r(A)-r(B)+r(A')+r(B').
\end{aligned}
\tag{14}
\]
Buffer creation serves P. Merged-route submission, release of the two old cells and report preparation serve the true P^-. Resplit commits P'. Every S serves its old state until refinement commits.

Initial P_2 uses U_2. At every later stage entry, inherited output and all E, buffer and S serving states immediately use original U_K. In particular, a real merge does not switch to a smaller-capacity denominator. The exact risk log is determined by the selected cuts and (14), including all repeated serving states. No constant transient-quality bound is assumed or claimed.

The maximum-overlap selection, exact optima, minimum injection, unexecuted exchange/cost certificates, source and prefix access, candidate comparisons, reports, routing, tokens, logs and storage are separate offline costs. They are not free physical copies or E/S actions. Small M does not bound total computation, training, or route writes.

## 8. Restricted source consequence and remaining questions

The accepted R5 entropy-weighted mass envelope gives
\[
L\le\min\left\{N-3,
\left\lfloor\log_2\left(1+
\frac{1+\log(1/m_{\min})}{2\log2}\right)\right\rfloor\right\}.
\tag{15}
\]
Together with (13), if m_min≥N^(−p) for a fixed p>0,
\[
M\le\frac{\beta}{2}
\left\lfloor\log_2\left(1+
\frac{1+p\log N}{2\log2}\right)\right\rfloor
=O(\log\log N).
\tag{16}
\]
This is a cumulative-mass consequence on the explicitly restricted source domain. The output quality remains the same fixed factor 2. The unrestricted problem permits arbitrarily small masses, and neither (15) nor (16) bounds L universally.

R6's fixed-current single-jump endpoint is therefore fully positive. Its proposed growing-source negative endpoint is excluded by (1), even without requiring a first halving. The broader R5 question of a universal total C_anchor remains open, as does a universal linear E bound and the R4 joint goal. No inference about those questions is drawn from a bad or favorable old tie. External originality, whole-history review and practical network quality/scale/total-cost obligations are not certified.
