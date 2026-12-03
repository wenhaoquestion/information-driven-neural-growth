# M12: new entropy and insertion obstructions; the normalized upper bound remains open

P09-M12-NORMALIZED-UPPER, 2026-10-25. All logarithms are natural.
This batch establishes new finite inequalities and complete-chain
constructions. It does **not** prove the proposed universal bound
tau2345 <= C T (1+log(1/gamma))^(1/4), and gives no counterexample to it.
The precise missing implication is stated in Section 7.

## 1. Model, accepted inputs, and what is new

There are six original states of positive masses m_i>=gamma summing to
one and distinct interior binary means x_i. For a cell C and partition P,

\[
R(C)=m_Ch(x_C),\quad R(P)=\sum_{C\in P}R(C),\quad
H_0=\sum_i m_i h(x_i),\quad U_k=\min_{|P|\le k}R(P).
\]

The flat minima allow arbitrary noncontiguous deterministic cells. The
full price tau is the minimum of max_k R(P_k)/U_k over one nested
at-most 2/3/4/5 chain. Put T=max(tau23,tau34,tau45) and L=log(1/gamma).
All three adjacent prices use the same source and the actual U_k.

Accepted interfaces are whole-chain exactification, the conditional
fine-pair insertion lemma of M9, its two-cell minority-mass inequality,
and the M8 upper bound. The preliminary bound

\[
\tau\le\min\{B_L,Tp\},\quad
B_L=(1+\sqrt{L+1})/\log2,\quad p=U_3/U_5
\tag{1}
\]

leaves only T<sqrt(B_L), p>sqrt(B_L) for the proposed improvement.
This reduction is not counted as new work.

The new proved results are:

1. A three-cell entropy guard valid across both posterior halves, with
   a quadratic risk consequence for triples having no inexpensive pair.
2. A heterogeneous product inequality: successive expensive same-half
   merges force successive growth of actual minority-label masses.
   Together with a mass-sensitive entropy bound, four such cells with
   minority depletion force a fourth power of the logarithmic mass budget.
3. A simultaneous relabeling construction for a specified inexpensive
   cross-half pair and an actual interval 2/3/4 chain. Failure of both
   relabelings forces depletion on both receiver cells.
4. A conditional quartic obstruction connecting items 2 and 3, and
   source-dependent full-chain bounds from item 1.

No argument treats these conditional configurations as an exhaustive
description of all sources.

## 2. A three-cell guard without a common-half hypothesis

**Theorem 1.** Let three disjoint aggregate cells of positive masses
have ordered interior means x1<=x2<=x3. Set

\[
H=\sum_{i=1}^3m_i h(x_i),\quad M=\sum_i m_i,\quad
Z=\sum_i m_ix_i,\quad R=Mh(Z/M).
\]

Then, with no mass floor or normalization assumption,

\[
\boxed{\min\{R(12),R(23)\}\le5\sqrt{HR}.}
\tag{2}
\]

The two quantities on the left are merged TOTAL pair risks.

**Proof.** Reflect labels if necessary so that x2<=1/2. Write
c0=2 log2 and u=H/R in (0,1]. If x3<=1/2, the accepted same-half
three-cell inequality gives (2) with the smaller constant 1+1/c0.
Assume x3>1/2. We use
h(x)<=x[log(1/x)+1], and h(x)>=c0 x for x<=1/2.

If the combined mean mu=Z/M exceeds 1/2, set W=M-Z. For the left
pair, M12<=2W<=2R/c0 and z12<=H/c0. The entropy envelope, increasing
in its mass and label-mass arguments over the relevant range, gives

\[
R(12)\le\frac H{c_0}[1+\log(2R/H)]<2\sqrt{HR}.
\]

The last inequality follows from
sqrt(u) log(1/u)<=2/e and
(1+log2+2/e)/c0<2.

Now suppose mu<=1/2. Put S=R/Z>=c0 and q=log(1/x2)>=log2.
If q>=S sqrt(u), then z12<=H/q<=M and

\[
R(12)\le\frac Hq\left[S+\log\frac q{uS}+1\right].
\]

With v=q/(S sqrt(u))>=1, division by sqrt(HR) bounds this by

\[
\frac1v+\frac{\log v+\log(1/\sqrt u)+1}{vS}
\le1+\frac1{e c_0}+\frac1{\log2}<3.
\]

Here log(v)/v<=1/e and
sqrt(u)[1+log(1/sqrt(u))]<=1.

If instead q<=S sqrt(u), intrinsic entropy gives
m2/Z<=uS exp(q)/q, while x3>1/2 gives m3<=2Z. Thus

\[
R(23)\le Z[1+\log(2+m_2/Z)].
\]

This remains valid when Z exceeds the pair's mass: in that case use
R(23)<=M23 log2<=Z log2. Otherwise use the increasing entropy
envelope up to Z. Factoring exp(q) out before bounding the logarithm,

\[
\begin{aligned}
\frac{R(23)}R
&\le\frac{1+q+\log(2+uS/q)}S\\
&\le\frac qS+\frac{1+\log2}S+\frac u{2q}\\
&\le\left(2+\frac3{2\log2}\right)\sqrt u<5\sqrt u.
\end{aligned}
\]

These cases exhaust all means, including ties and mean 1/2. This proves
(2). A fully expanded independent derivation is in bridge_bounds.md.

### 2.1 A risk-valued inexpensive-pair obstruction

For an original pair e let
rho(e)=H0+d_e, the total risk of the exact-five partition retaining e.
Let E_s={e:rho(e)<=sU5}. If an original triple A has no internal
edge in E_s and sU5>H0, every pair in A has total risk greater than
sU5-H0. Applying (2) with H_A=sum_{i in A}m_i h(x_i) gives

\[
\boxed{R(A)>
\frac{(sU_5-H_0)^2}{25H_A}
\ge\frac{(sU_5-H_0)^2}{25H_0}.}
\tag{3}
\]

For s>1 this is at least (s-1)^2 U5/25. Any partition cell
containing A must pay at least R(A). Thus absence of an inexpensive
pair has a quantitative entropy cost even when the triple crosses 1/2.

### 2.2 Consequences for an actual coarse witness

Suppose P3 refines P2, their actual ratios are at most t, and P3 has
a cell with at least three original atoms. Put b=U3/U4. Theorem 1
supplies an internal pair e with
rho(e)<=H0+5 sqrt(t H0 U3). Retain P2,P3, insert an exact-four
refinement between P3 and the exact-five partition S_e, and use S_e
at level five. This is one unrestricted full chain, giving

\[
\boxed{\tau\le\max\{t,tb,1+5\sqrt{tp}\}.}
\tag{4}
\]

The four ratios are bounded separately by
t,t,tb,H0/U5+5 sqrt(t(H0/U5)p). Thus no restricted denominator
or independent-layer concatenation is hidden in (4).

If the same P3 has shape 3+2+1 and an actual four-cell refinement
of ratio at most t, the accepted insertion lemma has no double-pair
collision exception. Its additive d_e bound improves (4) to

\[
\boxed{\tau\le t+1+5\sqrt{tp}.}
\tag{5}
\]

The shared 2/3/4 witness is a hypothesis in (5), not a consequence of
the three independent adjacent optima.

For example, if r=tau/T>1 and b<r, the existence of a nonmatching
exact 2/3 witness of price T forces

\[
p\ge\frac{(rT-1)^2}{25T}.
\tag{6}
\]

This follows directly from (4). If these inequalities are incompatible,
every price-T exact 2/3 witness has shape 2+2+2. This is a new
conditional risk restriction, not an assertion that the matching case
is the only universal obstruction.

### 2.3 A stronger four-cell bound when each half contains two cells

Suppose four aggregate cells satisfy x1,x2<=1/2<x3,x4, with input
entropy H and combined entropy R. Then

\[
\boxed{\min\{R(12),R(34)\}
\le\frac H{c_0}[1+\log(1+R/H)].}
\tag{6a}
\]

To verify this, let v be the smaller pair risk divided by H. If v<1,
the right side divided by H exceeds one because R>=H. If v>=1,
each half-pair's minority mass is at most H/c0. Its total mass must
be at least H/log2, since its risk is at least H. Increasing the
minority mass to H/c0 in the entropy envelope is therefore legitimate.
The lower pair-risk bound vH then forces both half-pair masses to
be at least H exp(c0 v-1)/c0. The total positive and zero label
masses are each at least the smaller of these two masses minus H/c0.
The entropy chord gives
R/H>=exp(c0 v-1)-1, proving (6a).

For a price-t 2/3 witness whose four-atom cell has two atoms in each
half, the same internal-pair refinement construction as in (4) gives

\[
\tau\le\max\left\{t,tb,\,
1+\frac{1+\log(1+tp)}{c_0}\right\}.
\tag{6b}
\]

The passage from that cell's intrinsic entropy to H0 and then U5
uses monotonicity of a[1+log(1+c/a)] in a>0. This improves the
finest-level bound for this specified shape; it still does not control
the fourth-level factor tb or create a shared middle witness.

## 3. Minority-mass amplification and a product of expensive merges

Consider n>=3 disjoint cells with 0<x1<=...<=xn<=1/2. Set
z_i=m_i x_i, Z=sum z_i, M=sum m_i, H_i=m_i h(x_i),
H=sum H_i, R=Mh(Z/M), and choose any budget A>=H.
Then c0 Z<=H<=A. Reflection yields the same results in the other
half, with minority-zero masses and reflected order.

First, for arbitrary means and m*=min m_i,

\[
\boxed{R\le H+[1+\log(M/m_*)]Z.}
\tag{7}
\]

Indeed Z>=m* x_i, so log(M/Z)<=log(M/m*)+log(1/x_i).
Multiply by z_i and sum, then use
R<=Z[log(M/Z)+1] and H>=sum z_i log(1/x_i).
The reflected bound also holds. In particular, on the original mass
scale M<=1 and m*>=gamma imply R<=H+(L+1)Z.

**Theorem 2 (budgeted product).** Define
rho_i=R(i,i+1)/A. If all rho_i>1, then

\[
\boxed{\frac RA\ge
\left(\rho_1-\frac1{c_0}\right)
\frac{\rho_1-1}{\rho_1}
\prod_{i=2}^{n-1}(\rho_i-1).}
\tag{8}
\]

Consequently, if all rho_i>=v>=2,

\[
\boxed{R/A\ge\tfrac12(v-1)^{n-1}.}
\tag{9}
\]

**Proof.** The accepted minority-mass merge bound gives
J(i,i+1)<=(z_{i+1}/z_i)H_i. Therefore

\[
R(i,i+1)\le A(1+z_{i+1}/z_i),\qquad
z_{i+1}/z_i\ge\rho_i-1.
\tag{10}
\]

Let a=Z/(z1+z2)>=1. Entropy upper and lower envelopes and M>=m1+m2
give

\[
R\ge aR(12)-Z(1+\log a).
\]

Since Z/A<=1/c0 and 1+log a<=a,
R/A>=a(rho1-1/c0). Iterating (10) gives

\[
a\ge\frac{z_n}{z_1+z_2}
\ge\frac{\rho_1-1}{\rho_1}
\prod_{i=2}^{n-1}(\rho_i-1).
\]

All factors are positive, proving (8). For v>=2 the leading factor
is at least (v-1)/2, proving (9).

This records a forced growth of actual label masses; it is stronger
than merely exhibiting a cheap pair. For example, choosing A=H gives

\[
\min_i R(i,i+1)\le
H+2^{1/(n-1)}H^{(n-2)/(n-1)}R^{1/(n-1)}.
\tag{11}
\]

Five cells yield a fourth-root interpolation without a mass floor.
The independent logarithmic-threshold proof and a version relative
to each pair's own entropy are given in entropy_obstruction.md.

### 3.1 The extra factor supplied by minority depletion

Combine (7) and (9), with eta=Z/A:

\[
\tfrac12(v-1)^{n-1}\le1+(L+1)\eta.
\tag{12}
\]

For n=4, if v>=3 and eta<=K/(v-1), then

\[
\boxed{L+1\ge (v-1)^4/(4K).}
\tag{13}
\]

The fourth power comes from three successive expensive merges plus
one further factor from depleted minority mass. Depletion is an
explicit assumption here; posterior ordering alone does not supply it.

For original atoms one may take A=T U5. If their successive pairs
are absent from E_(rT), their merged risks exceed
rA-H0>=(r-1)A. Thus (12)--(13) concern exactly the same total fine
budget as the normalized hierarchy problem. They do not replace U5
by an excess-risk or restricted optimum.

## 4. A genuine insertion failure forces receiver depletion

**Theorem 3 (simultaneous endpoint relabeling).** Suppose an actual
interval exact 2/3/4 chain has ratios at most t. Let a,b be adjacent
original states in posterior order, with xa<=1/2<=xb, and
rho(ab)<=tU5. If a,b lie in the same four-cell cell, adding the
exact-five partition S_ab already gives a chain of price at most t.
Otherwise let C_L,C_R be their different four-cell cells and put

\[
Z_L=\sum_{i\in C_L}m_i x_i,\quad
Z_R=\sum_{i\in C_R}m_i(1-x_i),\quad
A_a=m_a(1-x_a),\quad B_b=m_bx_b.
\]

Then

\[
\boxed{\tau\le
t\min\{1+A_a/Z_R,\ 1+B_b/Z_L\}.}
\tag{14}
\]

**Proof.** At every level replace atom a's cell label by b's label.
This is composition with one fixed map on original atoms, so all
three partitions remain nested and their cardinalities do not grow.
If a,b already share a cell at that level, nothing changes. Otherwise
interval order places every member of b's receiver cell to the right
of a, with mean at least xb. Adding a increases that cell's
zero-label proportion. Since h(q)/q decreases on (0,1),
its total risk increases by a factor at most
1+A_a/Z_receiver. The receiver contains C_R, so its zero mass
is at least Z_R. Removing a from the source cell decreases its risk.
The entire partition risk is consequently at most
(1+A_a/Z_R) times its original risk, simultaneously at all three
levels. The new four-cell partition keeps a,b together, so S_ab
refines it and has fifth-level ratio at most t. At-most cardinalities
are allowed; accepted whole-chain exactification may also be applied.
The reverse relabeling uses positive-label masses and proves the
other bound.

The interval hypothesis is used only for this specified starting
certificate and the direction of receiver means. It is not imposed
on the globally optimized output or inferred for a full chain by
applying adjacent intervalization separately.

If tau>rt with r>1, (14) forces both

\[
Z_R<A_a/(r-1),\qquad Z_L<B_b/(r-1).
\tag{15}
\]

The pair contains zero mass at least A_a and positive mass at least
B_b. Therefore R(ab)>=c0 min(A_a,B_b), and rho(ab)>=R(ab).
At least one of the two indicated receiver cells satisfies

\[
\boxed{Z_{\rm receiver}<\frac{tU_5}{c_0(r-1)}.}
\tag{16}
\]

This is a risk-valued necessary condition for failure of the specified
insertion, rather than just a crossed-cell diagram. The hypothesis
that a suitable same 2/3/4 chain exists is retained explicitly.

### 4.1 A necessary alternative starting from an actual 2/3 witness

Let an exact interval P3 refine an exact interval P2 at price at most t,
and define

\[
C_4(P_3)=\min_{\substack{Q_4\preceq P_3\\|Q_4|=4}}R(Q_4).
\]

An interval minimizer exists: exactly one P3-cell is split, and the
best binary scalar split within that parent can be chosen contiguous.
For an affordable adjacent cross-half pair with rho(e)<=tU5 and r>2,
the condition tau>rt forces the following alternative:

\[
\boxed{\ C_4(P_3)>2tU_4\quad\text{or}\quad
Z_{\rm receiver}<\frac{tU_5}{c_0(r/2-1)}
\text{ on at least one certified side.}\ }
\tag{16a}
\]

For the second branch use the best refinement and
t_*=max(t,C4(P3)/U4)<=2t in Theorem 3. If either transfer multiplier
were at most r/2, the resulting full price would be at most rt.
The endpoint mass bound still uses rho(e)<=tU5, giving (16a).
The first branch is a genuine middle-refinement risk obstruction;
the existence of an unrelated inexpensive 3/4 witness does not remove it.

## 5. A conditional quartic bridge with real chain and graph thresholds

Assume Theorem 3's hypotheses and tau>rt, with r>=4. Set A=tU5.
Choose one receiver side certified depleted by (16). Suppose there
exist four original atoms on that posterior side (not necessarily
inside the fine receiver), all in its posterior half, with the
boundary endpoint a or b as the atom closest to 1/2. Suppose further
that the three successive pairs in their posterior order are absent
from E_(rt).

Then

\[
\boxed{L+1\ge\frac{c_0}{8}(r-2)^4.}
\tag{17}
\]

To prove this, reflect the right half if necessary and order the four
minority probabilities increasingly, ending at the boundary atom.
Absence from E_(rt) gives pair TOTAL risk >(r-1)A. Equation (10)
forces each next minority mass to be at least (r-2) times the
previous one. As r-2>=2, the sum Z_G of the four masses is at most
twice the boundary atom's minority mass. That atom belongs to the
depleted fine receiver, so

\[
Z_G/A\le2/[c_0(r-1)]\le(2/c_0)/(r-2).
\]

Apply (13) with v=r-1 and K=2/c0. This proves (17).
If the certified chain has t<=C_* T for an absolute C_*, (17) is a
fourth-root bound on the normalized price within this stated
configuration. It does not assert that the depleted side always has
four atoms or that its three pair edges are always expensive.

## 6. What was checked and what failed to close

The following are complete new results: (2)--(6), (7)--(13), and
(14)--(17) with their stated hypotheses. The independent notes
bridge_bounds.md, entropy_obstruction.md, insertion_obstruction.md
record detailed derivations, and final_check.md records a bounded
review of the combined claims. All quantities retain original masses,
actual TOTAL risks and original flat denominators.

The following shortcuts were rejected:

- Separate inexpensive adjacent witnesses do not supply the same
  2/3/4 certificate needed in (5) or (14).
- A local fourth-root pair bound does not supply compatible levels.
- A cross-half pair can deplete the smaller side, which need not have
  four atoms. Nor is a depleted receiver automatically an expensive
  four-cell path.
- The three-cell guard does not force an internal pair for a 2+2+2
  coarse witness. For other shapes the ratios b and p in (4) can
  still be too large for the desired universal rate.
- Pair TOTAL risks, exact-five total risks rho, and entropy budgets A
  differ. The H0 correction was retained in every graph translation.

Detailed failed routes are retained in FAILED_ROUTES.md. No new
source with faster separation was constructed, and the M11 family
was neither tuned nor re-audited as the main result.

## 7. Remaining theorem and one next step

The established all-source bounds remain

\[
c[\log(1/\gamma)]^{1/4}\le G_6(\gamma)
\le C[\log(1/\gamma)]^{1/2}.
\]

No universal improvement of the right side is claimed. The missing
step is a risk-preserving extraction from the three actual independent
adjacent witnesses: either construct one complete chain at the target
threshold, or force a configuration to which the new quadratic/product/
depletion inequalities apply. In particular, neither availability of a
common 2/3/4 chain nor the four-atom condition in (17) is proved in
general.

One proposed next question is to handle the matching coarse witness
P3=2+2+2: using its actual 2/3 certificate and the two other adjacent
witnesses, can every inexpensive fine pair crossing the matching be
repaired, or can its failure force a four-atom minority-depletion
configuration with controlled budgets? This is the principal case
left outside (4), with a concrete inequality now available to use.
No subsequent batch was started.

Numerical/training runs: zero. No scan, installation, payment, upload,
new/contacted user chat, or write outside this round directory.
Internal proofs do not certify external originality, neural-network
training/compute gains, or completion of the older project-wide final
mathematical and actual quality/scale/total-cost obligations.
