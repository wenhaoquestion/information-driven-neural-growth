# R3 author certificate: a seven-atom positive-denominator separation

Author work, not an independent review. The source was proposed by the
parent author after the author had inspected the M15 zero-denominator
obstruction. This note independently checks the proposed source, all
needed original Shannon TOTAL denominators, the fixed factor-two output
families, and the all-path token lower bound. It changes no frozen file
or control state. Scientific numerical evaluations, scans, and training:
zero. All asymptotics below are analytic as the real parameter b tends
to infinity.

## 1. Exact statement and legal source

Put w=exp(-b^3), epsilon=16w/b, and define exactly seven indivisible
original atoms by

| i | m_i | x_i |
|---|---|---|
| 1 | sqrt(w) | w^2 |
| 2 | w | b^-2 |
| 3 | epsilon=16w/b | 1/4 |
| 4 | w | 1-b^-1 |
| 5 | w exp(b^2)/b^2 | 1-exp(-b^2) |
| 6 | w | 1-exp(-2b^2) |
| 7 | 1-sum_{i=1}^6 m_i | 1-w^2 |

For every sufficiently large b, all masses are positive and sum to one,
and 0<x_1<...<x_7<1. In particular the inserted atom 3 is an original
indivisible source atom; it is not created by an execution-time split.
The actual joint source is P(X=i,Y=1)=m_i x_i and
P(X=i,Y=0)=m_i(1-x_i).

For a nonempty original-atom set A write

\[
 r_A=m_Ah(\bar x_A),\quad H_i=m_i h(x_i),\quad
 H_0=\sum_{i=1}^7H_i,\quad d_{ij}=r_{ij}-H_i-H_j.
\]

Here h is binary Shannon entropy with natural logarithms. The original
U_k minimizes the TOTAL risk over every deterministic at-most-k
partition, including noncontiguous cells. Interval outputs are denoted
by their cut sets in {1,2,3,4,5,6}. Let c_0=1+2 log 2.

For all sufficiently large b, the exact conclusions are

\[
\boxed{A_7=\epsilon=16w/b>0,\qquad B_7=w,
\qquad B_7/A_7=b/16.} \tag{1}
\]

Thus the fixed-N=7 legal family disproves the existence of the absolute
finite C in the frozen R3 question. Factor 2 is never varied with b.

## 2. Why interval calculations give the original flat U_k

The following flat-optimum argument applies to arbitrary finite N,
including this seven-atom source. Fix the posterior reports q of a
globally optimal deterministic at-most-k partition. Its per-unit-mass
loss at posterior x is

\[
 \ell_q(x)=-\log(1-q)+x\log\frac{1-q}{q}.
\]

All reports are interior. Sort distinct reports by q. Their affine
slopes strictly decrease, so assigning each ordered x_i to a minimizing
report, with a consistent ordered rule at ties, gives interval cells.
This reassignment does not increase risk. Remove empty reports and
refit the nonempty reports to their weighted means; risk cannot increase
again. Global optimality means that an interval optimum exists for the
original unrestricted problem. Since the x_i are distinct, a
nonsingleton cell admits a split with a strict entropy decrease.
Consequently every at-most-k flat minimum, k<7, has an exact-k optimum,
and the interval exact-k minimum equals the original U_k.

This statement is only about individual flat minima. It neither
intervalizes a whole path nor provides compatible consecutive outputs.
Also U_k>=H_0>0 for every k, as all original posterior entropies are
strictly positive.

## 3. Entropy bookkeeping and the two-cell layer

For a cell of mass M and minority-label mass z=o(M), use

\[
 Mh(z/M)=z[\log(M/z)+1]+O(z^2/M). \tag{2}
\]

For atom 5 the minority mass is w/b^2 and its posterior logarithm is
b^2, so H_5~w. Every other H_i=o(w); in particular the new original
entropy H_3=(16w/b)h(1/4)=o(w). Therefore

\[
 H_0\sim w. \tag{3}
\]

The following cell estimates supply every coarse and middle comparison:

\[
\begin{array}{lll}
 r_{12}\sim\tfrac12wb,&r_{123}\sim2wb^2,
     &r_{1234}\sim\tfrac12wb^3,\\
 r_{4567}\sim wb^2,&r_{34567}\sim13wb^2,
     &r_{234567}\sim wb^3,\\
 r_{567}\sim wb,&r_{345}\sim13wb,
     &r_{3456}\sim13wb,\\
 r_{2345}\sim wb^2,&r_{23456}\sim wb^2,
     &r_{34}=O(w\log b/b)=o(w),\\
 r_{234}\sim2w\log2,&r_{23}=O(w\log b/b)=o(w),
     &r_{67}=o(w).
\end{array} \tag{4}
\]

To check the new constants directly, atom 3 has one-label mass 4w/b
and zero-label mass 12w/b. Cell 123 has one-label mass
4w/b+w/b^2+o(w/b^2) against mass sqrt(w)(1+o(1)); its logarithm is
b^3/2+O(log b), giving 2wb^2. Cell 34567 has zero-label mass
13w/b+w/b^2+o(w/b^2) against total mass tending to one, giving
13wb^2. Cells 345 and 3456 have this same leading zero-label mass
against total mass asymptotic to w exp(b^2)/b^2; their logarithm is
b^2+O(log b), giving 13wb. Cell 34 has mass w(1+16/b) and
zero-label mass 13w/b, hence r_34=o(w). Cell 234 has mass
2w+16w/b and posterior tending to 1/2, proving its displayed limit.
For 23 the one-label mass is 4w/b+w/b^2 and total mass is
w+16w/b, giving its displayed small order.

For the remaining entries, cell 4567 has zero-label mass
w/b+w/b^2+o(w/b^2), cell 567 has zero-label mass
w/b^2+o(w/b^2), and cells 2345/23456 have zero-label mass
w(1+o(1)) against total mass asymptotic to w exp(b^2)/b^2.
Cells 12 and 1234 have respective one-label masses asymptotic to
w/b^2 and w against sqrt(w). Finally r_67=o(w), because its
minority-label mass is w exp(-2b^2)+O(w^2), whose entropy against
mass tending to one is o(w). These facts and (2) prove (4).

There are six interval two-cell states:

| Cut | TOTAL risk |
|---|---|
| 1 | ~wb^3 |
| 2 | ~13wb^2 |
| 3 | ~3wb^2 |
| 4 | ~wb^3/2 |
| 5 | at least r_15~(wb exp(b^2))/2 |
| 6 | at least r_15~(wb exp(b^2))/2 |

The last lower bound follows because the first cell contains atoms 1
and 5; adding other atoms cannot reduce the risk below their pair risk.
The ratios for cuts 1,4,5,6 diverge relative to cut 3, whereas the
cut-2 ratio tends to 13/3>2. The flat argument in Section 2 gives

\[
 U_2\sim3wb^2,\qquad \mathcal F_2=\{\{3\}\}. \tag{5}
\]

## 4. Complete three-cell output calculation

The fifteen interval three-cell states are exhausted by this table.

| Cuts | TOTAL risk or sufficient lower bound |
|---|---|
| 12 | ~13wb^2 |
| 13 | ~wb^2 |
| 14 | ~wb |
| 15 | ~wb^2 |
| 16 | ~wb^2 |
| 23 | ~wb^2 |
| 24 | ~(3/2)wb |
| 25 | ~(27/2)wb |
| 26 | ~(27/2)wb |
| 34,35,36 | at least r_123~2wb^2 |
| 45,46 | at least r_1234~wb^3/2 |
| 56 | at least r_15~(wb exp(b^2))/2 |

For example 14 means 1|234|567, and 24 means 12|34|567.
Rows 25 and 26 add r_12~wb/2 to the 13wb middle-cell risk.
All entries follow from (3)-(4), including all retained singleton
entropies. There are fixed strict margins around factor 2: the only
bounded candidate ratios are 1, 3/2, and 27/2. Therefore

\[
 U_3\sim wb,\qquad
 \mathcal F_3=\{\{1,4\},\{2,4\}\}. \tag{6}
\]

Again U_3 is the original all-noncontiguous optimum by Section 2,
whereas the displayed F_3 is the required interval output family.

## 5. Four-cell outputs and both remaining denominators

There are explicit four-cell candidates

\[
 Q_4^a=1|234|5|67\quad(145),\qquad
 Q_4^b=1|234|56|7\quad(146).
\]

Their risks satisfy

\[
 R(Q_4^a)\sim c_0w,\qquad R(Q_4^b)\sim c_0w. \tag{7}
\]

For (7), r_234~2w log 2; the remaining subtotal is ~w.
In Q_4^a this follows from H_5~w and r_67=o(w). In Q_4^b,
r_56~w: its zero-label mass is w/b^2(1+o(1)), its total mass
is w exp(b^2)/b^2(1+o(1)), and (2) gives r_56~w.

Here is a finite exhaustive exclusion of every other interval four-cell
state, without needing to write twenty rows. Any partition with risk
O(w) must leave atom 1 singleton: its pair risk with every other atom
diverges relative to w. The smallest such pair is 12, already
r_12~wb/2; pair 13 has risk ~2wb^2, and pairs with atoms 4,5,6,7
are still larger than w.

Moreover atom 5 cannot share a cell with any of atoms 2,3,4,7,
since

\[
 r_{25}\sim wb^2,\quad r_{35}\sim12wb,\quad
 r_{45}\sim wb,\quad r_{57}\sim wb. \tag{8}
\]

Atom 7 cannot share a cell with atoms 2,3,4 either, since their pair
risks are respectively ~wb^3, ~12wb^2, and ~wb^2. In (8),
the new pair 35 has zero-label mass 12w/b+w/b^2 and dominant
mass w exp(b^2)/b^2, giving 12wb; the other rows follow from (2).

After the singleton 1, the remaining three cells must consequently
contain atoms 5 and 7 in two different cells, neither of which can
contain 2,3,4. Thus 2,3,4 must all lie in the third cell. Because the
outputs are intervals, atom 6 can join only 5 or 7; it cannot join
234 across atom 5. The only O(w) interval outputs are precisely
Q_4^a and Q_4^b. All other interval outputs have risk/w tending to
infinity. With Section 2 and (7), this proves

\[
 U_4\sim c_0w,\qquad
 \mathcal F_4=\{\{1,4,5\},\{1,4,6\}\}. \tag{9}
\]

The interval qualifier in the preceding exclusion is essential. For
example the noncontiguous partition 1|2346|5|7 also has O(w) risk.
It is irrelevant to F_4, and Section 2 guarantees that it cannot lower
U_4 below the interval minimum. Directly its limiting coefficient is
1+3 log 3-2 log 2>c_0, consistent with (9).

For the last two capacities use the actual outputs

\[
 Q_5=1|2|34|5|67\quad(1245),\qquad
 Q_6=1|2|3|4|5|67\quad(12345). \tag{10}
\]

Their risks are

\[
 R(Q_5)=H_0+d_{34}+d_{67}\sim w,\qquad
 R(Q_6)=H_0+d_{67}\sim w. \tag{11}
\]

Indeed 0<=d_34<=r_34=o(w) and 0<=d_67<=r_67=o(w).
The original unrestricted minima obey H_0<=U_k<=R(Q_k), k=5,6.
Therefore

\[
 U_5\sim w,\quad U_6\sim w,\quad
 Q_5\in\mathcal F_5,\quad Q_6\in\mathcal F_6. \tag{12}
\]

There is no need to assert uniqueness or to restrict all other legal
F_5 and F_6 outputs. Equations (3), (11), and the unrestricted H_0
lower bound certify their exact factor-two membership eventually.

All comparisons in Sections 3-5 concern finitely many original cells
and partitions. Their limits therefore imply a single finite b_0 such
that every displayed strict factor-two inclusion/exclusion is valid
simultaneously for every real b>=b_0. No b is selected by numerical
testing.

## 6. Independent stage costs, with positive denominator

Write z_j=sum_{i<=j}m_i. Every E moves its surviving token by
|z_d-z_j|, exactly the charge in the frozen protocol. Tracking any old
token across any finite sequence of E operations gives a total charge
at least its initial-to-final distance, by the triangle inequality.
New tokens and other old tokens have nonnegative charges. This remains
true if S occurs before, between, or after moves, or if tokens revisit
old cuts.

By (5)-(6), the initial 2-cell token is at cut 3, and any admissible
3-cell output has cuts 14 or 24. The nearest possible final site of
this surviving token is cut 2, at distance m_3=epsilon, because
distance to cut 4 is m_4=w and distance to cut 1 is w+epsilon.
For b>16 this gives a_2>=epsilon. The bound is attained by

\[
 123|4567
 \xrightarrow{S\text{ at }4}123|4|567
 \xrightarrow{E:\,3\to2}12|34|567. \tag{13}
\]

The E transaction truly merges the adjacent cells 123 and 4 to
1234, leaving 567 outside, and then splits at cut 2. Its charge is
exactly the mass of atom 3, epsilon. Thus a_2=epsilon>0.

The remaining independently chosen edges have zero-charge witnesses:

\[
 14\xrightarrow{S5}145,
 \qquad145\xrightarrow{S2}1245,
 \qquad1245\xrightarrow{S3}12345. \tag{14}
\]

Every endpoint is certified by (6), (9), and (12). Nonnegativity
therefore gives a_3=a_4=a_5=0 and

\[
 A_7=\sum_{k=2}^{5}a_k=\epsilon. \tag{15}
\]

The middle endpoint in the cheapest first edge is 24, whereas the
zero-cost second edge uses 14. The definition of A_7 permits this
independent choice. It does not create a single free combined path.

## 7. All-path lower bound and a matching legal complete path

Consider any admissible complete path, with any finite number of E
operations and any allowed timing of its S operations. The original
token starts at cut 3 by (5). It remains a permanent token through the
four-cell output. By (9) its site at that output is one of 1,4,5,6.
The nearest such site is 4, with distance m_4=w: distance to 1 is
w+epsilon, and distances to 5 or 6 are greater than w. Its cumulative
paid motion alone is consequently at least w. Hence

\[
 B_7\ge w. \tag{16}
\]

This argument covers every legal operation sequence. It does not assume
a greedy route, fix the last two outputs, require monotone token
motion, or ignore moves of newly born tokens.

The matching complete path is

\[
\begin{aligned}
 P_2=123|4567
 &\xrightarrow{S\text{ at }1}1|23|4567\\
 &\xrightarrow{E:\,3\to4}P_3=1|234|567\\
 &\xrightarrow{S\text{ at }5}P_4=1|234|5|67\\
 &\xrightarrow{S\text{ at }2}P_5=1|2|34|5|67\\
 &\xrightarrow{S\text{ at }3}P_6=1|2|3|4|5|67.
\end{aligned} \tag{17}
\]

Here P_4 has cut set 145, P_5 has 1245, and P_6 has 12345.
There is one E, moving the initial cut 3 to cut 4 across atom 4 of
mass w. Each of the four stages has exactly one S. Every output is
factor-two admissible. The newborn token at 1, the old token at 4,
and subsequent new tokens at 5,2,3 retain their ordered identities;
no token is deleted, relabeled, or replaced. At every output the sole
transaction, if any, has completed and its buffer has been released.
Thus (17) is an actual continuing path, and B_7<=w. Together with
(15)-(16) it proves (1).

## 8. Real merge states, residence, and separately accounted costs

The sole E in (17) merges 23 and 4567, with atom 1 outside. Its
actual before, merge, and after risks are exactly

\[
 H_1+r_{23}+r_{4567},\qquad
 H_1+r_{234567},\qquad
 H_1+r_{234}+r_{567}. \tag{18}
\]

The full sequence of service-state risks is

| Service state | Exact risk | Leading order |
|---|---|---|
| P_2 | r_123+r_4567 | 3wb^2 |
| after first S | H_1+r_23+r_4567 | wb^2 |
| real E merge | H_1+r_234567 | wb^3 |
| P_3 | H_1+r_234+r_567 | wb |
| P_4 | H_1+r_234+H_5+r_67 | c_0w |
| P_5 | H_1+H_2+r_34+H_5+r_67 | w |
| P_6 | H_0+d_67 | w |

The two-cell initial output uses U_2. At entry to stage 2->3 and
through all states before its output, the denominator is the original
U_3, including the real merge; its normalized real-merge risk is
asymptotic to b^2. At later stage entries the immediately inherited
P_3, P_4, P_5 are normalized by U_4, U_5, U_6 respectively. Their
entry ratios are asymptotic to b/c_0, c_0, and 1. The newly committed
outputs have ratios tending to 1 at each of these stages. No transient
factor-two condition is asserted or required.

During the first stage, ordinary S raises complete residence 2->3.
E creates its one merged buffer to reach 4 resident objects while the
old partition still serves, commits the true merge with that same
residence, releases the old cells to 3 then 2 while the merge serves,
allocates the new split cell to return to 3, and commits the new
partition. These repeated service states have the corresponding risks
in (18). Peak first-stage residence is 4=K+1. The later stages use
only S and reach 4,5,6 complete cells, respectively, below their
K+1 allowances 5,6,7. Total paid mass is w, E count is 1, S count
is 4, and the overall peak residence is 6.

For the independent first-edge witness (13), the before, real merge,
and after risks of its E are

\[
 r_{123}+H_4+r_{567},\quad
 r_{1234}+r_{567},\quad
 r_{12}+r_{34}+r_{567}. \tag{19}
\]

All are normalized by original U_3 during that stage. Its one-buffer
residence is also at most 4. Its real-merge risk is asymptotic to
wb^3/2, so no hidden low-transient assumption was used to obtain a_2.

The source table, mass-prefix and posterior sums, token records,
candidate comparisons, exact reports, buffers, and routing updates
remain separately accounted implementation objects. This is an
offline analytic existence and impossibility result, not a claim that
those computations or storage are free. No training, sample-efficiency,
network-quality, or total-runtime conclusion follows.

## 9. Provenance and discarded routes

The old M15 six-source construction supplies the entropy-scale idea,
but alone has all independently selected fixed-factor-two adjacent
costs zero. Its whole-chain obstruction cannot be used as a
positive-denominator R3 counterexample. The present source inserts a
specified atom of mass 16w/b at posterior 1/4 and rechecks the new
original denominators and all necessary output families explicitly;
it is not an arbitrary-padding assertion.

Before the parent author proposed the N7 source, the author also sketched
a different six-atom multiscale candidate. It was not selected, was not
subjected to the present complete verification, and is not a second
result or dependency of this certificate. No claim about that candidate
is used here.

The result negates the exact R3 uniform composition inequality already
at fixed N=7. It does not revise R1's N=5 theorem, does not assert a
constant is optimal in any positive theorem, and does not discharge
external-originality or the project's historical full-mathematics and
actual quality/scale/total-cost obligations.

Draft correction record: during transcription the cell spellings of
cuts 145 and 146 were exchanged. They have been corrected throughout:
145 is 1|234|5|67, while 146 is 1|234|56|7. The actual attaining
path uses cuts 145,1245,12345 and only adds cut 2 and then cut 3.
This fixes notation and avoids accidentally replacing a boundary under
a claimed S; no extra free movement is used.
