# R6 lower-route author: obstruction and positive-proof stress test

P09-R6-SINGLE-HALVING-JUMP · 2026-10-27 · AUTHOR work only.

**Disposition.** No normalized growing Shannon-source counterexample was obtained. The positive theorem developed by the other R6 authors rules out the requested lower endpoint: for every fixed actual old optimum and every larger target capacity, an exact target optimum admits injection cost at most beta/2. The argument below independently stress-tests the combinatorial exchange, including shared-edge-endpoint degeneracies. This is participating-author analysis, **not** the round's formal independent review. The theorem remains subject to the final formal-review gate.

This author read the frozen R6 QUESTION.md and OPERATION_PROTOCOL.md, R5 THEORY.md, AUTHOR_STRUCTURE.md and COORDINATOR_ACCEPTANCE.md, the relevant R4 exchange statements, and the standing collaboration protocol. Only this assigned file is written. No frozen/global file, other author's file, user chat, or formal-review record is changed. No additional agent is launched. Scientific numerical evaluations, scans, simulations, training, external searches, installations, payments and uploads are all zero. Local text inspection and artifact hashing are administrative operations. The live research/continuous_20261012/STOP.json was absent immediately before this write; historical archived stops are preserved.

## 1. Bounded lower-route record

The attempted mechanism was a large reallocation of old cuts across substantial interior mass: a finer optimum might absorb many tiny old cells into a large cell and spend its additional capacity elsewhere. Merely translating one old cut in each of many disjoint regions cannot produce a diverging normalized charge, since the disjoint masses sum to at most beta. Concentrating beta on one atom is also insufficient as a direct forced-crossing argument: the accepted R5 compatible endpoint has globally 0 <= F_Q-F_P <= b-a, so an ordered injection can avoid any one chosen atom by matching the correct number of old cuts to targets on each side. This was only a diagnostic observation, not a new matching theorem or a complete upper bound.

A preliminary penalized-optimum argument did not settle the mechanism. Discrete convexity supplies supporting cell penalties lambda_a >= lambda_b. A single uncrossing of a nested pair can change the two cell counts. Its penalty comparison excludes only certain extreme rank offsets; intermediate offsets remain. Thus a claim of general one-sided nonnesting based on that single exchange alone would have had a proof gap.

The decisive additional step is the paired opposite-defect exchange in Sections 2–4. It excludes precisely the target-cell geometry needed for the proposed large reallocation. No source family, original-U_k certification, strict first-half certification, or all-target lower bound is claimed. No abstract cut mask or old fixed-N, clone, affine, or pair-clock construction is relabeled as a source counterexample. This is a bounded analytic route closed by the stronger positive argument, not a numerically failed experiment.

## 2. Local setting and centered heights

Fix the actual P in O_a. By the accepted R5 fixed-P compatibility theorem, choose an exact Q in O_b maximizing common cuts. On each block between consecutive common cuts, either the restrictions are identical one-cell partitions or their local counts satisfy p < q. Both restrictions are exact local optima at their respective counts. This uses the original global optimum values: local replacement would otherwise improve an original global optimum.

Consider a changed block with p < q and put d=q-p>0. Its interior cuts are all exclusive. Read them from left to right, writing P for an old cut and Q for a target cut. Give Q increment +1 and P increment -1. Height starts at 0 and finishes at d. For a consecutive equal-color pair, its centered height is the height just after the first letter.

Write old vertices p_0,...,p_p and target vertices q_0,...,q_q, with shared block endpoints p_0=q_0 and p_p=q_q. A QQ pair q_j,q_(j+1) lies strictly inside an old edge (p_i,p_(i+1)); its centered height is j-i. A PP pair p_k,p_(k+1) lies strictly inside a target edge (q_l,q_(l+1)); its centered height is l-k.

All four sites in either nesting are strictly ordered. Consequently the accepted strict Shannon interval inequality applies, including when the outer edge has a common block endpoint. The comparisons in this note are proof objects, not physical E/S operations.

## 3. Same-height opposite defects: explicit double exchange

Suppose first that a QQ pair occurs before a PP pair and their centered heights agree:

\[
j-i=l-k.
\]

Replace the following four original edges:

\[
(p_i,p_{i+1}),\ (q_j,q_{j+1}),\
(q_l,q_{l+1}),\ (p_k,p_{k+1})
\]

by

\[
(p_i,q_{j+1}),\ (q_j,p_{i+1}),\
(q_l,p_{k+1}),\ (p_k,q_{l+1}).
\]

The first new path follows the old prefix to p_i, the new edge to q_(j+1), the target middle path to q_l, the new edge to p_(k+1), and the old suffix. Its number of edges is

\[
i+1+(l-j-1)+1+(p-k-1)
=p+(l-k)-(j-i)=p.
\]

The other new path follows the target prefix to q_j, the new edge to p_(i+1), the old middle path to p_k, the new edge to q_(l+1), and the target suffix. It has

\[
j+1+(k-i-1)+1+(q-l-1)
=q+(j-i)-(l-k)=q
\]

edges. Both are increasing paths through the original cut sites. Applying strict interval Monge once at each defect strictly lowers their combined risk. That contradicts the original local optimal values at p and q.

If PP occurs before QQ, interchange the roles of the two paths in this construction. The same equal-height condition makes the individual edge-count changes zero; the strict risk contradiction is identical.

**Shared endpoints cause no degeneracy.** The four original edges are distinct. On the old path, the outer edge at the earlier QQ ends no later than the inner edge at the later PP begins. On the target path, the inner edge at QQ ends no later than the outer edge at PP begins. An outer edge from one defect cannot equal an inner edge from the opposite defect: one would then have to contain exclusive cuts of the other color and simultaneously have no such cut in its interior.

The middle paths may have zero edges. In the minimal QQPP word, p_k=p_(i+1) and q_l=q_(j+1). The old two-edge fragment

\[
p_i\longrightarrow p_{i+1}\longrightarrow p_{i+2}
\]

becomes

\[
p_i\longrightarrow q_{j+1}\longrightarrow p_{i+2},
\]

while the target fragment

\[
q_j\longrightarrow q_{j+1}\longrightarrow q_{j+2}
\]

becomes

\[
q_j\longrightarrow p_{i+1}\longrightarrow q_{j+2}.
\]

Shared old/target edge endpoints are therefore retained consistently; there is no duplicate edge, zero-length new edge, cycle, or unaccounted count change. This checks the tightest possible separation between the two defects.

## 4. Existence of a matching opposite defect and boundary cases

For a PP pair of centered height h, height is h+1 before the pair and h-1 after it.

If h>=1, the path from initial height 0 must have reached h+1 earlier. At the first such reach, the last two increments are Q,Q, centered at h: if the preceding increment were P, height h+1 would already have occurred. Thus a matching QQ defect occurs earlier.

If h<=0, start just after PP at height h-1. Since final height d is positive, the path subsequently reaches h+1. Its first such reach again contains a QQ pair centered at h. Thus a matching QQ defect occurs later.

These cases cover every integer h. Section 3 consequently excludes every PP pair.

The first exclusive letter also cannot be P. After such a first step height is -1, and reaching the final positive height requires a QQ pair centered at 0. A single uncrossing at a QQ pair of centered height h produces paths whose counts are

\[
q-h,\qquad p+h.
\]

At h=0 these counts are q,p; their multiset is the original pair of counts. Strict Monge would lower the sum of the two original local optimum values, impossible.

Similarly, a terminal P comes from height d+1 to d. Before that terminal step, the first reach of d+1 supplies a QQ pair centered at d. The same single-uncrossing formula gives q-d=p and p+d=q, again impossible. The distinction between retaining and swapping path names has no mathematical effect: the comparison needs one p-cell path and one q-cell path, and no physical identity is being transferred in this proof.

Therefore every changed block's exclusive word starts with Q, ends with Q, and has no PP. This is the required one-sided nonnesting statement. It does not assert full alternation; arbitrarily long Q runs remain allowed.

## 5. Consequence for all target optima and the actual old optimum

Let a changed block be B=(l,r], and list its old interior cuts as u_1<...<u_(p-1). The word property supplies distinct target cuts v_0,...,v_(p-1) such that

\[
v_0<u_1<v_1<u_2<\cdots<u_{p-1}<v_{p-1}.
\]

With z_t the original prefix mass, mapping each u_i to v_(i-1) gives an ordered left injection; mapping it to v_i gives an ordered right injection. Their total costs sum to

\[
\sum_{i=1}^{p-1}\bigl(z_{u_i}-z_{v_{i-1}}
 +z_{v_i}-z_{u_i}\bigr)
=z_{v_{p-1}}-z_{v_0}
\le \beta_B.
\]

Here beta_B is the original mass in B excluding its two extreme atoms. The first selected target cut is at least l+1 and the last is at most r-1, so the displayed mass difference has the correct exclusion. If p=1 there are no old internal cuts and the injection costs zero. The cheaper of the two injections costs at most beta_B/2.

Keep common cuts fixed and choose the cheaper injection independently on each changed block. The combined injection preserves global order. The blocks are disjoint and their extreme-atom exclusions imply sum_B beta_B <= beta. Hence this particular exact target Q satisfies

\[
D(P,Q)\le \frac12\sum_B\beta_B\le\frac\beta2.
\]

Maximum overlap is an existence device for choosing one admissible target, not a restriction on the requested minimum over all Q in O_b. Since the chosen Q belongs to the full target optimum set, the inequality proves the required bound on that full minimum. The actual fixed old P is never changed when selecting the target or constructing the witness. Altered old comparison paths occur only inside an optimality contradiction.

The argument applies to arbitrary a<b; it does not use a risk-halving premise. Therefore the first strict-half pairs in the frozen R6 question are covered automatically, including their strict treatment of equality. A claimed N-growing family with min_Q D(P,Q)/beta tending to infinity would contradict this theorem and cannot supply the requested negative endpoint, subject to the final formal-review gate.

## 6. Execution and scope checks

The alternating selected target cuts witness a cost bound only. They are not automatically a minimum injection, and unmatched cuts of the full Q need not avoid their movement intervals. The R4 early-birth construction must use a **true minimum ordered injection into all cuts of this Q**. Its cost is no larger than the witness bound; its unmatched-target avoidance property then supplies the legal early S births and delayed same-token E moves.

No altered comparison partition is executed for free. Actual E motions preserve ordered permanent-token identities, use true adjacent merges and buffers, charge every crossing, and use the original new-stage U_K denominators. A first-half assumption enters the delayed execution's intermediate output guarantee, even though it is unnecessary for the endpoint geometry proved here.

Applying the fixed-current result recursively to the actual R5 anchors yields one shared list and M <= beta L/2. This is not an absolute bound on the cumulative C_anchor when L is source-dependent, nor a linear bound on J. It does not complete the R4 constant-mass/linear-action joint goal, external originality checks, full historical mathematical assurance, or practical network quality/size/total-cost obligations.

**Handoff.** The lower route is closed by the positive theorem at author level. The remaining gate is the round's single formal independent review of the consolidated proof and scope, which this participating author neither performs nor initiates.
