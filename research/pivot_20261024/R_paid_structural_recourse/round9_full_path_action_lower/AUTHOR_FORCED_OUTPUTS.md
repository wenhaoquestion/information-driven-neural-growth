# R9 participating-author lemma: one finite source forces all divisor anchors

P09-R9-FULL-PATH-ACTIONS. Participating author derivation, not the formal independent review. Only this R9 author file is written by this author. All arguments below are analytic; scientific numerical runs, scans, simulation, training and external search are zero.

## 1. Explicit finite source, with no parameter search

For any integer N≥5, take the actual integer

\[
t=16N,
\qquad L_i=t^{N+1-i},\qquad x_i=e^{-L_i},
\]
\[
z_1=L_1^{-2}=t^{-2N},\qquad
z_i=L_{i-1}^{-1}=t^{-(N+2-i)}\quad(2\le i\le N),
\]
\[
w_i=z_i e^{L_i},\qquad T=\sum_iw_i,\qquad m_i=w_i/T.
\tag{1}
\]

This is a finite positive normalized source, with strictly ordered interior values
\(0<x_1<\cdots<x_N<1\). Its original singleton entropy baseline \(H_0=\sum_i m_i h(x_i)\) is strictly positive. Extreme precision and normalization cost are separate implementation costs; no bounded-precision or efficient numerical construction claim is made.

For every nonempty subset A, including arbitrary noncontiguous subsets, put

\[
W_A=\sum_{i\in A}w_i,\qquad Z_A=\sum_{i\in A}z_i,\qquad
F(A)=W_Ah(Z_A/W_A).
\tag{2}
\]

The exact original normalized risk of that cell is \(F(A)/T\). For a deterministic partition P, let \(\mathcal F(P)=\sum_{A\in P}F(A)=TR(P)\). No singleton baseline is subtracted and the same positive T is used for every capacity.

## 2. Exact inequalities replace the tentative asymptotic argument

For \(0<u<1\), the elementary entropy inequalities are

\[
u\log(1/u)\le h(u)\le u[\log(1/u)+1].
\tag{3}
\]

The upper inequality follows from \(-(1-u)\log(1-u)\le u\). The sequence z grows by a factor at least t between successive indices: \(z_2/z_1=t^N\ge t\), and \(z_{i+1}/z_i=t\) thereafter.

### 2.1 Upper bound for every nonsingleton subset

Let \(a=\min A<b=\max A\). Geometric summation and \(L_i\le L_a\) for i∈A give

\[
Z_A\le\frac{t}{t-1}z_b,
\qquad W_A\le e^{L_a}Z_A.
\]

Consequently, by (3),

\[
F(A)\le Z_A[\log(W_A/Z_A)+1]
\le\frac{t}{t-1}z_b(L_a+1)
\le2z_bL_a
=2t^{b-a-1}.
\tag{4}
\]

For the penultimate inequality, \(L_a\ge t\) and t≥3 imply
\(\frac{t}{t-1}(1+1/L_a)\le(t+1)/(t-1)\le2\).
In particular any consecutive block of l≥2 atoms has raw risk at most \(2t^{l-2}\).

For a singleton, (3) separately gives

\[
F(\{i\})\le z_i(L_i+1)\le2/t
\quad(1\le i\le N),
\tag{5}
\]

because \(z_iL_i=1/t\) for i≥2, while \(z_1L_1=t^{-N}\le1/t\).

### 2.2 Lower bound for every two-atom subset

For any i<j, \(z_i\le z_j\), \(z_j/z_i\le t^{2N}\), and \(L_i\ge t^2\). With \(W=w_i+w_j\) and \(Z=z_i+z_j\),

\[
\log(W/Z)
\ge L_i-\log2-\log(z_j/z_i)
\ge L_i-\log2-2N\log t
\ge L_i/2.
\tag{6}
\]

For complete verification of the last bound, \(\log2<1\), \(\log t\le t\), and t=16N yield

\[
\log2+2N\log t\le1+2Nt=1+t^2/8\le t^2/2\le L_i/2.
\]

Thus the lower half of (3) yields the exact, simultaneous pair bound

\[
\boxed{F(\{i,j\})\ge\tfrac12 z_jL_i
=\tfrac12t^{j-i-1}}\qquad(i<j).
\tag{7}
\]

There is no large-t limit in (4)–(7); all hold at the one explicitly chosen finite t=16N.

### 2.3 Arbitrary cells inherit pair barriers

For disjoint nonempty subsets A,B, concavity of binary entropy gives exactly

\[
F(A\cup B)\ge F(A)+F(B)\ge F(A).
\tag{8}
\]

Therefore a cell containing indices i<j costs at least the pair lower bound in (7), regardless of any other indices included or omitted from that cell. This is the step that covers the original noncontiguous competitors.

## 3. Every divisor anchor has a unique factor-two output

Let l≥2 divide N, and set \(k=N/l\). Assume k≥2. Define the equal-block partition

\[
P^{[l]}=[1,l]\mid[l+1,2l]\mid\cdots\mid[N-l+1,N].
\tag{9}
\]

Its raw risk satisfies

\[
\mathcal F(P^{[l]})\le2k t^{l-2}.
\tag{10}
\]

Now let Q be **any original deterministic partition into at most k nonempty cells**, without an interval restriction, such that

\[
\mathcal F(Q)\le2\mathcal F(P^{[l]}).
\tag{11}
\]

If one of its cells contained two indices i<j with j−i≥l, (7)–(8) would give

\[
\mathcal F(Q)\ge\tfrac12t^{l-1}
=8N t^{l-2}
>4k t^{l-2}
\ge2\mathcal F(P^{[l]}),
\tag{12}
\]

contradicting (11). Every cell therefore has inclusive index diameter
\(\max A-\min A+1\le l\), and hence cardinality at most l.

Covering N=kl atoms with at most k such cells forces exactly k cells, each with exactly l atoms. A set of l distinct integer indices whose inclusive diameter is at most l is a consecutive block of length l. The only partition of \(\{1,\ldots,N\}\) into such blocks is (9): the block containing atom 1 is [1,l], and induction fixes all remaining blocks. Consequently

\[
\boxed{\mathcal F(Q)\le2\mathcal F(P^{[l]}),\quad |Q|\le k
\ \Longrightarrow\ Q=P^{[l]}.}
\tag{13}
\]

This is stronger than the output statement needed for R9.

Because the original unrestricted at-most-k optimizer exists (there are finitely many deterministic partitions) and costs no more than the feasible witness, (13) certifies

\[
\boxed{U_{N/l}=R(P^{[l]}),}
\tag{14}
\]

with unique geometry, up to irrelevant display labels. Then every original at-most-k partition satisfying \(R(Q)\le2U_k\) is also exactly \(P^{[l]}\). In particular this holds for every actual exact continuous k-cell output allowed by the physical protocol.

Both claims use the original at-most denominator over all deterministic noncontiguous partitions. They do not invoke an interval-restricted minimum or presume a chosen optimal output.

## 4. All anchor capacities share one parameter and one source

For the growing R9 family choose any integer L≥3 and N=L!, and use (1) with the single finite integer \(t_N=16N\). Every l∈{2,…,L} divides N, and all k=N/l lie between 2 and N−1. Equations (13)–(14) hold simultaneously for every such l; the inequalities are already uniform over all pairs and subsets of the same finite source.

Thus, at each mandatory capacity N/l, every complete admissible output sequence must contain the specific state \(P^{[l]}\), irrespective of the freely selected initial P2, previous approximate outputs, token correspondence, E/S order or revisits. No parameter is reselected by capacity or by path.

This author lemma supplies the forced anchors and original denominator certification. The additive permanent-token argument between anchors is the separate participating-author task; no full-path action lower bound is claimed on the authority of this file alone.

## 5. Optional strengthening: certified bounds for every original capacity

The same source gives useful original-denominator bounds even when k does not divide N. For 2≤k≤N−1 put q=⌈N/k⌉≥2. An interval partition into k nearly equal nonempty blocks, each of length q or q−1, has raw cost at most \(2k t^{q-2}\) by (4)–(5). On the other hand any partition into at most k cells has a cell with at least q atoms. Its minimum and maximum indices differ by at least q−1, so (7)–(8) give

\[
\boxed{\tfrac12t^{q-2}\le TU_k\le2k t^{q-2}}
\qquad(2\le k\le N-1).
\tag{15}
\]

Both bounds cover all original noncontiguous at-most competitors. They also show that every original factor-two approximate partition at capacity k has all cells of inclusive index diameter at most q: any longer cell costs at least \(\frac12t^{q-1}=8Nt^{q-2}>4kt^{q-2}\ge2TU_k\). For nondivisor capacities this is a diameter restriction and two-sided denominator bound; no unique geometry or exact denominator value is claimed.

## 6. Preserved author strengthening

The first internal author route used the fixed-N asymptotic fact
\(F_t(A)\sim t^{\max A-\min A-1}\) for nonsingleton A. It proposed selecting the least integer t>8N satisfying all finitely many pair lower bounds \(F_t(\{i,j\})\ge\frac12t^{j-i-1}\) and equal-block upper bounds \(F_t(B)\le2t^{l-2}\) at the desired divisor anchors. Those finite simultaneous conditions follow from the asymptotic limits, so this was a valid existence route and did not require executing a numerical search.

Before author consolidation, (3)–(7) strengthened that route to the closed choice t=16N. The final proof uses only these exact inequalities. No least-integer predicate, asymptotic threshold, parameter scan or numerical evaluation is part of the final source definition. This records a successful author-stage strengthening, not a failed method or formal-review correction.

## 7. Provenance, scope and live control

Read inputs: R9 QUESTION.md, OPERATION_PROTOCOL.md, DISPATCH.json and DISPATCH_MESSAGE.md; bounded R8 THEORY.md, FAILED.md and COORDINATOR_ACCEPTANCE.md. The R8 source equations motivated (1), but its alternating coefficients and local-state theorem are not used here. The new exact bounds (4) and (7) establish the R9 all-coefficients-one construction at the explicit finite parameter t=16N.

The dispatch-specified research/continuous_20261012/STOP.json was checked and absent at the time of this author's read. Any later live STOP or human pause takes priority. Frozen inputs, prior-round outputs, global control files and user chats were not modified; no user chat was created or messaged. Author coordination occurred only inside the existing agent tree.

This is a pure analytic source/forced-output lemma. Resident cells, transient risk reports, actual E mass charges, and path nonemptiness must still be handled in the consolidated full-path proof under the unchanged original protocol. The source has ordinary finite positive real parameters, but real-number representation, source access, candidate evaluation, certification, route selection, logging and storage are not claimed free.
