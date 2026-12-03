# R7: one new cell can force arbitrarily many old-token moves

P09-R7-JUMP-ACTION-COUNT · 2026-10-27. Pure analytic construction.

**The frozen action-count question has a complete negative answer.** There is a recursively specified family of legal sources with N=2a→∞, unique exact interval optima P_a and Q_(a+1), and
\[
U_{a+1}<U_a/2,\qquad D(P_a,Q_{a+1})\le\beta/2,\qquad
J_{\rm jump}(P_a;a,a+1)=a-1.
\tag{1}
\]
Thus J_jump/(b−a)=a−1→∞ although b−a=1. Every qualified exact target and every minimum ordered injection are covered. The construction also forces all old tokens to move under any ordered injection into its unique exact target, but no conclusion about arbitrary factor-2 output paths is made.

This answers only R7's fixed-current reconstruction interface. It does not refute R6, prove divergence of R5's cumulative optimum, establish that these capacities are actual anchors from 2, or exclude other full-path mechanisms.

## 1. Original objective and induction invariant

Use the frozen normalized positive masses, strictly increasing interior binary posteriors, natural-log Shannon TOTAL risk, and original unrestricted deterministic at-most-k minima U_k. The accepted affine-report intervalization supplies an exact k-cell interval optimizer attaining the original U_k. Strict concavity and distinct posteriors make U_(k−1)>U_k for 2≤k≤N: split a nonsingleton cell of an exact (k−1)-cell optimum. These facts do not intervalize a physical path.

We construct a source on 2a atoms with the following invariant, starting at a=2:

1. Its unique exact a-cell interval optimum P has cuts 2,4,…,2a−2, hence pairs (1,2),(3,4),…,(2a−1,2a).
2. Its unique exact (a+1)-cell interval optimum Q has cuts 1,3,…,2a−1, hence singleton endpoints and the intervening pairs (2,3),(4,5),….
3. U_(a+1)<U_a/2.
4. The first-cell reports satisfy q_Q<q_P.

The four-atom base is auxiliary. The delivered family starts after one extension, at N=6,a=3; every delivered member satisfies N≥5 and 2≤a≤N−2.

## 2. Four-atom base with strict unique optima

For sufficiently small w>0, set
\[
m_1=m_4=(1-2w)/2,\quad m_2=m_3=w,\qquad
(x_1,x_2,x_3,x_4)=(w^2,1/4,3/4,1-w^2).
\tag{2}
\]
These are positive normalized masses and strictly ordered interior posteriors. As w→0, all three two-cell interval partitions have risks
\[
R(12|34)=\tfrac12w\log(1/w)+O(w),\qquad
R(1|234)=R(123|4)=w\log(1/w)+O(w).
\tag{3}
\]
Thus P=12|34 is uniquely optimal. The three three-cell risks are
\[
\begin{aligned}
R(1|23|4)&=2w\log2+O(w^2\log(1/w)),\\
R(12|3|4)=R(1|2|34)&=\tfrac14w\log(1/w)+O(w).
\end{aligned}
\tag{4}
\]
Thus Q=1|23|4 is uniquely optimal, and U_3/U_2→0. Fix one sufficiently small w satisfying these strict comparisons and U_3<U_2/2; no numerical evaluation is performed. Its first reports obey q_Q=w²<q_P=(m_1w²+w/4)/(m_1+w).

## 3. Two-atom extension

Fix an old source satisfying the invariant. Define
\[
\kappa(q)=-\log(1-q),\qquad
\kappa(q_Q)<c<\kappa(q_P).
\tag{5}
\]
The midpoint is a possible c. First choose a sufficiently small fixed λ∈(0,1/4), as below; then choose v>0 sufficiently small with λ fixed. Prepend two atoms:
\[
\begin{array}{c|ccc}
 &\text{new 1}&\text{new 2}&\text{old }i\\ \hline
\text{mass}&1-\lambda-v&v&\lambda m_i\\
\text{posterior}&v^2&t(v)=c/\log(1/v)&x_i .
\end{array}
\tag{6}
\]
For small v these are positive normalized masses and
0<v²<t(v)<x_1<⋯<x_(2a)<1. This is an actual Shannon source, not an abstract cut pattern.

The claimed new unique optima at capacities a+1 and a+2 are
\[
P^+=(\text{new 1,new 2})\,|\,P,\qquad
Q^+=\{\text{new 1}\}\,|\,
(\text{new 2 attached to the first cell of }Q)\,|\,
(\text{remaining cells of }Q).
\tag{7}
\]

## 4. Exclude every first cell touching an old atom

Such an interval cell contains at least old atom 1. Put A=m_1x_1>0. Its positive-label mass is at least λA. At fixed λ as v→0, its report is at most λ/(1−λ); finitely many possible first cells therefore all have report at most 3λ for sufficiently small v. Since h(q)≥q log(1/q), its risk is at least
\[
\lambda A\log(1/(3\lambda)).
\tag{8}
\]
Choose λ∈(0,1/4) so small that
\[
A\log(1/(3\lambda))>2\log2.
\tag{9}
\]
This choice precedes v. At each capacity in (7), the new pair followed by an old optimum is an admissible competitor costing at most λ log2+o(1) as v→0. For sufficiently small v this is less than (3/2)λ log2, whereas (8) exceeds 2λ log2. All first cells touching old atoms are excluded. This proves the required separation against every possible first interval cell.

## 5. First-order costs and finite optimizer gaps

The new pair has mass 1−λ and positive-label mass
(1−λ−v)v²+vc/log(1/v). Using h(u)=u log(1/u)+u+O(u²),
\[
r(\text{new 1,new 2})=cv+o(v).
\tag{10}
\]
Each new atom separately has risk o(v): atom 2 uses h(t(v))→0 and atom 1 contributes O(v² log(1/v)).

For a fixed old cell of mass M>0 and report q∈(0,1), scaling its mass to λM and attaching new atom 2 changes risk by
\[
v\{h(q)+(t(v)-q)h'(q)\}+o(v)
=\kappa(q)v+o(v).
\tag{11}
\]
Here h(q)−q h'(q)=−log(1−q). Errors are o(v) for fixed λ,M,q, uniformly over the finite collection of old interval partitions. Each old source is fixed before constructing its successor.

After Section 4, every remaining exact k-cell interval partition, for k=a+1 or a+2, has exactly one of these types:

* A: the first cell is the new pair; an old exact (k−1)-cell partition follows.
* B: new atom 1 is singleton and new atom 2 is attached to a nonempty initial old cell; deleting the new atoms leaves an old exact (k−1)-cell partition.
* C: both new atoms are singleton; an old exact (k−2)-cell partition follows.

For types A and B the old term is λ times an old partition risk. At old counts a and a+1, uniqueness and finitely many strict positive gaps ensure that the old optimizer remains the unique minimizing old partition within each type for all sufficiently small v. No uniform-in-N perturbation margin is claimed.

Type C costs at least λU_(k−2), while A and B cost λU_(k−1)+O(v). The strict gain U_(k−2)−U_(k−1)>0 excludes C. These counts are valid even at the base extension, where k−2=1 at the coarse capacity.

At new coarse capacity a+1 the surviving alternatives are
\[
\text{A}: \lambda U_a+cv+o(v),\qquad
\text{B}: \lambda U_a+\kappa(q_P)v+o(v).
\tag{12}
\]
Because c<κ(q_P), A uniquely wins, giving P^+. At new fine capacity a+2:
\[
\text{A}: \lambda U_{a+1}+cv+o(v),\qquad
\text{B}: \lambda U_{a+1}+\kappa(q_Q)v+o(v).
\tag{13}
\]
Because κ(q_Q)<c, B uniquely wins, giving Q^+. This exhaustive classification certifies both optima against all interval partitions; accepted intervalization identifies their values with the original unrestricted U_k.

## 6. Close the induction and define the growing family

At fixed λ,
\[
\frac{U^+_{a+2}}{U^+_{a+1}}
\longrightarrow \frac{U_{a+1}}{U_a}<\frac12
\quad(v\downarrow0).
\tag{14}
\]
Thus strict halving persists. The new Q first report is v²; the new P first report is
\[
\frac{(1-\lambda-v)v^2+vt(v)}{1-\lambda}>v^2,
\tag{15}
\]
since t(v)>v². The first-report order is renewed.

New P cuts are 2 followed by old P cuts shifted by 2; new Q cuts are 1 followed by old Q cuts shifted by 2. These are exactly the next even and odd cut sets. Atom count increases by 2 and each capacity by 1.

At each step choose λ satisfying (9), then v in the nonempty sufficiently-small interval where all finitely many strict conditions hold. This specifies genuine finite sources recursively for every a≥2, without a uniform mass or precision lower bound. Use a≥3 for the delivered legal N→∞ family. These analytic parameter choices involve no numerical run or scan.

The adjacent b=a+1 is automatically the first integer capacity after a satisfying U_b<U_a/2; there is no intermediate capacity requiring certification.

## 7. All qualified targets and all minimum injections

For each family member P is unique, and O_(a+1) consists of the single Q. Old cuts are 2i, 1≤i≤a−1, and target cuts are odd. Two ordered injections are
\[
2i\mapsto2i-1,\qquad 2i\mapsto2i+1.
\]
Their costs are respectively Σ_(i=1)^(a−1)m_(2i) and Σ_(i=1)^(a−1)m_(2i+1), whose sum is exactly
\[
\sum_{j=2}^{2a-1}m_j=\beta.
\tag{16}
\]
Hence the true minimum injection costs at most β/2, so the unique Q is qualified.

Every target is odd and every old site is even. Every ordered injection therefore moves all a−1 old tokens, including every true minimum injection. Minimum injections exist by finiteness. Thus
\[
J_{\rm jump}(P;a,a+1)=a-1,\qquad
\frac{J_{\rm jump}}{b-a}=a-1=\frac N2-1\longrightarrow\infty.
\tag{17}
\]
All target and matching ties in the definition are covered. No absolute C can satisfy the frozen bound.

## 8. Actual execution and resource accounting

Section 7's injections are cost witnesses. Execute a true minimum injection into Q. Since b=a+1, there are no early S stages. Move right-moving tokens right-to-left and then left-moving tokens left-to-right; accepted minimum-injection avoidance and ordering make each one a legal E between its current adjacent cells, using the same token. Finish with the single S at the unmatched target.

This realization has M=D≤β/2, exactly J=a−1 E actions, and one S. It inherits the specified actual P and commits Q with no new free initialization. Wider-path repeat movements remain chargeable; proof comparisons are not physical free copies.

At allowance K=a+1, each E starts with q=a complete cells. Resident counts including the merge buffer are q,q+1,q+1,q,q−1,q,q; final S gives K cells. Thus W≤K, within the unchanged K+1 ceiling. Outputs have no unfinished transaction or buffer, and token identities persist.

For every E on actual adjacent cells A,B, record
\[
R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\tag{18}
\]
Buffer creation serves P; merged-route commit, old-cell releases and report preparation serve P^-; resplit commits P'. S serves its old state until refinement commits. Stage entry and every E, buffer and S state use original U_(a+1)>0, including true merge states. No smaller-capacity denominator or new transient ceiling is introduced. A global initial P_2 uses U_2.

This designated a need not be an actual anchor of a path initialized at 2. R6's full-path M≤βL/2, J≤Σ(a_s−1), S=N−3, W≤K remains valid. R7 prevents replacing that action estimate by a universal per-jump C(b−a) argument; it does not prove every shared full path has superlinear actions.

Source construction/access, prefix masses, exact optima and strict-gap certification, full-target/minimum-injection certification, report precision, rejected comparisons, route selection/writes, token records, logs and storage remain separate offline costs. Tiny parameters may require large precision. No total-computation or training advantage is asserted.

## 9. Scope and bounded pause

This batch ends at the complete negative R7 endpoint. R6 remains true. General cumulative constant mass, alternative linear-action full paths, external originality and whole-project practical obligations remain open.

The direct human request was to finish current progress and pause. Live STOP mode explicitly allows the already-running R7's bounded consolidation and one necessary formal review. No successor task, new direction, scientific numerical run or training is opened. After delivery this worker stays paused until a new direct human resume instruction.
