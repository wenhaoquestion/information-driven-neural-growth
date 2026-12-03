# R7 hierarchical endpoint route: participating author assessment

P09-R7-JUMP-ACTION-COUNT. This is a participating author's bounded analytic check of the prepend-two-atom construction communicated by the parent author, not a formal independent review. Scientific numerical evaluation, parameter scanning, simulation, training, external search, installation, payment, and upload: zero.

The live STOP file was absent at the initial read and present at the later check. Its `finish_current_batches_then_pause` mode explicitly permits bounded completion and author consolidation of the already running R7 batch. This note stays within that scope; it opens no successor question.

## 1. Result of the author check

The proposed induction is sound, subject to choosing its parameters in the stated order: first fix the old finite source, then fix a sufficiently small positive old-mass scale lambda, and only then take the new atom mass v sufficiently small. It produces unique consecutive exact interval optimizers with no shared cuts, preserves strict risk halving, and restores the first-cell mean inequality needed by the next induction step.

Together with accepted intervalization of the original unrestricted deterministic problem and the accepted R6 endpoint theorem, it yields the requested growing-N counterexample. All old cuts move under every injection, so no additional analysis of minimum-injection ties is required for the action lower bound. R6 supplies qualification of the unique fine optimum under the frozen beta/2 cost ceiling.

## 2. Invariant and exhaustive candidate decomposition

Suppose an old normalized strict interior ordered source on n atoms has unique exact interval optima P at capacity a and Q at capacity a+1, with

\[
U_{a+1}<U_a/2,\qquad P^{\rm cut}\cap Q^{\rm cut}=\varnothing,
\qquad q_Q<q_P,
\]

where q_P and q_Q are their first-cell posterior means. All old posterior means lie strictly in (0,1). Write

\[
\kappa(q)=-\log(1-q).
\]

Choose any fixed c satisfying kappa(q_Q)<c<kappa(q_P). Scale every old mass by lambda and prepend two atoms

\[
(m'_1,x'_1)=(1-\lambda-v,v^2),\qquad
(m'_2,x'_2)=(v,c/\log(1/v)).
\]

The old posteriors are unchanged. After lambda is fixed, sufficiently small v makes all masses positive and gives

\[
0<v^2<c/\log(1/v)<x_1<\cdots<x_n<1.
\]

At either new target capacity k in {a+1,a+2}, every interval partition belongs to exactly one of these cases:

1. Its first cell contains an old atom and therefore contains both new atoms.
2. Its first cell is exactly the pair of new atoms; the old atoms have k-1 cells.
3. Its first cell is the first new atom alone, and its second cell contains the second new atom and a nonempty old prefix. Removing the second new atom leaves a k-1-cell old partition.
4. Both new atoms are singleton cells; the old atoms have k-2 cells.

This decomposition includes all partitions, not merely perturbations of the desired optimizers.

## 3. The fixed-lambda exclusion of case 1

Let A=m_1 x_1>0 for the first old atom. At the limit v=0, a case-1 first cell containing an old prefix has mass S>=1-lambda and positive-label mass T=lambda times the positive-label mass of that prefix. Thus lambda A<=T<=lambda. Its Shannon cost satisfies

\[
S h(T/S)\ge T\log(S/T)
\ge\lambda A\log((1-\lambda)/\lambda).
\]

Choose lambda in (0,1/4) so small that

\[
A\log((1-\lambda)/\lambda)>2\log 2.
\]

Then every such first cell costs more than 2 lambda log 2 at v=0. The intended candidate risks converge to lambda U_{k-1}<=lambda log 2. There are finitely many old prefixes, so continuity excludes every case-1 partition for all sufficiently small v with a strict common gap. The limiting zero mass and endpoint posterior are used only to calculate a comparison limit; every member actually selected has v>0 and is a legal interior source.

This is why lambda must be fixed before v tends to zero. The proof needs no uniform lambda across induction depth.

## 4. First-order branch costs and exact optimality

Let L=log(1/v). The new pair has total mass 1-lambda and positive-label mass (1-lambda-v)v^2+cv/L. Therefore its cost is

\[
F(v)=(1-\lambda)h\left(
\frac{(1-\lambda-v)v^2+cv/L}{1-\lambda}\right)
=cv+o(v).
\]

The first new singleton costs O(v^2 L)=o(v).

For a fixed old first cell of mass W and mean q, adding the second new atom changes the cost by

\[
(\lambda W+v)h\left(\frac{\lambda Wq+vc/L}{\lambda W+v}\right)
-\lambda W h(q)
=\kappa(q)v+o(v).
\]

Indeed, for f(s,t)=s h(t/s), its derivative with respect to s is h(q)-q h'(q)=kappa(q); the t increment is vc/L=o(v). Lambda and W are fixed positive numbers during this expansion.

Consequently, case 2 has exact minimum lambda U_{k-1}+cv+o(v), uniquely attained by the unique old optimum at k-1. In case 3, finitely many old partitions are possible. The positive old uniqueness gap dominates every O(v) perturbation, so the unique minimizing induced old partition is again the corresponding old optimum. Its cost is lambda U_{k-1}+kappa(q)v+o(v).

Case 4 has limiting cost lambda U_{k-2}>lambda U_{k-1}. Strict inequality follows because a strict ordered source admits a strictly improving split in every nonsingleton cell, and k-2<n. Thus case 4 is also excluded for sufficiently small v.

At the new coarse capacity k=a+1, c<kappa(q_P) forces case 2 and preserves old P. At the new fine capacity k=a+2, kappa(q_Q)<c forces case 3 and preserves old Q. The minima are unique; finite gaps allow every required small-v condition to hold simultaneously.

## 5. Inductive invariants and the frozen action quantity

The new coarse partition has cuts

\[
\{2\}\cup\{p+2:p\in P^{\rm cut}\},
\]

and the new fine partition has cuts

\[
\{1\}\cup\{q+2:q\in Q^{\rm cut}\}.
\]

They are disjoint. The new fine first-cell mean is v^2, while the new coarse first-cell mean is the strict weighted mean of v^2 and c/L and hence is larger than v^2. Thus q'_Q<q'_P, as needed for the next step.

The new optimum risks converge respectively to lambda U_a and lambda U_{a+1}. The old strict margin lambda(U_a-2U_{a+1})>0 therefore preserves strict halving for sufficiently small v. The new capacities are adjacent, so the fine capacity is automatically the first strict-half capacity after the coarse capacity.

After any finite number of steps, all selected parameters are positive and the source is finite and normalized. There is no claim of a single limiting source with infinitely many atoms or of a uniform positive minimum atom mass.

Because the fine optimum is unique, the accepted R6 existence theorem makes that very optimum satisfy D<=beta/2. Because no fine cut equals an old cut, every ordered injection, including every true minimum ordered injection, moves all a_new-1 old tokens. Thus

\[
J_{\rm jump}=a_{\rm new}-1,\qquad b_{\rm new}-a_{\rm new}=1.
\]

This handles the full qualified-target and all-minimum-injection quantifiers. It does not replace the actual minimum injection with a convenient cheap injection.

## 6. Base-family check

For sufficiently small w>0, use four atoms with masses

\[
((1-2w)/2,w,w,(1-2w)/2)
\]

and posteriors

\[
(w^2,1/4,3/4,1-w^2).
\]

The middle-cut two-cell partition P=12|34 has risk

\[
R(P)=\tfrac12 w\log(1/w)+O(w),
\]

while each of the other two exact two-cell interval partitions has risk

\[
w\log(1/w)+O(w).
\]

Therefore P is uniquely optimal for sufficiently small w. The three-cell partition Q=1|23|4 has risk

\[
R(Q)=2w\log2+O(w^2\log(1/w)),
\]

while each alternative three-cell partition has leading cost (w/4)log(1/w)+O(w), so Q is unique. Its risk is strictly less than half P's risk for small w. Its first-cell mean is w^2, strictly below P's first-cell mean. Their cut sets are {2} and {1,3}.

The four-atom base is only an induction seed and need not itself lie in the frozen N>=5 domain. After t>=1 extensions, N=4+2t, a=2+t, and b=3+t; these obey all frozen capacity bounds. The action ratio equals 1+t and diverges.

## 7. Preserved early route limitations

Before receiving the successful induction, this route considered a direct large alternating-pair source: old pairs (1,2),(3,4),... and shifted fine pairs (2,3),(4,5),... with singleton endpoints. Merely making shifted pairs cheap does not certify the old optimum. Mixed partitions with a singleton endpoint and one triple can replace a long run of old pairs and defeat the proposed old pairing. A one-sided mass hierarchy does not by itself exclude those mixed partitions. No candidate source or lower bound was certified by that attempt.

Likewise, attaching independent low-risk satellite clusters would preserve common old cuts and does not force a global shift. The successful prepend construction avoids this unproved assumption by exhaustively classifying all partitions and using the actual old uniqueness gaps.

R5's inward mass recurrence alone does not bound the number of cells: arbitrarily small positive masses remain permitted. The present induction uses exactly that freedom and supplies the missing exact-optimizer certificate. It does not assert efficient parameter encoding, low source-access cost, low computation, or a realizable training advantage.

## 8. Scope and accounting

This checks the frozen R7 mechanism only. It does not exclude a path using nonminimum injections, larger single-jump mass, other factor-2 outputs, or a favorable initial old optimum in a different shared-list question. It does not certify external originality or reopen the cumulative-mass question. Source storage, exact optimum comparison, finite candidate gaps, parameter precision, minimum-injection selection, reporting, routing, and logs are separate from J and D.

