# M9 counterexample route: a label-mass exchange blocks the one-buffer mechanism

P09-M9-ADJACENT-COMPOSITION, 2026-10-25. The current QUESTION.md and protocol.md were read; the three live STOP paths were absent, THREADS.current_plan was CONTINUE22_ADJACENT_PRICE_GLOBAL_BENEFIT_ZH.md, and M9 was active under RESUME10. Only this M9 directory is writable. M1–M8 are accepted inputs and are not re-audited here.

## 1. Exact question and result of this route

The source has exactly six distinct interior binary posteriors, original positive masses at least gamma summing to one, and Shannon total risk including the original Bayes baseline. All price optimizations allow arbitrary noncontiguous deterministic at-most partitions. Set

\[
T=\max\{\tau_{23},\tau_{34},\tau_{45}\}.
\]

This route has not constructed a family with tau2345/T tending to infinity, and does not assert a universal constant composition theorem. It proves a new exact label-mass exchange inequality, an asymptotic heavy-anchor corollary, and a six-atom replacement that preserves the coarse ancestor while controlling all four total-risk budgets. Together they rule out a specific attempted counterexample mechanism: using an additional tail buffer to hide a coarse-aligned three-cell cost while making every coarse-compatible fine merge expensive.

The corollary is not a parameter-specific failure. Under its stated anchor and comparable-cost hypotheses, changing posterior or mass scales cannot remove the cheap alternative merge. It does not cover arbitrary six-state geometries.

## 2. Exact capacities do not change the price

An at-most full chain can be saturated without increasing any risk. First refine its finest partition to exactly five cells by splitting original atoms. Then split its capacity-four cells along entire fine cells until there are four. Next do the same at capacity three along the four-cell partition, and finally at capacity two along the three-cell partition. Each split lies within an existing cell, so it preserves every coarser ancestor and the required finer refinement. Six original atoms provide all required splits. Concavity of entropy makes risk nonincreasing.

The same argument works for each adjacent two-level problem, starting with its finer level. Hence exact and at-most optimal prices agree. This conversion does not require contiguity and does not impose it on hierarchies.

## 3. Exact minority-label-mass exchange

For an aggregate cell X write m_X for its mass, x_X for its posterior, and H_X=m_X h(x_X) for its total entropy. Let J(X,Y) be its pair merge excess.

**Lemma.** Suppose two cells D,F have means

\[
0<\eta=x_F\le\delta=x_D<1.
\]

Define their label-one masses

\[
x=m_D\delta,\qquad y=m_F\eta.
\]

Then, with their original masses unchanged,

\[
\boxed{J(D,F)\le\frac{x}{y}H_F.} \tag{1}
\]

In particular, if x<=kappa y, then merging D,F costs at most kappa H_F, and therefore at most kappa times the original full-source entropy. Reflection gives the identical statement for label-zero masses when the two posteriors lie near one.

**Proof.** Evaluate the two-cell KL objective at the report eta:

\[
\begin{aligned}
J(D,F)
&\le m_D d(\delta\Vert\eta)\\
&=m_D\left[\delta\log\frac\delta\eta
 +(1-\delta)\log\frac{1-\delta}{1-\eta}\right]\\
&\le m_D\delta\log\frac\delta\eta\\
&\le x\log(1/\eta).
\end{aligned}
\]

The second KL term is nonpositive because delta>=eta, and delta<=1 gives the last inequality. Meanwhile H_F>=y log(1/eta). Dividing by y>0 proves (1). No minimum-mass estimate, posterior cutoff, limit, or numerical computation is involved. The assertion controls a merge excess by an original entropy contribution; every application below restores the full baseline.

## 4. Comparable costs against one heavy anchor force comparable label masses

The ratio x/y in (1) is not an unrestricted free parameter when D and F are intended to produce the same risk scale upon merging with the same heavy anchor.

**Corollary.** Consider a source family containing a heavy cell B and two tail cells D,F. After reflection if necessary, suppose:

- m_B tends to a positive constant a; m_D,m_F tend to zero;
- the ordered means satisfy 0<x_B<=eta=x_F<=delta=x_D<1;
- x=m_D delta and y=m_F eta tend to zero;
- the anchor's label-one mass m_B x_B is o(min(x,y));
- R(BD)<=[C+o(1)]R(BF) for a fixed finite C>0.

Then

\[
\limsup\frac{x}{y}\le C,
\qquad
J(D,F)\le[C+o(1)]H_F. \tag{2}
\]

**Proof.** For a cell of total mass M and small label mass z,

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M).
\]

The anchor assumptions therefore give

\[
R(BD)\sim x\log(a/x),\qquad
R(BF)\sim y\log(a/y). \tag{3}
\]

First x/y must remain bounded. Otherwise take a subsequence with r=x/y tending to infinity. With t=log(a/x) tending to infinity,

\[
\frac{x\log(a/x)}{y\log(a/y)}
=\frac{r t}{t+\log r}
\ge\frac{r}{1+\log r}\longrightarrow\infty,
\]

contrary to the bounded anchored-risk ratio. On every subsequence on which r has a positive limit, boundedness of r and t tending to infinity imply t/(t+log r) tends to one. A subsequence with r tending to zero already satisfies the desired upper bound. Thus (3) and the assumed bound imply limsup r<=C. Apply (1) to obtain the final assertion. The o(1) coefficient in (2) is interpreted along the source family.

This corollary compares actual total cell risks, not excess risks or modified flat denominators. No posterior is assumed to have a particular exponential or polynomial scale.

## 5. A six-atom replacement that preserves the coarse ancestor

**Proposition.** Label the original six atoms A,E,C,D,F,B; these names do not impose a global posterior order. Suppose a two-level witness is

\[
P_3=AEC\mid D\mid FB\preceq P_2=AEC\mid DFB,
\]

with R(P2)<=t U2 and R(P3)<=t U3. Suppose also

\[
H_0+d_{AE}\le c U_4,
\]

and that, after a possible common reflection of D,F, their means satisfy eta=x_F<=delta=x_D and their label masses satisfy m_D delta<=kappa m_F eta. Then

\[
\boxed{\tau_{2345}\le\max\{t,c,1\}+\kappa.} \tag{4}
\]

The explicit witness is the single complete hierarchy

\[
A\mid E\mid C\mid DF\mid B
\preceq AE\mid C\mid DF\mid B
\preceq AEC\mid DF\mid B
\preceq AEC\mid DFB. \tag{5}
\]

**Proof.** Lemma (1) gives d_DF<=kappa H_F. The last partition in (5) is exactly the original P2 and hence retains its risk bound. Write P3' for the new three-cell partition. Its difference from the original three-cell risk is exactly

\[
R(P_3')-R(P_3)=d_{DF}-d_{FB}\le\kappa H_F.
\]

Since H_F<=H0<=U3, its ratio is at most t+kappa. At level four,

\[
R(Q_4)=H_0+d_{AE}+d_{DF}
\le c U_4+\kappa H_F\le(c+\kappa)U_4.
\]

At level five,

\[
R(S_5)=H_0+d_{DF}
\le(1+\kappa)H_0\le(1+\kappa)U_5.
\]

All containments in (5) are explicit, and the four ratios prove (4). The original six states, masses, actual denominators, and exact capacities are unchanged. No contiguity claim is used.

If the separate adjacent 3/4 witness has a four-cell layer containing AE, then H0+d_AE<=R(Q4_witness)<=t U4 and one may set c=t. In that case (4) is simply tau2345<=t+kappa, since every such price t is at least one. Thus the proposition composes the stated 2/3 witness with the relevant part of a separate 3/4 witness, while constructing its own controlled fifth level.

## 6. Why the one-buffer counterexample mechanism fails

The attempted mechanism starts with an apparent choice between two intermediate partitions. A coarse-aligned 2/3 witness uses a three-cell shape such as AEC|D|FB; a different 3/4 witness uses AE|CD|FB and retains the central pair CD in its four-cell refinement. One tries to make every full chain face a dilemma: retaining CD makes capacity two expensive, whereas avoiding CD forces a tail pair FB or DF whose cost is much larger than the flat-four scale.

The extra F cell is intended to carry the same anchored risk scale as DB while contributing little original entropy. In the reflected notation of Sections 3–4, this requires R(DB) and R(FB) to be comparable against the same heavy B, while H_F is small. Under precisely the heavy-anchor hypotheses above, this forces x=m_D delta and y=m_F eta to be comparable. Equation (2) then supplies the escape

\[
J(D,F)=O(H_F).
\]

The supposed expensive alternative DF is therefore cheap on the original total-risk scale. When the intended coarse partition is AEC|DFB and the separate four-cell witness contains AE, Proposition (4) constructs a compatible full chain and bounds its price by t+O(1). Its ratio to T is bounded whenever the adjacent witnesses have t=O(T). Unlike a bare cheap-pair argument, this replacement checks all four budgets and keeps the same coarse ancestor.

Thus within this mechanism, making H_F negligible to suppress the flat baseline simultaneously creates the cheap DF escape. Altering an exponential separation parameter or a small posterior parameter does not remove it while the corollary's conditions remain true. A successful counterexample would need a different ancestor conflict, incomparable anchored costs, a non-negligible anchor label contribution, or geometry beyond this one-buffer comparison; none of those alternatives is established here.

## 7. The accepted exact-flat-three obstruction has a bounded full chain

This is a new consequence of the already accepted M8 prototype, not a rerun of its pair enumeration. In that six-state family, with s=(log L)^2, the accepted quantities are

\[
U_5\sim5ws/L,\quad U_4\sim8ws/L,\quad
U_3\sim(2+2\log2)w,
\]

while its exact flat-three partition AE|CD|FB has an expensive best five-cell refinement. The same accepted calculations provide R(AEC)~R(DFB)~4w. Consider instead the explicit single hierarchy

\[
A\mid EC\mid D\mid F\mid B
\preceq A\mid EC\mid DF\mid B
\preceq AEC\mid DF\mid B
\preceq AEC\mid DFB.
\]

The five- and four-cell levels are flat optimal. The three-cell risk is (4+o(1))w, and the two-cell risk is (8+o(1))w. Since the actual U2 is at least U3, this full chain has price at most

\[
\frac{8}{2+2\log2}+o(1)<3.
\]

Every adjacent price is at least one, so tau2345/T<3 eventually. The diverging best-five refinement price of the unique exact flat-three partition therefore cannot supply the M9 counterexample. In particular, exact-flat retention and unrestricted adjacent-price composition are mathematically different assertions.

## 8. Status and remaining gap

The exact exchange (1), heavy-anchor consequence (2), and ancestor-preserving six-atom replacement (4) are substantive new obstructions to the proposed counterexample mechanism. No family satisfying all three required adjacent upper bounds and an unrestricted full-chain lower bound has been obtained. The universal constant-versus-divergence question remains open in this route.

The next useful structural question for this route is whether the explicit replacement (4) extends to every low-price 2/3 witness whose cheapest compatible fine pair crosses the competing 3/4 witness, without assuming the displayed ancestor shape or comparable label masses. A proof must preserve the actual risk budgets and all noncontiguous possibilities; merely finding a cheap pair does not settle composition.

Numerical and training runs: zero. No installation, payment, upload, user-chat creation/contact, old proof rerun, or modification outside the current M9 directory. Historical costs are unchanged.
