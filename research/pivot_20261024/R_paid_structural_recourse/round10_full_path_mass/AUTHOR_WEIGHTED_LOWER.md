# R10 author note: weighted escape barriers and the R9 vanishing-mass control

P09-R10-FULL-PATH-MASS. Participating author contribution; not an independent review. Pure analytic work. Only this author file is written.

## 1. Status and precise scope

The R9 source family is **not** a counterexample to an absolute cumulative-mass bound. In fact, the accepted R4 physical construction gives, on that very family, a complete admissible path whose cumulative mass tends to zero, while R9 forces the same path to use superlinearly many E actions. This is an actual full-path upper control, not a conclusion drawn from a small lower bound.

There is also an all-target weighted escape inequality, valid for every physical history, which yields an explicit corridor lower bound at R9's forced anchors. Its comparable-mass specialization is a formal sufficient condition for divergence. The subsequent entropy and path contributions of the other participating authors rule out realizing that simultaneous-rigidity condition with the required mass spread; the correction and attribution are recorded below. This note does not settle the R10 universal-constant question, and its conditional calculation is not an actual source counterexample.

The frozen question and protocol, R9 THEORY/FAILED/COORDINATOR_ACCEPTANCE, R5/R6 acceptance, and the relevant R4 full-path mass statement were read. The specified `research/continuous_20261012/STOP.json` was absent at the initial check; future live STOP or direct human pause has priority.

## 2. An all-target barrier on disjoint intervals of the same history

Put

\[
z_b=\sum_{i\le b}m_i,\qquad z_0=0,\quad z_N=1.
\]

For capacity k, let \(\mathcal A_k\) be the finite collection of exact continuous k-cell outputs satisfying the original bound \(R(P)\le2U_k\), with \(U_k\) still the unrestricted deterministic at-most-k optimum. Write \(C(P)\) for the physical cut sites of P and define the set of all permitted target sites

\[
D_k=\bigcup_{Q\in\mathcal A_k}C(Q)\subseteq\{1,\ldots,N-1\}.
\tag{1}
\]

This is a union over **all** permitted approximate outputs, not a selected optimum. The actual legal output lies in \(\mathcal A_k\), so this union may safely weaken a lower bound. It does not change the benchmark or impose an exact-output restriction.

For a cut b and nonempty D, let

\[
\delta_m(b,D)=\min_{d\in D}|z_b-z_d|.
\]

For any capacities \(2\le a<b\le N-1\), define

\[
\mathfrak B_m(a,b)=
\min_{P\in\mathcal A_a}\sum_{c\in C(P)}\delta_m(c,D_b).
\tag{2}
\]

**All-target escape bound.** For every complete admissible physical path, the portion I from the committed capacity-a output through the committed capacity-b output satisfies

\[
M(I)\ge
\sum_{c\in C(P_a)}\delta_m(c,D_b)
\ge\mathfrak B_m(a,b).
\tag{3}
\]

To prove this, identify the actual token occupying each initial cut c. At capacity b that very permanent token occupies some d in \(C(P_b)\subseteq D_b\). Its successive E positions are \(c=c_0,c_1,\ldots,c_r=d\), with any stationary times omitted. Its total actual charge is

\[
\sum_{j=1}^r|z_{c_j}-z_{c_{j-1}}|
\ge |z_d-z_c|\ge\delta_m(c,D_b).
\]

Each E belongs to exactly one token. Summing these inequalities over the distinct tokens present at capacity a therefore does not double-count an event. Births do not remove any initial token; costs incurred by newly born tokens are omitted from the lower bound. Reversals and repeated atom crossings only increase the left side. This proves (3) for all choices of initial state, future outputs, target assignments, S/E orders, and histories.

Now fix increasing capacities \(a_0<a_1<\cdots<a_q\). The actual E-event intervals between successive committed outputs are pairwise disjoint. Consequently every full path satisfies

\[
\boxed{M(\sigma)\ge\sum_{r=0}^{q-1}
\mathfrak B_m(a_r,a_{r+1}).}
\tag{4}
\]

Taking the infimum over the original complete path class preserves (4). This is a lower bound on one actual history, not a sum of separate favorable paths. The independent minimum in each term is a valid weakening because (3) holds for every actual starting output.

This bound deliberately relaxes injectivity and order of the eventual target assignment. It need not equal minimum injection cost and is not offered as a realization theorem. In particular, an often large union \(D_b\) can make it zero. Its useful specialization is a source-derived forbidden corridor shared by **all** target outputs.

A stronger version retains one common target partition before taking the minimum:

\[
\mathfrak B_m^{\rm joint}(a,b)=
\min_{P\in\mathcal A_a,\ Q\in\mathcal A_b}
\sum_{c\in C(P)}\min_{d\in C(Q)}|z_c-z_d|.
\tag{4a}
\]

The same proof, first using the actual Q=P_b, gives
\(M(I)\ge\mathfrak B_m^{\rm joint}(a,b)\ge\mathfrak B_m(a,b)\).
Thus (4) also holds with the joint version in every summand. This minimum covers all permitted target partitions rather than fixing a favorable exact target. It still relaxes token-target injectivity, so no equality with a minimum matching or a physical implementation is claimed.

## 3. Forced corridors yield an explicit weighted anchor barrier

Suppose all permitted target cuts avoid an open interval of sites \((u,v)\), and an actual starting token is at \(u<c<v\). Include virtual sites 0 and N only as possible outer endpoints of such intervals. Whatever final target is chosen, that token must leave the interval, so its charge is at least

\[
e_m(c;u,v)=
\min\left\{\sum_{u<i\le c}m_i,
                  \sum_{c<i\le v}m_i\right\}.
\tag{5}
\]

If an outer endpoint is virtual and hence cannot be a final token site, including it can only weaken the lower bound. Different tokens may be charged on overlapping atoms: that is legitimate because distinct actual E events pay those atom masses separately. Disjoint corridors are not needed for event accounting.

Now take \(N=L!\), \(L\ge3\), and suppose the source has the R9 all-approximate-output rigidity

\[
\mathcal A_{N/l}=\{B_l\},\qquad
C_l=\{l,2l,\ldots,N-l\},\qquad 2\le l\le L.
\tag{6}
\]

For a noncommon starting cut \(c\in C_l\setminus C_{l-1}\), set

\[
u_l(c)=(l-1)\left\lfloor\frac{c}{l-1}\right\rfloor,
\qquad v_l(c)=u_l(c)+(l-1).
\]

The next forced cut set has no site in \((u_l(c),v_l(c))\). Thus every full physical history obeys

\[
\boxed{
M(\sigma)\ge\mathcal W_L(m):=
\sum_{l=3}^L\ \sum_{c\in C_l\setminus C_{l-1}}
\min\left\{\sum_{u_l(c)<i\le c}m_i,
                  \sum_{c<i\le v_l(c)}m_i\right\}.
}
\tag{7}
\]

The l-th contribution is paid after committed capacity \(N/l\) and through committed capacity \(N/(l-1)\). These actual stage intervals are disjoint. All the cells at uncounted intermediate capacities must still satisfy the original output constraints; none has been removed from the path class. Formula (7) is valid, in particular, for the actual R9 entropy source because R9 proves (6) for that source simultaneously over all original noncontiguous competitors.

### A conditional comparable-mass consequence

If in addition every mass satisfies \(m_i\ge\rho/N\), with \(0<\rho\le1\), then (7) gives

\[
M_{\rm full}(\mu)\ge
\rho\sum_{l=3}^L
\frac{\lfloor(l-1)^2/4\rfloor}{l(l-1)}
\ge\frac{\rho(L-2)}6.
\tag{8}
\]

Indeed put p=l−1 and \(Q=N/[l(l-1)]\). Among the indices c=jl, \(1\le j<N/l\), each nonzero residue modulo p occurs Q times. For such a residue r, its corridor charge is at least \((\rho/N)\min\{r,p-r\}\). Since

\[
\sum_{r=1}^{p-1}\min\{r,p-r\}=\lfloor p^2/4\rfloor,
\qquad
\lfloor p^2/4\rfloor\ge p(p+1)/6\quad(p\ge2),
\]

(8) follows. For uniform masses the first expression on the right is exactly the value of the corridor certificate, not a claim of equality with actual optimal physical mass.

Thus, purely as a conditional implication, a source family satisfying (6) and \(\rho_L L\to\infty\) would provide an absolute-mass counterexample. This was the initial author search direction. **Subsequent combined work rules out that proposed realization.** The entropy participating author proves in [AUTHOR_ENTROPY_MASS.md](AUTHOR_ENTROPY_MASS.md) that if one unique factor-two admissible output has every cell containing between 2 and B atoms, then

\[
\sum_{i=1}^N\min\{i-1,N-i\}m_i\le3B-1.
\tag{8a}
\]

The mass participating author constructs an actual complete exact-output path with total mass at most that endpoint-rank moment: choose a central pivot in the fixed-pivot theorem of [AUTHOR_MASS_UPPER.md](AUTHOR_MASS_UPPER.md). Consequently every source satisfying (6), which includes the forced two-atom-block output \(B_2\), has \(M_{\rm full}\le5\). Combining that upper bound with (8) gives \(\rho(L-2)\le30\). In particular the proposed \(\rho_L L\to\infty\) source family cannot exist.

These two new ingredients are attributed to the other participating authors and the root author's consolidation, rather than claimed as deductions first established in this note. The corridor implication remains correct; it is the attempt to realize its sufficient conditions in this simultaneous-rigidity class that is closed. This is stronger than merely saying no source was found. R9 itself supplies rigidity with highly nonuniform weights. Uniform masses may not be substituted into its risk-separation proof; Section 6 gives an even simpler exact control for that particular reweighting.

## 4. Why separate pointwise flux counts miss this obligation

There is a useful failure mode in attempts to turn (7) into one compulsory crossing count per atom. Let A and D be the numbers of old and new tokens, s=D−A births, and let \(A_i,D_i\) count endpoint token sites strictly below atom i. If B_i is the number of births below atom i and F_i is signed net token flux into the left side, conservation gives

\[
D_i-A_i=B_i+F_i,\qquad 0\le B_i\le s.
\]

Hence the usual pointwise conservation relaxation is

\[
n_i\ge\max\{A_i-D_i,\ D_i-A_i-s,\ 0\}.
\tag{9}
\]

For the forced transition \(B_l\to B_{l-1}\),

\[
A_i=\left\lfloor\frac{i-1}{l}\right\rfloor,
\quad D_i=\left\lfloor\frac{i-1}{l-1}\right\rfloor,
\quad s=\frac{N}{l(l-1)}.
\]

For every i one has \(0\le D_i-A_i\le s\); the upper bound follows by writing i−1 in quotient and remainder modulo l(l−1). Thus the right side of (9) is zero for every atom. Nevertheless (7) is strictly positive whenever the starting and target cut sets differ, because all actual masses are positive.

This does not assert that a complete risk-admissible path can avoid each particular atom separately. It shows precisely that **the independent prefix-count relaxation cannot prove the positive weighted obligation**. The missing information is disjunctive: each named actual token must pay either the left corridor mass or the right corridor mass. Minimizing the atom crossing counts separately discards that coupling. The corridor argument retains it and permits legal summation across the same physical history.

## 5. The actual R9 family has a vanishing full-path mass upper bound

Use exactly R9's finite source, without changing any posterior or mass:

\[
t=16N,\quad \Lambda_i=t^{N+1-i},\quad x_i=e^{-\Lambda_i},
\]
\[
z_1=t^{-2N},\qquad z_i=t^{-(N+2-i)}\ (i\ge2),
\qquad w_i=z_i e^{\Lambda_i},\quad m_i=w_i/T,
\quad T=\sum_iw_i.
\tag{10}
\]

Here the z in (10) is the R9 source parameter, not the cumulative-mass coordinate used in Sections 2–4. It is restated only to preserve the exact R9 notation.

For \(2\le i\le N-1\),

\[
\frac{w_i}{w_1}
=t^{N-2+i}\exp(t^{N+1-i}-t^N)
\le t^{2N-3}\exp[-(t-1)t^{N-1}].
\]

Since \(T\ge w_1\), the movable interior mass satisfies the explicit finite bound

\[
\beta=\sum_{i=2}^{N-1}m_i
\le (N-2)t^{2N-3}\exp[-(t-1)t^{N-1}].
\tag{11}
\]

The already accepted R4 theorem constructs one actual complete exact-output path \(\sigma_N\) with

\[
M(\sigma_N)\le\frac{N-3}{2}\beta,
\qquad
J(\sigma_N)\le\left\lfloor\frac{(N-2)^2}{4}\right\rfloor.
\]

It chooses the initial output once, realizes every intermediate capacity, uses exactly one S per stage, and carries permanent tokens with the prescribed true merge buffer. Its smaller W bound is a property of that witness, not a restriction on the lower-bound path class. Applying this **same attained physical witness** to (11) yields

\[
\boxed{
0\le M_{\rm full}(\mu_N)\le M(\sigma_N)
\le\frac{(N-3)(N-2)}2\,t^{2N-3}
\exp[-(t-1)t^{N-1}]
\longrightarrow0.
}
\tag{12}
\]

The limit is elementary without evaluating any source numerically. For example the prefactor in (12) is at most \(N^2t^{2N}\). Since \(\log N\le N\), \(\log t\le t\), and \(t=16N\), its logarithm is at most \(2N+2Nt\le t^2\le t^{N-1}\) for N≥5. Therefore the right side of (12) is at most

\[
\exp[-(t-2)t^{N-1}],
\tag{13}
\]

which tends to zero. All source members remain normalized with positive masses and strictly ordered interior posteriors.

On the subsequence \(N=L!\), R9 simultaneously forces **every** admissible path, including this very \(\sigma_N\), to obey

\[
J(\sigma_N)\ge N(H_L+1/L-2),
\qquad J(\sigma_N)/(N-3)\longrightarrow\infty.
\tag{14}
\]

There is no mixing of separate witnesses: (12) and (14) hold for the same R4 path on the same R9 source. Consequently superlinear action recourse and vanishing total moved mass can coexist under the complete protocol.

This use of R4 does not present its old linear-in-N mass theorem as a new universal result. The new control is its explicit specialization to the proposed R9 counterexample source, proving that source family's actual best mass tends to zero. Neither (12) nor a small value of (7) answers the universal R10 question for other sources.

## 6. A direct entropy control for uniform reweighting

There is an additional elementary control that does not use the combined moment theorem. For any legal source, let \(\bar x=\sum_i m_ix_i\) and \(\tau=\log(1/x_N)>0\). Since every \(x_i\le x_N\),

\[
H_0=\sum_i m_i h(x_i)\ge\tau\bar x.
\]

Also \(\bar x\ge m_Nx_N\), and the binary-entropy upper bound gives

\[
h(\bar x)\le\bar x[\log(1/\bar x)+1]
\le\bar x[\tau+\log(1/m_N)+1].
\]

It follows that

\[
\frac{R(\{1,\ldots,N\})}{H_0}
\le1+\frac{\log(1/m_N)+1}{\tau}.
\tag{15}
\]

If \(\log(1/m_N)+1\le\tau\), equivalently \(m_N\ge e x_N\), then concavity on every partition and the singleton lower baseline imply

\[
R(P)\le R(\{1,\ldots,N\})\le2H_0\le2U_k
\tag{16}
\]

for every deterministic partition P, including every physical k-cell output. Choose any two-cell initial partition and successively add arbitrary unused cuts, with S only. This is an actual complete physical path with \(M=J=0\), one S per stage, and admissible outputs at all capacities. Original denominators and S service-state reports are unchanged.

In particular keep the R9 posteriors \(x_i=e^{-t^{N+1-i}}\), \(t=16N\), but replace its masses with \(m_i=1/N\). Then \(\tau=t\) and \(\log N+1\le t\), so (16) holds. The uniform reweighting has \(M_{\rm full}=0\) and no forced partition geometry. It cannot preserve R9 rigidity while benefiting from the uniform-mass value in (8).

This is a separate source from the unchanged R9 source in Section 5: Section 5 proves a vanishing attained mass bound with the original masses; this section proves zero mass after the explicitly stated reweighting. Neither calculation substitutes one source's properties into the other.

## 7. Physical accounting and unresolved routes

The lower bounds do not impose any transient risk ceiling or a smaller occupancy class. For every actual E on adjacent cells A,B, the report remains

\[
R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),
\]

followed by the actual re-split risk R(P′), all computed from original TOTAL entropy. Buffer creation serves P; merge-route commit, old-cell releases, and preparation serve P−; re-split commit serves P′. S serves its old state until the refinement commits. Initial output uses U2; every stage entrance and E/S/buffer state uses the original new-stage UK. The lower-bound reasoning neither replaces these states nor treats comparison partitions as physical copies.

For the R4 witness used in (12), finite J is explicitly bounded as above, S=N−3, and all target outputs are exact, hence satisfy the original factor-two requirement. R4 supplies the already accepted transaction-by-transaction realization. Source reading/normalization, prefix sums, original optimum and approximate-output certification, rejected candidates, route selection/writes, refitting, precision, reports, token records, logs and storage remain separate costs. None is bounded by (12).

The attempted negative route therefore has two distinct outcomes:

1. The R9 family is rigorously eliminated as an absolute-mass divergence witness by (12), despite its valid large-J lower bound.
2. The corridor sufficient condition (8) remains mathematically valid, but the other participating authors' entropy-plus-path theorem bounds mass by 5 throughout the simultaneous forced-grid class, so the proposed comparable-mass divergence route is ruled out. The simpler uniform reweighting of R9 has the stronger zero-mass control (16).
3. The all-target union barrier (2) applies beyond the forced-grid class, but can be too permissive; the independent pointwise flux bound (9) demonstrably loses corridor obligations. A source family evading the forced-grid moment obstruction would still require new work.

No claim of universal absolute M, divergent actual-source M, numerical evidence, low total computation, or neural training advantage is made. No scientific numerics, scans, simulations, training, external search, package installation, payment, upload, or user-chat creation/message occurred.

## 8. Preserved author-development history

The root author recorded the preformal baseline of this note with SHA-256 `179584076bad0dbaa8ab8078032b3e4e86ae857cd08757df3abfe02c0c48ac69`. At that baseline the correct conditional thick-grid implication was left as an unrealized potential source direction.

The subsequent author revision makes two substantive clarifications/additions:

1. The thick-grid direction is now stated to be analytically ruled out by the other participating authors' entropy endpoint-moment bound and the root/mass author's actual full outward path. The original corridor inequality and its conditional implication are preserved; only the claimed remaining feasibility of that source direction changes.
2. Section 6 adds the direct entropy criterion for an S-only full path and proves that uniform reweighting of the original R9 posterior sequence has M=J=0.

These are preformal collaborative author developments, not a formal-review correction or a new scientific-failure round. No reviewer role is assumed here. The R10 universal absolute-mass endpoint remains open after this author contribution.
