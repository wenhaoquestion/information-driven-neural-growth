# M9: adjacent witnesses, threshold-preserving exchanges, and the remaining composition gap

P09-M9-ADJACENT-COMPOSITION, 2026-10-25. All logarithms are natural. This
batch proves new reductions and quantitative exchange results, but does
not settle the universal constant-versus-divergence question. No legal
family with divergent full/adjacent ratio has been established either.

## 1. The question and the actual scope of the result

Keep exactly six original atoms with positive masses p_i>=gamma summing
to one, six distinct interior binary posteriors t_i, and Shannon total
risk

\[
R(P)=\sum_{S\in P}m_Sh(x_S),\quad
H_0=\sum_i p_ih(t_i),\quad U_k=\min_{|P|\le k}R(P).
\]

All flat minima and hierarchy prices permit arbitrary noncontiguous
deterministic cells. Write Q preceq P when Q refines P, and put

\[
\tau_{k,k+1}=\min_{Q\preceq P,\ |P|\le k,\ |Q|\le k+1}
\max\{R(P)/U_k,R(Q)/U_{k+1}\},\qquad
T=\max\{\tau_{23},\tau_{34},\tau_{45}\}.
\]

Each adjacent price chooses its own pair of partitions. The open target is
a source- and gamma-independent C with tau2345<=C T, or a legal source
family disproving every such C. M8's worst-source order does not resolve
this source-by-source comparison.
Here tau2345 minimizes max_k R(P_k)/U_k over one nested chain with
|P_k|<=k for all k=2,3,4,5.

The new results of this batch are:

1. **Adjacent joint intervalization:** each unrestricted adjacent problem
   admits a witness with both levels contiguous and price at most twice
   its optimum. This is proved by a weighted-report argument, not inferred
   from flat interval optimality.
2. **Threshold-preserving composition:** explicit whole-cell exchanges
   yield one full chain of price <=2t or <=3t under stated containment
   hypotheses. A common coarse ancestor reduces the failure of these
   exchanges to small crossing configurations; joint interval witnesses
   reduce these further.
3. **Pair insertion:** a low-price middle edge can be made to retain an
   affordable original pair at additive merge cost, apart from one precise
   quartet configuration. This gives further conditional full-chain bounds.
4. **Entropy-controlled replacements:** a minority-label-mass inequality
   gives an ancestor-preserving six-atom exchange. A separate three-cell
   entropy tradeoff rules out a proposed low-baseline guard mechanism.

None of these conditional statements is promoted to a universal C. The
remaining obstruction is finding compatible ancestors for the three
separate low-price interval witnesses, including the listed crossing
configurations. No full-chain lower bound is obtained from a failure of
one exchange.

## 2. Exact capacities and the middle-edge criterion

**Proposition 1.** Every at-most 2/3/4/5 chain can be changed to an exact
2/3/4/5 chain whose kth partition refines the original kth partition.
Every risk therefore weakly decreases. The same holds for each adjacent
pair, so exact and at-most prices agree.

First refine the finest partition to five cells. Suppose an exact-(k+1)
partition has been constructed and refines the old capacity-k partition.
The old partition has at most k cells, so two of the current k+1 cells lie
inside one old cell. Merge those two. The resulting exact-k partition
still refines the old capacity-k partition and coarsens the newly chosen
finer level. Repeat downward. This preserves the whole chain; no
contiguity or independent exactification of levels is assumed.

For t>=1 define exact middle-layer extension sets

\[
\begin{aligned}
A_3(t)=\{P_3:\;&R(P_3)\le tU_3,\quad
\exists P_2\succeq P_3:\ R(P_2)\le tU_2\},\\
B_4(t)=\{Q_4:\;&R(Q_4)\le tU_4,\quad
\exists Q_5\preceq Q_4:\ R(Q_5)\le tU_5\}.
\end{aligned}\tag{1}
\]

The subscripts specify exact cell counts. Finiteness and Proposition 1 give

\[
\boxed{\tau_{2345}\le t\iff
\exists P_3\in A_3(t),\ Q_4\in B_4(t):\ Q_4\preceq P_3.}\tag{2}
\]

T guarantees that A3(T) and B4(T) are nonempty, and that some affordable
3/4 edge exists. Its endpoints need not belong to the two extension sets.
This is the precise compatibility requirement still to be proved at a
universal multiple of T. Full details are in `threshold_sets.md`.

## 3. A lawful factor-two reduction to interval adjacent witnesses

**Theorem 2.** For each k=2,3,4 and positive lambda,mu, the minimum of

\[
\lambda R(P_k)+\mu R(P_{k+1}),\qquad P_{k+1}\preceq P_k,
\quad |P_k|\le k,\ |P_{k+1}|\le k+1,
\tag{3}
\]

has a jointly contiguous exact-capacity minimizer. Consequently

\[
\boxed{\tau_{k,k+1}\le\tau^{\rm int}_{k,k+1}
\le2\tau_{k,k+1}.}\tag{4}
\]

Here the middle quantity restricts BOTH levels to contiguous cells. It is
not merely a flat quantizer result.

Take an exact minimizer of (3). For its fixed k+1 aggregate fine cells,
the coarse operation merges one pair. Replace it by a cheapest pair. The
accepted scalar Bernoulli pair-merge interface permits choosing this pair
adjacent in the order of fine posterior means, with ties ordered together.
Thus the parent groups are consecutive in that fine-report order, and
both fine reports q_j and parent reports a_parent(j) are nondecreasing.

Freeze these reports. The loss of assigning an original posterior t to
leaf j is affine:

\[
\ell_j(t)=\lambda\mathrm{CE}(t,a_{\rm parent(j)})
+\mu\mathrm{CE}(t,q_j)=c_j-\beta_jt,
\]
\[
\beta_j=\lambda\operatorname{logit}(a_{\rm parent(j)})
+\mu\operatorname{logit}(q_j).
\tag{5}
\]

The slopes beta_j are nondecreasing. Assign each original atom to a leaf
minimizing its frozen affine loss. The lower envelope admits nondecreasing
minimizing indices as t increases, so nonempty fine cells are intervals.
Each parent is a consecutive collection of leaf indices, so it also forms
an interval. Equal beta values force equal fine and parent reports because
both increments in (5) are nonnegative and the weights are positive;
their identical lines may use a single representative. Other ties can be
resolved in order. Empty cells are allowed at this intermediate at-most
step.

This deterministic reassignment does not increase the frozen-report sum.
Refitting every nonempty report to its actual cell mean does not increase
it either, and yields the true Shannon-risk sum. Global minimality means
the resulting jointly interval hierarchy is also a minimizer. Split fine
intervals along atom boundaries to exact k+1, then split parents along
whole fine intervals to exact k. Both operations weakly decrease risk and
preserve contiguity and nesting.

Finally use lambda=1/U_k, mu=1/U_{k+1}. The unrestricted minimax witness
has normalized sum <=2 tau_{k,k+1}; the interval sum minimizer has no
larger sum, and each of its ratios is bounded by that sum. This proves
(4). No claim that the minimax optimum itself is supported by a weighted
sum is required.

The complete proof and tie handling are in `interval_witness.md`; an
independent check is in `interval_witness_review.md`. We may now choose
three separate jointly interval adjacent witnesses at threshold 2T.
They still need not share middle layers. The one-merge parent argument
does not prove interval optimality for a complete four-level hierarchy,
and the output hierarchy and all lower-bound comparisons remain
unrestricted.

## 4. Whole-cell containment gives quantitative composition

For disjoint cells S,W, entropy concavity gives R(S union W)>=R(S)+R(W).
Consequently if a cell C contains two whole cells B1,B2, then

\[
R(B_1\cup B_2)\le R(C).\tag{6}
\]

If P has risk X and Q has risk Y, merging two Q-cells contained in one
P-cell therefore produces a partition Q-minus of risk at most X+Y.

**Theorem 3.** Let P3 preceq P2 be a threshold-t 2/3 witness and Q5 preceq
Q4 a threshold-t 4/5 witness.

* If Q4 refines P2 and two Q4-cells lie in one P3-cell, merge them to P3'.
  Then
  \[
  Q_5\preceq Q_4\preceq P'_3\preceq P_2,\qquad
  R(P'_3)\le t(U_3+U_4)\le2tU_3,
  \]
  so the full price is <=2t.
* Without Q4 preceq P2, perform the same first merge whenever its
  containment certificate exists. If two resulting P3'-cells lie in one
  P2-cell, merge them to P2'. Its risk is at most
  \[
  R(P'_2)\le t(U_2+U_3+U_4)\le3tU_2.
  \]
  Together with the unchanged bottom witness this gives a full price <=3t.

These statements permit arbitrary noncontiguous cells and compare every
level with its original global U_k. At t=2T, when their hypotheses hold
for the interval witnesses supplied by Theorem 2, they give source-specific
bounds 4T and 6T respectively. No existence of the containment certificates
is inferred merely from the three adjacent prices.

### What remains with a shared two-cell ancestor

Suppose both P3 and Q4 refine P2. One P2-cell O is unsplit in P3, while
the other S is split into two. The first exchange succeeds whenever O
contains at least two Q4-cells. Otherwise O is itself a Q4-cell and S has
three Q4-cells. If either P3-cell in S is an original singleton, the other
P3-cell contains two whole Q4-cells and the exchange again succeeds.

On six atoms, a failure therefore reduces to a four-atom S split 2+2, or
a five-atom S split 2+3. The full noncontiguous list is proved in
`threshold_sets.md`. In particular every shared P2 of shape 3+3 is covered
by the <=2t theorem.

With both witnesses contiguous, the remaining local patterns, up to
reflection, are only

\[
\begin{array}{c|c}
P_3|_S&Q_4|_S\\\hline
12\mid34&1\mid23\mid4\\
12\mid345&1\mid234\mid5\\
12\mid345&1\mid23\mid45.
\end{array}\tag{7}
\]

O is the other whole coarse cell. The noncontiguous possibility of two
crossing pairs in the five-atom block disappears under intervalization.
These patterns are failures of the stated containment exchange, not
counterexamples to unrestricted composition. Q4 may also cross P2, a
separate unresolved ancestor-alignment issue.

## 5. Inserting an affordable fine pair into a middle edge

Write d_e for the Jensen gap of an original pair e. An exact-five
partition retaining only e has total risk H0+d_e.

**Lemma 4.** Suppose Q4 refines P3 and an original pair e lies in a P3-cell.
Unless Q4 consists of two pairs each hit by a different endpoint of e,
one can obtain Q4' refining P3 and containing e with

\[
R(Q'_4)\le R(Q_4)+d_e.\tag{8}
\]

If e already lies in a Q4-cell, use Q4. Otherwise Q4 has a triple or two
pairs. In the triple case, retain a pair in that triple disjoint from e;
such a pair exists because e can meet the triple in at most one endpoint.
In the two-pair case, retain a pair disjoint from e. Make these retained
atoms and e the two pair cells, leaving two singleton cells. Each retained
pair remains inside an old P3-cell, and e is inside a P3-cell by assumption.
Its retained-pair gap is at most the old total excess, giving (8).

The exceptional two-pair case forces both old pairs, hence all four of
their atoms, into the P3-cell containing e. Thus the exception can only
occur when P3 has shape 4+1+1. It is absent for shapes 2+2+2 and 3+2+1.

Outside the exceptional configuration, if P3 belongs to A3(t),
R(Q4)<=tU4, and
H0+d_e<=tU5, then (8), followed by the exact-five partition retaining e,
gives a complete chain of price <=2t. This is another real composition
certificate, but the existence of one affordable e lying inside the
appropriate P3 is not automatic. Detailed cases and independent checks
are recorded in `composition.md`.

## 6. Entropy controls two proposed obstruction mechanisms

### 6.1 Minority-label-mass replacement with the same coarse ancestor

For two original or aggregate cells D,F with 0<eta=x_F<=delta=x_D<1,
write x=m_D delta and y=m_F eta. Evaluating their KL merge objective at
the report eta gives

\[
\begin{aligned}
J(D,F)&\le m_Dd(\delta\Vert\eta)
\le x\log(\delta/\eta)\\
&\le x\log(1/\eta)
\le(x/y)H_F.
\end{aligned}\tag{9}
\]

The dropped KL term is nonpositive. Reflection gives the corresponding
minority-zero statement near posterior one. Thus comparable minority
label masses make this alternative merge cheap in original entropy.

Here is an explicit ancestor-preserving application. Suppose the
threshold-t 2/3 witness is

\[
AEC\mid D\mid FB\preceq AEC\mid DFB,
\]

H0+d_AE<=cU4, and the reflected pair D,F satisfies x<=kappa y. Then

\[
A\mid E\mid C\mid DF\mid B
\preceq AE\mid C\mid DF\mid B
\preceq AEC\mid DF\mid B
\preceq AEC\mid DFB
\tag{10}
\]

is a single full chain of price at most max(t,c,1)+kappa. Its new
three-cell risk differs from the old one by d_DF-d_FB<=kappa H_F;
its four-cell risk is H0+d_AE+d_DF; its five-cell risk is H0+d_DF.
Since H_F<=H0<=U_k, these give the asserted ratios. If a separate
threshold-t four-cell witness contains AE, c can be chosen as t.

`counterexample_route.md` proves the finite statement and the precise
heavy-anchor hypotheses under which comparable anchored merge risks
force x/y to stay bounded. This rules out one proposed extra-buffer
mechanism without silently extending those hypotheses to arbitrary sources.

### 6.2 A scale-free tradeoff for a same-half three-cell guard

**Lemma 5.** For three cells whose means all lie in (0,1/2], let

\[
H=\sum_i m_i h(x_i),\quad M=\sum_i m_i,\quad
Z=\sum_i m_ix_i,\quad R=Mh(Z/M).
\]

Some pair has merged TOTAL risk at most

\[
\boxed{\left(1+\frac1{2\log2}\right)\sqrt{HR}.}\tag{11}
\]

The reflected statement holds in the other half. No mass floor or
asymptotic parameter is used.

Order x1<=x2<=x3, and put u=H/R<=1, S=R/Z, c0=2 log2. Concavity and
the chord of h on [0,1/2] give H/Z=uS>=c0. Set q=log(1/x2) and
q0=S sqrt u.

If q<=q0, the pair 2,3 has mean at least x2 and risk at most
Z(q+1)<=Z(S sqrt u+1). Dividing by sqrt(HR)=ZS sqrt u and using
uS>=c0 gives a ratio <=1+1/c0.

If q>=q0, the label mass z12 of cells 1,2 is at most H/q<=Z sqrt u.
The function z[log(M/z)+1] is increasing for 0<z<=M. Hence their
merged risk is at most

\[
Z\sqrt u\{1+\log(M/Z)+\tfrac12\log(1/u)\}.
\]

Since log(M/Z)<=S and 1/S<=u/c0, the ratio to sqrt(HR) is at most

\[
1+\frac{u}{c_0}\{1+\tfrac12\log(1/u)\}
\le1+1/c_0.
\]

The last inequality follows from u[1+(1/2)log(1/u)]<=1 for 0<u<=1.
This proves (11).

One candidate obstruction required a same-half three-atom guard with
input entropy O(w), combined entropy O(rw), and every pair risk
Omega(rw), where r tends to infinity. Equation (11) forces some pair
to have risk O(sqrt(r)w), contradicting those simultaneous requirements.
The candidate was never a realized six-state source or a full-chain
lower bound. Its failure and the complete guard proof are saved in
`interval_composition.md`.

## 7. What is and is not resolved

Theorem 2 reduces the input witnesses, with a controlled factor two, to
jointly contiguous adjacent chains. Theorems 3 and Lemma 4 identify
concrete certificates that connect such witnesses without changing the
source or its denominators. Equations (9)--(11) exclude two natural
attempts to create additional large hierarchy cost while suppressing the
original entropy baseline.

These results do not yet guarantee a certificate for every source. In
particular they do not show how a threshold-2T 3/4 witness always supplies
an affordable edge between A3(C T) and B4(C T), when the chosen witnesses
have crossing coarse ancestors or one of the local patterns (7).
The 4+1+1 exception in Lemma 4 is likewise a failed sufficient repair,
not evidence of divergence.

No universal finite C has been proved in this batch. No family has been
proved to satisfy both all three adjacent upper bounds and an
unrestricted divergent full/adjacent lower ratio. M8's worst-order result
and its fixed-exact-layer counterexamples are not substituted for either
missing conclusion.

## 8. Verification, cost, and one next question

The adjacent intervalization theorem was independently checked for
ordered parent reports, equal slopes, empty cells, exactification and
the factor-two normalized-sum implication. The containment theorem and
noncontiguous residual census were independently checked. The main
document receives a final narrow analytic check in `final_check.md`.
Earlier accepted results are used only at their named interfaces.

This batch used zero numerical or training runs and zero numerical
runtime; no installation, payment or upload was made. Only
round9_adjacent_composition was written. Failed methods are preserved in
FAILED_ROUTES.md and the analytical notes. Internal checks do not certify
external originality, training advantages, or completion of the project's
older final mathematical and actual quality/scale/cost obligations.

One next question is specific: **when the threshold-2T outer adjacent
witnesses share a two-cell ancestor, does the independent threshold-2T
3/4 witness always resolve the three interval crossing patterns (7) at
a source-independent multiple of T, allowing the chosen ancestor to be
replaced if necessary?** This is a strict remaining subproblem of the
original model, not a fixed-exact-flat-layer restriction or a change of
support size or loss. No next batch is started here.
