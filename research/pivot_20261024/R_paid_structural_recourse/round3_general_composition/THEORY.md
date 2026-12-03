# R3: a seven-atom separation of independent and serial recourse

P09-R3-GENERAL-RECOURSE-COMPOSITION · 2026-10-27.

The frozen uniform composition inequality is false, already at fixed \(N=7\). This note gives a legal source family with a strictly positive independent total, exact values of both recourse quantities, and a lower bound over every legal complete path. All work is analytic; no scientific numerical evaluation, scan, or training was performed.

## 1. Main result and unchanged model

Keep the original TOTAL Shannon risk, unrestricted deterministic at-most-\(k\) flat minima \(U_k\), factor-2 interval output families \(\mathcal F_k\), and all operations in QUESTION.md and OPERATION_PROTOCOL.md. In particular, one S occurs per stage; E preserves old token identity and incurs the probability mass it crosses; repeated motion remains charged. Temporary merge states and buffers are real, and there is no transient quality constraint.

**Theorem.** There is a family of exactly seven strictly ordered interior binary-posterior atoms, parametrized by all sufficiently large real \(b\), for which, writing \(w=e^{-b^3}\),
\[
\boxed{A_7=\frac{16w}{b}>0,\qquad B_7=w,\qquad
\frac{B_7}{A_7}=\frac b{16}\longrightarrow\infty.}
\tag{1}
\]
Consequently no absolute finite \(C\) satisfies \(B_N\le C A_N\) on the frozen positive-denominator domain. In fact no source-independent constant works even for this fixed \(N=7\).

The complete path attaining \(B_7\) uses four S, one E, total rewritten mass \(w\), and peak resident cell count six. The lower bound allows all legal finite E sequences and all permitted S timing; those small witness resources are not imposed as lower-bound assumptions.

This does not contradict R1 at \(N=5\). It also does not negate the separate possibility of arbitrary-\(N\) paths with an absolute \(O(1)\) mass allowance and \(O(N)\) operations: the comparison being refuted is specifically to the independently optimized total \(A_N\). Both \(A_7\) and \(B_7\) here tend to zero.

## 2. Explicit original source

Set
\[
w=e^{-b^3},\qquad \varepsilon=\frac{16w}{b},\qquad c_0=1+2\log2.
\]
Define the seven indivisible original atoms by

| \(i\) | \(m_i\) | \(x_i=P(Y=1\mid X=i)\) |
|---|---|---|
| 1 | \(\sqrt w\) | \(w^2\) |
| 2 | \(w\) | \(b^{-2}\) |
| 3 | \(16w/b\) | \(1/4\) |
| 4 | \(w\) | \(1-b^{-1}\) |
| 5 | \(we^{b^2}/b^2\) | \(1-e^{-b^2}\) |
| 6 | \(w\) | \(1-e^{-2b^2}\) |
| 7 | \(1-\sum_{i=1}^6m_i\) | \(1-w^2\) |

For all sufficiently large \(b\), every mass is positive, they sum to one, and
\(0<x_1<\cdots<x_7<1\). Also \(m_7\to1\), and for \(b>16\) sufficiently large the smallest original mass is \(\varepsilon\). Atom 3 is part of the source definition; it is not a free execution-time split or a divisible atom.

For a set of original atoms \(A\), write
\[
r(A)=m_Ah(\bar x_A),\qquad H_i=m_i h(x_i),\qquad H_0=\sum_iH_i.
\]
All logarithms are natural. All comparisons below retain \(H_0\); no excess-risk ratio is substituted for a TOTAL-risk ratio.

The source adapts the entropy-scale mechanism in the project's M15 six-atom construction. Its inserted atom has a specified probability and posterior, and all changed optima and output families are checked below. No arbitrary-padding principle is assumed.

## 3. Original flat denominators for arbitrary finite \(N\)

The following argument justifies using interval tables for the original flat \(U_k\), not for an arbitrary whole path. Fix the cell reports \(q\in(0,1)\) of a globally optimal unrestricted deterministic at-most-\(k\) partition. The per-unit-mass cross-entropy against one report is affine:
\[
\ell_q(x)=-\log(1-q)+x\log((1-q)/q).
\]
As reports increase, these slopes decrease. Assigning each ordered atom to a minimum-loss report, with ordered tie handling, produces intervals and cannot increase loss. Delete empty reports and refit nonempty intervals to their actual posterior means. Global optimality makes the resulting interval value equal to the original \(U_k\). Splitting intervals to exactly \(k\) cannot increase risk; with distinct posteriors a nonsingleton cell admits a strictly improving split. Thus an exact-\(k\) interval optimum attains the same original at-most value.

This works for every finite \(N\) in the frozen model, proves \(\mathcal F_k\ne\varnothing\), and preserves all noncontiguous competitors in the benchmark. Also \(U_k\ge H_0>0\). It does not provide any compatibility between separately optimal outputs.

## 4. Cell estimates and the exact two- and three-cell families

For minority class mass \(z=o(M)\) in a cell of mass \(M\),
\[
Mh(z/M)=z[\log(M/z)+1]+O(z^2/M).
\tag{2}
\]
This formula permits vanishing \(M\) as long as \(z/M\to0\). The baseline satisfies
\[
H_5\sim w,\qquad H_i=o(w)\ (i\ne5),\qquad H_0\sim w.
\tag{3}
\]
For instance \(m_5(1-x_5)=w/b^2\), giving \(H_5=w(1+o(1))\), while the new entropy \(H_3=(16w/b)h(1/4)=o(w)\).

The cell calculations needed below are
\[
\begin{array}{lll}
r(12)\sim\tfrac12wb,&r(123)\sim2wb^2,&r(1234)\sim\tfrac12wb^3,\\
r(4567)\sim wb^2,&r(34567)\sim13wb^2,&r(234567)\sim wb^3,\\
r(567)\sim wb,&r(345)\sim13wb,&r(3456)\sim13wb,\\
r(2345)\sim wb^2,&r(23456)\sim wb^2,&r(234)\sim2w\log2,\\
r(23)=O(w\log b/b),&r(34)=O(w\log b/b),&r(67)=o(w).
\end{array}
\tag{4}
\]
Here and below a digit string denotes the set of those original atoms.

The constants in (4) can be checked directly. The new atom has positive class mass \(4w/b\) and negative class mass \(12w/b\). In cell 123, positive mass is \(4w/b+w/b^2+o(w/b^2)\) against mass asymptotic to \(\sqrt w\), so the logarithm in (2) is \(b^3/2+O(\log b)\), giving \(2wb^2\). In cell 34567, negative mass is \(13w/b+w/b^2+o(w/b^2)\) against mass tending to one, giving \(13wb^2\). Cells 345 and 3456 have the same leading negative mass against mass asymptotic to \(we^{b^2}/b^2\), giving \(13wb\).

Cell 4567 has negative mass \(w/b+w/b^2+o(w/b^2)\); cell 567 has negative mass \(w/b^2+o(w/b^2)\); cells 2345 and 23456 have negative mass \(w(1+o(1))\) against mass asymptotic to \(we^{b^2}/b^2\). Cells 12 and 1234 have positive mass asymptotic to \(w/b^2\) and \(w\) against \(\sqrt w\). Cell 234 has mass \(2w+16w/b\) and posterior tending to \(1/2\). In cell 23, positive mass is \(4w/b+w/b^2\); in cell 34, negative mass is \(13w/b\), with each cell's mass asymptotic to \(w\). Finally cell 67 has minority mass \(we^{-2b^2}+O(w^2)\) against mass tending to one, giving \(o(w)\). These observations prove every entry of (4).

All six two-cell interval candidates have the following risks or sufficient lower bounds:

| Cut | TOTAL risk |
|---|---|
| 1 | \(\sim wb^3\) |
| 2 | \(\sim13wb^2\) |
| 3 | \(\sim3wb^2\) |
| 4 | \(\sim wb^3/2\) |
| 5,6 | at least \(r(15)\sim we^{b^2}b/2\) |

Adding atoms cannot decrease a cell risk below the risk of a subset, by entropy concavity. Thus the lower bound in the last row is valid. The cut-2/cut-3 ratio tends to \(13/3>2\); all other competing ratios diverge. Section 3 gives
\[
U_2\sim3wb^2,\qquad \mathcal F_2=\{\{3\}\}.
\tag{5}
\]

For three cells, the following table covers all fifteen interval candidates:

| Cuts | TOTAL risk or lower bound |
|---|---|
| 12 | \(\sim13wb^2\) |
| 13 | \(\sim wb^2\) |
| 14 | \(\sim wb\) |
| 15,16 | \(\sim wb^2\) |
| 23 | \(\sim wb^2\) |
| 24 | \(\sim(3/2)wb\) |
| 25,26 | \(\sim(27/2)wb\) |
| 34,35,36 | at least \(r(123)\sim2wb^2\) |
| 45,46 | at least \(r(1234)\sim wb^3/2\) |
| 56 | at least \(r(15)\sim we^{b^2}b/2\) |

Each entry follows from (3)–(4) with all singleton entropies included. For example 14 is \(1\mid234\mid567\), and 24 is \(12\mid34\mid567\); 25 and 26 add \(wb/2\) to a middle contribution \(13wb\). The strict gaps around the fixed factor 2 imply
\[
U_3\sim wb,\qquad \mathcal F_3=\{\{1,4\},\{2,4\}\}.
\tag{6}
\]
These are interval output families, while \(U_2,U_3\) remain the original unrestricted minima.

## 5. All four-cell outputs and sufficient final outputs

The candidates
\[
Q_4^a=1\mid234\mid5\mid67\quad(145),\qquad
Q_4^b=1\mid234\mid56\mid7\quad(146)
\]
both have risk \((c_0+o(1))w\). In the first, the non-234 contribution is \(H_5+r(67)+H_1\sim w\); in the second \(r(56)\sim w\), since its minority mass is \(w/b^2(1+o(1))\) and its total mass is \(we^{b^2}/b^2(1+o(1))\).

Here is a complete exclusion of the other interval four-cell outputs at scale \(O(w)\).

First, atom 1 must be singleton. Its pair risks with all other atoms diverge relative to \(w\): \(r(12)\sim wb/2\), \(r(13)\sim2wb^2\), \(r(14),r(16)\sim wb^3/2\), \(r(15)\sim we^{b^2}b/2\), and \(r(17)\sim\sqrt w\,b^3/2\).

Second, atom 5 cannot share a cell with any of \(2,3,4,7\), because
\[
r(25)\sim wb^2,\qquad r(35)\sim12wb,\qquad
r(45)\sim wb,\qquad r(57)\sim wb.
\tag{7}
\]
These are immediate applications of (2); in the new pair 35 its minority mass is \(12w/b+w/b^2\). In particular, 5 and 7 require different cells. Interval contiguity ensures that the cell containing 7 cannot contain 2,3,4 either, since it would then also contain 5.

After singleton 1, only three cells remain. Two are needed for the separated atoms 5 and 7, and neither can contain 2,3,4. Thus all of 2,3,4 must occupy the third cell. Atom 6 must join 5 or 7: making it singleton requires a fifth cell, and adjoining it to 234 crosses atom 5. This leaves exactly the two displayed candidates. Every other interval four-cell partition contains a forbidden pair and has risk divided by \(w\) tending to infinity.

It follows, using Section 3, that
\[
U_4\sim c_0w,\qquad \mathcal F_4=\{\{1,4,5\},\{1,4,6\}\}.
\tag{8}
\]
This exclusion is intentionally about interval outputs. It does not falsely claim that all noncontiguous four-cell partitions outside these two have super-\(w\) risk. Such partitions are already covered by the unrestricted flat-optimum argument; for example \(1\mid2346\mid5\mid7\) has \(O(w)\) risk and is not an allowed interval output.

For the last capacities it suffices to certify the actual candidates
\[
Q_5=1\mid2\mid34\mid5\mid67\quad(1245),\qquad
Q_6=1\mid2\mid3\mid4\mid5\mid67\quad(12345).
\]
Let \(d_{ij}=r(ij)-H_i-H_j\ge0\). Equations (3)–(4) give \(d_{34}=o(w)\), \(d_{67}=o(w)\), and
\[
R(Q_5)=H_0+d_{34}+d_{67}\sim w,\qquad
R(Q_6)=H_0+d_{67}\sim w.
\]
Since the original unrestricted minima obey \(H_0\le U_k\le R(Q_k)\),
\[
U_5\sim w,\qquad U_6\sim w,\qquad
Q_5\in\mathcal F_5,\quad Q_6\in\mathcal F_6
\tag{9}
\]
eventually. No uniqueness or complete classification of \(\mathcal F_5,\mathcal F_6\) is needed or asserted.

There are only finitely many comparisons above. Their strict limiting margins give one finite \(b_0\) such that all legality, exact output-family statements, and final factor-2 memberships hold for every real \(b\ge b_0\). No numerical parameter selection is used.

## 6. Exact independent fees: a positive denominator

Write \(z_j=\sum_{i\le j}m_i\). In every E a surviving token's displacement costs exactly \(|z_d-z_b|\). Over any sequence, its cumulative paid movement is at least its initial-to-final displacement. This remains true with S inserted at any time and with arbitrary finite backtracking.

By (5)–(6), the initial token is at cut 3 and a three-cell output has cut pair 14 or 24. Its nearest possible final site is cut 2, at distance
\[
|z_3-z_2|=m_3=\varepsilon,
\]
whereas distance to 4 is \(m_4=w\) and to 1 is \(m_2+m_3=w+\varepsilon\). For \(b>16\), this gives the all-path lower bound \(a_2\ge\varepsilon\).

Equality is achieved by the legal first-stage path
\[
123\mid4567
\xrightarrow{S_4}123\mid4\mid567
\xrightarrow{E_{3\to2}}12\mid34\mid567.
\tag{10}
\]
E truly merges 123 with 4 into 1234, then resplits at cut 2, keeping 567 outside. It moves atom 3 of mass \(\varepsilon\). Thus \(a_2=\varepsilon>0\).

The remaining independent minima are zero, witnessed by the legal refinements
\[
14\xrightarrow{S_5}145,\qquad
145\xrightarrow{S_2}1245,\qquad
1245\xrightarrow{S_3}12345.
\tag{11}
\]
All endpoints have been certified in (6), (8), (9). Nonnegative charges give
\[
\boxed{A_7=a_2+a_3+a_4+a_5=\varepsilon=\frac{16w}{b}.}
\tag{12}
\]
The cheapest first stage ends at 24, while the zero-cost next stage starts at 14. The definition of \(A_7\) allows that mismatch; it is not a free change of the actual three-cell output.

## 7. All-path serial lower bound and actual attainment

Take any legal complete path, allowing arbitrary finite E counts, reversals, and all permitted S timing. Its original token starts at cut 3. At its actual four-cell output, that same surviving token must occupy a site in 145 or 146, hence in \(\{1,4,5,6\}\). The shortest possible displacement is
\[
\min\{|z_3-z_1|,|z_3-z_4|,|z_3-z_5|,|z_3-z_6|\}=w.
\]
Indeed the first distance is \(w+\varepsilon\), the second \(w\), and the last two are larger. The cumulative movement of this token alone is at least \(w\); all other charges are nonnegative. Hence
\[
B_7\ge w.
\tag{13}
\]
This lower bound covers every legal local path, not just shortest individual stages or a selected algorithm. It does not fix later outputs, bound total E count, or bound cumulative mass.

The matching single complete path is
\[
\begin{aligned}
P_2=123\mid4567
&\xrightarrow{S_1}1\mid23\mid4567\\
&\xrightarrow{E_{3\to4}}P_3=1\mid234\mid567\\
&\xrightarrow{S_5}P_4=1\mid234\mid5\mid67\\
&\xrightarrow{S_2}P_5=1\mid2\mid34\mid5\mid67\\
&\xrightarrow{S_3}P_6=1\mid2\mid3\mid4\mid5\mid67.
\end{aligned}
\tag{14}
\]
In cut notation this is \(3\to13\to14\to145\to1245\to12345\). The only E acts on adjacent cells 23 and 4567, truly merges them into 234567, and resplits at cut 4. Its cost is the moved mass \(m_4=w\). Every later action is an ordinary split, with one S in each of the four stages.

The initial token moves from 3 to 4; the other tokens are born at 1,5,2,3 and keep their ordered identities. At each output every transaction has committed and the buffer is released. This gives actual shared outputs and token continuation, without replacing them by a sum of independently chosen stages. Therefore \(B_7\le w\). Combined with (12)–(13), it proves (1).

The argument does not require expressing \(B_N\) as a minimum sum of local distances. A general matching-and-gluing formula is separately established in AUTHOR_GEOMETRY.md, but the main counterexample is already proved by the direct path and all-path token lower bound above.

## 8. All intermediate risks, residence, and other costs

The full path (14) has the following different serving-state risks:

| State | Exact TOTAL risk | Leading order |
|---|---|---|
| \(P_2\) | \(r(123)+r(4567)\) | \(3wb^2\) |
| after first S | \(H_1+r(23)+r(4567)\) | \(wb^2\) |
| E real merge | \(H_1+r(234567)\) | \(wb^3\) |
| \(P_3\) | \(H_1+r(234)+r(567)\) | \(wb\) |
| \(P_4\) | \(H_1+r(234)+H_5+r(67)\) | \(c_0w\) |
| \(P_5\) | \(H_1+H_2+r(34)+H_5+r(67)\) | \(w\) |
| \(P_6\) | \(H_0+d_{67}\) | \(w\) |

Initially \(P_2\) uses \(U_2\). Upon entering stage \(2\to3\), it immediately uses \(U_3\), as do the first S, real E merge, and E completion. Subsequent stage entries carry \(P_3,P_4,P_5\) but immediately use \(U_4,U_5,U_6\), respectively. Their entrance ratios are asymptotic to \(b/c_0,c_0,1\). The real first-stage merge divided by \(U_3\) is asymptotic to \(b^2\). No constant transient-quality guarantee is claimed; these are the actual risks of this witness, not an all-path transient lower bound.

The first S raises residency from 2 to 3. E creates one merged buffer to reach 4 while still serving its old three-cell partition; merged-route submission still has 4 resident objects and serves the real two-cell merge. Releasing the two old cells leaves 3 then 2 resident objects while the merge continues to serve. One new cell returns residency to 3; its reports are prepared while the merge serves, and the resplit commits \(P_3\). Later S actions reach 4,5,6 resident cells. Thus the first stage has peak 4, and the four original ceilings \(4,5,6,7\) are all respected. The global peak is six.

The independent first-stage witness (10) likewise has one E and one S, peak residence 4, and the real E risks
\[
r(123)+H_4+r(567),\qquad
r(1234)+r(567),\qquad
r(12)+r(34)+r(567).
\tag{15}
\]
All use the original stage denominator \(U_3\). Buffer creation repeats the first risk; merge submission, old-cell release and preparation repeat the second; resplit commits the third. The independent remaining stages in (11) are S-only, with their entrance and post-split risks normalized against their respective new original denominators.

The population source, prefix class masses, candidate masks and risk comparisons, rejected proposals, exact reports, token records, route updates and storage are separate offline resources. No low computational cost follows from one paid E. These costs have not been measured as a trained implementation, and \(\mathcal M\) is not a count of physical writes.

## 9. Scope, provenance, and auxiliary tools

The new source uses a strictly positive vanishing independent cost instead of the zero independent costs of the old M15 obstruction. The \(16w/b\) atom changes the first two flat scales with fixed limiting margins \(13/3>2\) and \(3/2<2<27/2\); this is why simply appending an arbitrary atom was not sufficient.

R1's four-cut \(K=2\) theorem does not extend to this six-cut setting. R2's transient theorem supplies no composition bound here. The single-encoder TV laws in N4–N13 are not the serial cumulative charges in (1).

AUTHOR_GEOMETRY.md also records general token matching, genuine stage gluing, and an abstract conditional family criterion. The latter has not been asserted for Shannon families and is not used to prove (1); its \(N\)-dependent coefficient is not an unconditional positive answer. The abstract six-atom mask example there is expressly not a source-level counterexample. The only main negative example claimed in this batch is the fully certified seven-atom family above.

No external originality, neural training advantage, or arbitrary update-model claim is made. This resolves the frozen comparison question and does not open a new batch.
