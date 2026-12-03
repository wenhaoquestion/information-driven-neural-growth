# R14 author reduction: choose the terminal optimum before constructing its path

Participating root author, not the formal reviewer. This note proves a static-to-path reduction, not the frozen square-root endpoint. It uses accepted R4 no-nesting for consecutive exact interval optima and the R10 fixed-pivot potential; it supplies the needed reverse-compatible choice and keeps one actual history. No numerical evaluation is used.

## 1. A fixed larger exact output has a compatible exact predecessor

Let \(\mathcal O_j\) denote the exact continuous \(j\)-cell optimizers of the original unrestricted \(U_j\); these sets are nonempty by the accepted interval-representative argument. Fix \(Q\in\mathcal O_{j+1}\), and choose \(P\in\mathcal O_j\) maximizing its common cuts with this fixed \(Q\).

Accepted R4 no-nesting applies to every pair of consecutive exact optima, regardless of which member was fixed. Between consecutive common cuts the exclusive cuts alternate, so local cell-count differences \(q_B-p_B\) lie in \(\{-1,0,1\}\) and sum to one.

If a zero-difference block has different interiors, replacing \(P\)'s restriction by \(Q\)'s preserves its cardinality. The reverse replacement in \(Q\) is also feasible; optimality forces both risk changes to be zero. The replacement in \(P\) adds common cuts and loses none, a contradiction.

If a \(+1\) block and a \(-1\) block coexist, replace \(P\)'s restrictions by \(Q\)'s on both blocks. Total cardinality is preserved; the reverse comparison in \(Q\) again forces zero combined risk change. The \(+1\) block has at least one internal cut of \(Q\), so this adds at least one common cut without losing any, again a contradiction.

There is therefore exactly one changed block and its cuts have strict interlacing
\[
 b_1<a_1<b_2<a_2<\cdots<b_c<a_c<b_{c+1},
\]
where the \(a\)'s belong to \(P\) and the \(b\)'s to \(Q\); all remaining cuts are common. The case \(c=0\) is a single refinement. This is the reverse-fixed version of the accepted compatibility argument, not an assumption that a freely selected smaller partition matches a prescribed larger one.

## 2. An actual exact prefix attaining any prescribed exact terminal partition

Fix any \(2\le k\le N-1\), any \(P_k\in\mathcal O_k\), and a pivot atom \(p\). Select compatible exact predecessors backwards, ending at \(P_2\), by Section 1. This is a finite offline selection; it is not a physical deletion.

Execute the selected list forwards from the one freely chosen \(P_2\). In each interlaced changed block, send every old \(a_i<p\) to \(b_i\) and every old \(a_i\ge p\) to \(b_{i+1}\). These targets are distinct and leave exactly one middle \(b\) unmatched. Move left-going tokens from left to right and right-going tokens from right to left, then create that unmatched cut with the stage's one S. Interlacing makes every E an actual adjacent merge/re-split with the same token, and the unmatched site lies outside the movement spans. Every token remains on the same side of atom \(p\) throughout its lifetime, moving only away from it.

For each original cut site \(b\), put
\[
 \phi_p(b)=
 \begin{cases}
 \sum_{b<i<p}m_i,&b<p,\\
 \sum_{p<i\le b}m_i,&b\ge p.
 \end{cases}
 \qquad
 \Phi_p(P)=\sum_{b\in\operatorname{cuts}(P)}\phi_p(b).
\]
Every actual E increases the moved token's potential by exactly its charged original mass. An S adds only its birth potential. Therefore the same actually executed prefix obeys the exact accounting identity
\[
 M_{2\to k}
 =\Phi_p(P_k)-\Phi_p(P_2)
  -\sum_{\text{actual births before }k}\phi_p(b_{\rm birth})
 \le\Phi_p(P_k).
 \tag{1}
\]
All potentials subtracted on the right are nonnegative. Repeated crossings by different tokens and all later-born tokens are included. The case \(k=2\) has zero actual cost.

Because the terminal partition was fixed before the backward choices, the pivot may also be optimized using that terminal partition. There is no circular assumption that a forward path built for one pivot attains an independently selected endpoint. Define the finite minimum
\[
 A_k(\mu)=
 \min_{P\in\mathcal O_k}\ \min_{1\le p\le N}\Phi_p(P).
 \tag{2}
\]
Then an actual exact prefix attaining a selected optimizer of (2) has \(M\le A_k\). This differs from a separate minimum at every stage: one terminal minimizer is selected once, and its entire compatible predecessor list is executed.

At each stage E precedes S on \(K-1\) complete cells, with resident sequence
\(q,q+1,q+1,q,q-1,q,q\), \(q=K-1\), followed by S. Thus \(W\le K\). The prefix uses one S per stage and retains all permanent ordered identities.

## 3. A precise sufficient static inequality for the frozen endpoint

Fix the frozen accuracy \(\varepsilon\). If \(U_2\le(1+\varepsilon)H_0\), choose an exact \(P_2\) and refine by S alone through \(N-1\); every output is qualified and \(M=0\).

Otherwise let
\[
 k_*=\max\{k\in\{2,\ldots,N-1\}:U_k>(1+\varepsilon)H_0\}.
\]
If \(k_*=N-1\), Section 2 supplies a complete exact path with \(M\le A_{k_*}\).

If \(k_*<N-1\), use Section 2 up to an exact \(P_{k_*}\) attaining \(A_{k_*}\). From this actual endpoint, accepted R6 adjacent-capacity transport selects an exact target \(P_{k_*+1}\) and executes it by real E and the one S at cost at most \((1-m_1-m_N)/2\le1/2\). By the definition of \(k_*\) and monotonicity of \(U_k\),
\[
 R(P_{k_*+1})=U_{k_*+1}\le(1+\varepsilon)H_0.
\]
All remaining stages use S only. Their risks cannot increase, while original \(U_j\ge H_0\), so every required output is qualified. This is one finite actual complete history with
\[
 \boxed{M\le A_{k_*}+\frac12.}
 \tag{3}
\]
In the \(k_*=N-1\) case the final \(1/2\) is unnecessary. There is no capacity-\(N\) output, and the total number of S actions is \(N-3\).

Consequently the following static statement, **if proved**, would imply the requested positive endpoint:
\[
 A_k(\mu)^2\,[U_k-H_0]\le C_0 H_0
 \quad\text{for every source and }2\le k\le N-1,
 \tag{4}
\]
with an absolute \(C_0\). Since \(U_{k_*}-H_0>\varepsilon H_0\), it would give
\[
 M\le\sqrt{C_0}\,\varepsilon^{-1/2}+\tfrac12
 \le(\sqrt{C_0}+1)\varepsilon^{-1/2}.
\]
Neither (4) nor its negation has been established in this round. Equations (1)--(3) are the proved reduction. The original question remains unresolved by this note.

## 4. Physical reports, costs, and failed direction

Every old, real merged, and re-split serving risk is the original TOTAL risk. For adjacent \(A,B\),
\[
 R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\qquad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves \(P\), true merged routing and old-cell release/report preparation serve \(P^-\), re-split commits \(P'\); S serves its old state until refinement commits. Stage entry and every service state use original new-stage \(U_K\); initial \(P_2\) uses \(U_2\). No transient ceiling is imposed and no J bound is claimed. All output transactions close.

An earlier thought was to build a forward fixed-pivot path and afterwards optimize its pivot using an unrelated terminal optimizer. That would not establish a common witness. Reverse-fixed compatibility above repairs this logical issue by choosing the terminal optimizer and pivot first. This repair does not prove the static entropy estimate (4).

Source access, prefixes, exact optimizers, maximal-overlap predecessor selection, pivot minimization, precision, rejected choices, routes, refitting, reports, token records and storage remain separate from M/J/W. This is an existence reduction, not a computational complexity result.

Bounded read dependencies: R4 THEORY Sections 3--4; R10 THEORY Section 1; R6 THEORY endpoint theorem and real execution; frozen R14 inputs. No frozen, old, or global file was edited. Scientific numerical evaluations, enumeration, scans, simulations, training, external search, installation, paid actions and uploads are zero. Actual first-write bytes will be preserved before any later edit and before the sole non-author formal review.

