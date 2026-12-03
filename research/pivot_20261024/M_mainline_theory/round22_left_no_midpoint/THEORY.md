# M22: midpoint-free left-parent bridges and the remaining class

## 1. Result and scope

The entire class in QUESTION.md is **not closed by this round**.
There is no certified faster counterexample. The principal new result
is an internal-pair product construction inside the actual left
four-atom parent. It proves the midpoint-free cubic upper bound
\[
 \tau\le16s\ell^{1/3}                                      \tag{1}
\]
for both actual retained-pair configurations
\[
 S_3=1|23|456,\qquad
 S_4=1|23|45|6\ \text{or}\ 1|23|4|56.                       \tag{2}
\]
Here all displayed actual witnesses have a common threshold \(s\ge2\).
At \(s=t=2T\), (1) gives \(\tau/T\le32\ell^{1/3}\).
There is no condition on any posterior's relation to \(1/2\).

There are further new partial closures and explicit complete-chain
bounds below. In particular, the second crossing is closed when
\(x_4\le1/2\); its already accepted argument directly covers
\(x_3\ge1/2\). Its unresolved domain is precisely the intervening
case \(x_3<1/2<x_4\). The whole \(x_3\ge1/2\) left class follows
from a bounded hypothesis audit of M19, with its original constant 64;
this is recorded as a corollary, not a new scientific result.

## 2. Original model and accepted inputs

There are six indivisible original atoms with \(m_i\ge\gamma>0\),
\(\sum_i m_i=1\), and \(0\le x_1\le\cdots\le x_6\le1\).
For a nonempty set \(E\), write
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
 \quad J(A,B)=R(A\cup B)-R(A)-R(B).
\]
All risks are TOTAL risks. The \(U_k\) are the true unrestricted
deterministic at-most \(k\) flat minima, including noncontiguous
partitions. Put
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \quad p=U_2/v,\quad u=U_3/v,\quad \lambda=U_4/v.
\]
Thus \(p\ge u\ge\lambda\ge1\) and \(H_0\le v\).
For an original pair \(e\), \(d_e=J(i,j)\),
\(\rho_e=H_0+d_e\), and \(S_e\) denotes its exact five-cell
partition. Every construction below supplies one entire chain.
No state is split into new source atoms.

The actual fixed certificates are
\[
 P_2=12|3456,\quad P_3=12|34|56,\qquad
 R(P_k)\le sU_k,\quad \rho_{23}\le sv.                     \tag{3}
\]
Additional \(S_3,S_4\) budgets are stated when used. The original
question takes \(s=t=2T\), where \(T\) is the maximum of the three
same-source adjacent optima. Increasing a common witness threshold
by a fixed factor does not redefine \(T\).

We reuse three accepted analytic inputs:

* M20's ordered three-aggregate product:
  \(R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC)\).
  The aggregates are ordered by their means.
* M21's directional increment, for ordered disjoint unions of
  original atoms:
  \(J(A,B)\le\ell\min(Z_A,Y_B)\), where
  \(Z_A=\sum_{i\in A}m_i(1-x_i)\), \(Y_B=\sum_{i\in B}m_ix_i\).
* \(F(a,b)=(a+b)\log(a+b)-a\log a-b\log b\) is coordinatewise
  increasing, and \(F(a,b)\ge c_0\min(a,b)\).
  In particular \(R(E)\ge F(Z_A,Y_B)\) for disjoint \(A,B\subset E\).

All three allow endpoints and tied means. The only mass-floor use
in the new proofs is in the directional bound on original unions.
The right-parent inequality \(R(1234)\le sU_2\) is never assumed.

## 3. New internal-pair product bridge

Suppose an original pair \(e\subset\{3,4,5,6\}\) satisfies
\(\rho_e\le sU_4\). Compress that pair to one aggregate and leave
the other two original atoms separate. Order the three aggregates
by their means and call them \(A,B,C\). They partition 3456 and have
\[
 H_*:=R(A)+R(B)+R(C)
   =\sum_{i=3}^6H_i+d_e\le\rho_e\le sU_4.
\]
The actual parent in (3) gives \(R(ABC)=R(3456)\le sU_2\).
The product input therefore selects one of \(AB,BC\), of risk at
most \(s\sqrt{U_2U_4}\). Let \(D_1,D_2\) be the resulting
two-cell partition of 3456. It is a coarsening of \(A|B|C\),
so it retains \(e\).

For \(Q_4=1|2|D_1|D_2\), its exact risk, for example when
\(AB\) is selected, is
\[
 R(Q_4)=\rho_e+J(A,B)
       \le sU_4+s\sqrt{U_2U_4}.                          \tag{4}
\]
The baseline here is \(\rho_e\), not \(v\): the unmerged
aggregate might itself be \(e\).
Use the complete chain
\[
 P_2\longrightarrow12|D_1|D_2
 \longrightarrow1|2|D_1|D_2\longrightarrow S_e.           \tag{5}
\]
The third risk equals \(R(Q_4)+d_{12}\), and the actual \(P_3\)
gives \(d_{12}\le sU_3\). The four prices are at most
\[
 s,\quad
 s+s\frac{U_4}{U_3}\left[1+\sqrt{p/\lambda}\right],\quad
 s\left[1+\sqrt{p/\lambda}\right],\quad s\lambda.
\]
Consequently
\[
 \boxed{\tau/s\le\max\{\lambda,\ 2+\sqrt{p/\lambda}\}.}     \tag{6}
\]
Noncontiguous cells are permitted, so sorting the aggregate means
does not change the legality of the chain, even if \(e\) is not
an interval pair. Our applications use interval pairs.

Fix \(r\ge16\) and suppose \(\tau>rs\). If \(\lambda\le r\),
(6) forces
\[
 p>(r-2)^2\lambda.                                      \tag{7}
\]
For \(\lambda>r\), suppose instead \(p\le(r-2)^2\).
Apply the product input to original atoms 3,4,5, whose intrinsic
entropy is at most \(v\) and whose total risk is at most \(sU_2\).
It selects \(e=34\) or \(45\) with
\[
 \rho_e\le v+\sqrt{sp}\,v,\qquad
 \frac{\rho_e}{sv}\le\frac1s+\frac{r-2}{\sqrt{s}}\le r.
\]
Thus this newly selected pair also satisfies
\(\rho_e\le rsv<sU_4\). Apply (5) to it. Its first three prices
are bounded by \(s[2+\sqrt{p/\lambda}]<rs\); its actual fine
price is at most \(rs\). This contradicts failure.

We have proved the all-\(\lambda\) consequence
\[
 \boxed{\tau>rs,\quad
   \exists e\subset3456:\rho_e\le sU_4
   \quad\Longrightarrow\quad p>(r-2)^2.}                 \tag{8}
\]
For \(\lambda>r\), (7) is not asserted. The proof of (8)
checks a different pair's fine price explicitly.
See [the construction note](remaining_interfaces.md) for all
exact partition identities and the general multiplier variant.

## 4. Both retained-23 crossings are now midpoint-free

Assume the actual witnesses (2) also have budgets \(sU_3,sU_4\).
Each of
\[
 123|456,\qquad1|23456
\]
coarsens \(S_3,S_4,S_{23}\). Relative to \(P_2\), their exact
risk differences are
\[
 J(12,3)-J(3,456)\le\ell Y_3,\qquad
 J(2,3456)-d_{12}\le\ell Z_2.
\]
With \(q=r-1\), failure of these complete chains gives
\[
 \ell Y_3>qsU_2,\qquad \ell Z_2>qsU_2.
\]
Since \(\rho_{23}\ge F(Z_2,Y_3)\ge c_0\min(Z_2,Y_3)\),
\[
 \ell>c_0q\,p.                                          \tag{9}
\]
The actual fourth witness supplies an internal pair with
\(\rho_{45}\le sU_4\) or \(\rho_{56}\le sU_4\).
Equation (8) now proves
\[
 \tau>rs\quad\Longrightarrow\quad
 \ell>c_0(r-1)(r-2)^2>r^3/8.                             \tag{10}
\]
Taking \(r=16\ell^{1/3}\) proves (1).

No conditional flat2 rigidity, right-half entropy budget, or
old quadratic risk cascade is needed in this proof.
The accepted M15 lower family belongs to the second configuration
in (2). Thus the enlarged retained-23 union class, allowing all
ordered posteriors, has worst normalized order
\(\Theta(L^{1/3})\). This assertion concerns this explicitly
specified subclass only; it is not a conclusion for all M22.

One immediate additional shape is an actual
\(S_4=1|2|3|456\) of risk at most \(tU_4\).
Set \(S'_3=1|23|456\) and \(S'_4=1|23|4|56\).
Their risks are at most \(2tU_3,2tU_4\), respectively,
because adding \(d_{23}\le tv\) suffices and \(S'_4\) refines
\(S'_3\). Apply (1) at \(s=2t\). This gives
\(\tau/T\le64\ell^{1/3}\) for this shape without any midpoint.

## 5. Second crossing: a new left-half branch and the exact gap

Now assume instead
\[
 S_3=1|234|56,\quad S_4=1|23|4|56,\qquad
 R(S_j)\le sU_j.                                        \tag{11}
\]
Test the complete chain
\[
 123|456\longrightarrow123|4|56
 \longrightarrow S_4\longrightarrow S_{23}.
\]
If \(R(123)\le(r-1)sU_3\), the coarse and third budgets are
at most \(rsU_2,rsU_3\), using \(R(456)\le R(3456)\le sU_2\)
and \(H_4+R(56)\le R(S_4)\le sU_4\).
Hence failure forces
\[
 R(123)>(r-1)sU_3,\quad
 \ell Y_3\ge J(12,3)>(r-2)sU_3.                          \tag{12}
\]
The chain with coarse \(1|23456\) and actual \(S_3,S_4,S_{23}\)
also fails, so \(\ell Z_2>(r-1)sU_2\).
The cheap pair yields the correct normalization
\[
 \ell>c_0(r-2)u.                                        \tag{13}
\]

The legal matching repair
\[
 P_2\to P_3\to1|2|34|56\to S_{34}\text{ or }S_{56}
\]
has fourth risk bounded both by \(sU_3\) and by \(sU_4+d_{34}\).
The latter bound uses the actual (11), which contains 56.
If \(\lambda<r\), fine56 is affordable and failure gives
\(d_{34}>(r-1)sU_4\). If \(\lambda\ge r\) and \(u>r\lambda\),
then \(u>r^2\). In the other case, the fourth layer is affordable,
so fine34 must fail. Thus failure gives either
\[
 u>r^2,\qquad\text{or}\qquad R(34)>(r-1)sv.               \tag{14}
\]

Suppose \(x_4\le1/2\) and use the second case of (14).
Equation (12) ensures \(Y_3>0\).
Ordered means and monotonicity of \(h(x)/x\) give
\[
 R(34)\le(1+Y_4/Y_3)H_3\le(1+Y_4/Y_3)v.
\]
Since \(c_0Y_4\le H_4\le v\), it follows that
\[
 Y_3<\frac{v}{c_0[(r-1)s-1]}.
\]
Also \(R(34)\le R(P_3)\le sU_3\) gives \(u>r-1\).
Combine these facts with (12):
\[
 \ell>c_0(r-2)s[(r-1)s-1]\,u>r^3/128.                  \tag{15}
\]
The first case of (14) has the same conclusion from (13).
Thus (1) holds for (11) whenever \(x_4\le1/2\).

For \(x_3\ge1/2\), the accepted M19 anchor proof applies after
replacing its original-atom coarse bound by (13). Its only
half-specific inputs are \(c_0Z_{34}\le v\) and
\(Z_{34}\le2Y_3\); it does not require \(x_2\le1/2\).
This is a finite corollary check, detailed in
[retained23.md](retained23.md).

The unresolved second-crossing domain is
\[
                         x_3<1/2<x_4.                  \tag{16}
\]
Equation (8) still gives a quadratic lower bound on \(p\), but
(13) concerns \(u\), not \(p\). Under failure below a cubic
threshold, one must in particular have \(r-1<u\le r^2/2\),
\(R(34)>(r-1)sv\), and \(p>(r-2)^2\).
The precise inequalities retained for (16) are in the note;
no implication \(u\gtrsim r^2\) has been established there.

## 6. Affordable fourth refinements: two new explicit bounds

Assume \(C_4(P_3)\le2sU_4\).
Two simultaneous coarse/third replacements are
\[
 (123|456,\ 123|4|56),\qquad
 (1|23456,\ 1|234|56).
\]
Their increases from the respective actual old levels are bounded
by \(\ell Y_3\) and \(\ell Z_2\).
Choosing the smaller coordinate costs at most
\(\ell sv/c_0\), by the cheap23 budget.

If an affordable matching fourth layer retains 56, both
replacements can use \(W_4=1|23|4|56\), whose risk is at most
\(2sU_4+sv\), and then \(S_{23}\). This proves
\[
 \boxed{\tau/s\le\max\{3,\ 1+\ell/(c_0u)\}.}              \tag{17}
\]
If the available affordable fourth layer instead splits 56,
the respective fourth replacements are \(123|4|5|6\) and
\(1|234|5|6\). Their increments must be paid at \(U_4\), giving
\[
 \boxed{\tau/s\le2+\ell/(c_0\lambda).}                   \tag{18}
\]
The full partition identities and all four budgets are proved in
[affordable_left.md](affordable_left.md).
These are new midpoint-free bounds, not a cubic closure.
They require additional middle-scale amplification; (8) alone
does not supply it. If an affordable minimizer retaining 56
exists among ties, (17) is available.

## 7. Other exact threshold consequences

For the crossing-triple interface
\(S_3=1|234|56,\ S_4=1|234|5|6\), the actual ancestors
\(1234|56\) and \(1|23456\) both connect to \(S_3,S_4,S_{23}\).
Their differences from \(P_2\) are bounded by
\(\ell Y_{34}\) and \(\ell Z_2\). Since
\(R(234)\le sU_4\) pays \(F(Z_2,Y_{34})\), failure implies
\[
 \ell>c_0(r-1)p/\lambda.                                \tag{19}
\]
The internal pair34 has \(\rho_{34}\le sU_4\).
For \(\lambda\le r\), combine (7) with (19) to obtain the
cubic obstruction (10). The large-\(\lambda\) range is not
settled by this argument.

For the central interface
\(S_3=1|2345|6,\ S_4=1|23|45|6\), the same changed-third
construction as in Section 5 gives (13).
There is also the actual chain
\[
 P_2\to12|345|6\to1|2|345|6\to S_e,\quad e=34\text{ or }45.
\]
Its first three prices are at most
\(s,2s,s(U_3/U_4)\). Product selection on original 345,
using \(R(345)\le R(S_3)\le sU_3\), supplies
\(\rho_e\le v+\sqrt{su}\,v\).
Consequently, under failure,
\[
 U_3/U_4\le r\quad\Longrightarrow\quad u>(r-2)^2.
\]
If \(\lambda\ge r\) and \(U_3/U_4>r\), then \(u>r^2\)
directly. Together with (13), these give a cubic obstruction
unless
\[
                 \lambda<r<U_3/U_4.                    \tag{20}
\]
These are statements at the specified failure threshold \(r\).
They are not uniform theorems obtained by treating \(\lambda\)
or \(U_3/U_4\) as fixed absolute constants.

## 8. New replacements for the formerly half-dependent pair path

First let the actual fourth witness be
\(S_4=1|2|345|6\), of risk at most \(sU_4\).
Set \(Q_3^0=12|345|6\); its risk is at most
\(sU_4+d_{12}\le2sU_3\).
The full chain \(P_2,Q_3^0,S_4,S_{34}\) or \(S_{45}\)
then shows that failure forces both
\(\rho_{34},\rho_{45}>rsv\).
The product input on original 345 implies
\[
 R(345)>(rs-1)^2v,\qquad
 u\ge\lambda>(rs-1)^2/s.                               \tag{21}
\]

There is also a fourth layer
\(W_4=1|23|45|6\), with
\[
 R(W_4)-R(S_4)=d_{23}-J(3,45)\le d_{23}\le sv.
\]
It is therefore affordable at \(2sU_4\).
The two full replacement chains have second and third layers
\[
 (123|456,\ 123|45|6),\qquad
 (1|23456,\ 1|2345|6),
\]
then use \(W_4,S_{23}\). Their coarse increases from \(P_2\)
are at most \(\ell Y_3,\ell Z_2\). Their third increases from
\(Q_3^0\) are exactly
\[
 J(12,3)-J(3,45)\le\ell Y_3,\qquad
 J(2,345)-d_{12}\le\ell Z_2.
\]
Since \(Q_3^0\) costs at most \(2sU_3\), failure forces
both label coordinates times \(\ell\) above \((r-2)sU_3\).
The cheap23 bound therefore gives \(\ell>c_0(r-2)u\).
Together with (21),
\[
 \ell>c_0(r-2)(rs-1)^2/s>r^3/8.                         \tag{22}
\]
This proves (1) for this entire fourth-layer shape, without
using its actual third layer or any affordability assumption.

Next let \(S_4=12|3|45|6\) and
\(C_4(P_3)>2sU_4\). If its actual third layer is \(123|45|6\),
the coarse \(123|456\), that third layer, \(W_4\), and \(S_{23}\)
give a direct price at most \(2s\).
The other possible actual third layers are
\[
                 12|345|6\quad\text{and}\quad12|3|456.
\]
Each refines \(P_2\) and leads to \(S_4,S_{45}\), so failure
implies \(\rho_{45}>rsv\).
The costly matching-fourth condition gives
\[
 d_{34},d_{56}>2sU_4-\rho_{12}\ge sU_4\ge\rho_{45}.
\]
For the first third layer, the product on 345 uses expensive
34 and 45; for the second, the product on 456 uses expensive
45 and 56. In either case the group is contained in the
actual \(S_3\), giving \(u>(rs-1)^2/s\).

The same \(W_4\) costs at most \(2sU_4\).
For the first third layer use the two replacements just displayed.
For the second use
\[
 (123|456,\ 123|45|6),\qquad
 (1|23456,\ 1|23|456).
\]
The left third costs at most \(sU_3+\ell Y_3\);
the right third costs at most \(sU_3+d_{23}\le2sU_3\).
Both coarse increases retain their respective directional bounds,
and \(W_4\) refines both third layers.
Failure again yields \(\ell>c_0(r-2)u\), hence (22).
These proofs replace the old three-pair half-group cascade.
All exact risk differences are in the supplementary note, Section 10.

## 9. Deduplication, final coverage, and nonclaims

The bounded old-interface check in
[remaining_interfaces.md](remaining_interfaces.md) shows that
all uses of \(x_2\le1/2\) in the M19 cover can either be removed
directly or replaced by the M21 directional increments. The
remaining half inputs concern only original atoms 3--6 and
are valid when \(x_3\ge1/2\). With explicit \(v>0\), the whole
left class on this half-domain therefore retains
\[
 \tau/T\le64\ell^{1/3}.
\]
No old family, flat minimum, or training run was recomputed.

For the whole M22 class the main new completions are Sections 4
and 8, with the further new partial results in Sections 5--7.
An all-class cubic conclusion would still require, at least,
the affordable \(x_3<1/2\) middle-scale transfer, the second
crossing (16), the central range (20), and the large-\(\lambda\)
crossing-triple range.

At the original threshold \(t=2T\), the finite cover is as follows.
It uses the accepted interval adjacent-witness reduction, not a
restriction of the unrestricted optimum \(\tau\).

| Actual fourth-witness shape after the affordable branch | Status for \(x_3<1/2\) |
| --- | --- |
| \(123\mid4\mid5\mid6\) | Direct complete chain of price at most \(2t\). |
| \(1\mid234\mid5\mid6\) | Form \(1\mid234\mid56\) at threshold \(s=2t\); Section 7 closes the \(\lambda\le r\) failure range. Large \(\lambda\) remains. |
| \(1\mid2\mid345\mid6\) | Section 8 closes every actual third ancestor at threshold \(t\). |
| \(1\mid2\mid3\mid456\) | Section 4 supplies retained-23 witnesses at threshold \(2t\). |
| \(12\mid3\mid45\mid6\) | Section 8 closes all three actual third ancestors in this costly branch. |
| \(1\mid23\mid45\mid6\) | Third \(123\mid45\mid6\) is direct; third \(1\mid23\mid456\) is Section 4; central third \(1\mid2345\mid6\) has only the range (20) left. |
| \(1\mid23\mid4\mid56\) | Third \(123\mid4\mid56\) is direct; third \(1\mid23\mid456\) is Section 4; third \(1\mid234\mid56\) has only (16) left. |

The three matching fourth refinements lie in the affordable branch
or are excluded by \(C_4(P_3)>2tU_4\).
Thus the four named remaining interfaces are an exhaustive
unclosed list after the already accepted finite shape reduction.
For threshold-dependent ranges, evaluate \(r=16\ell^{1/3}\)
at their stated common threshold \(s\).
No listed necessary condition is presented as a counterexample.

The accepted M15 family remains a lower bound for the full
requested left class, but a matching upper bound for that
entire class has not been proved here. The general nonmatching
problem and \(G_6\) are unchanged. No external originality,
neural-network quality benefit, or quality/scale/total-cost
advantage is certified. Scientific numerical executions: zero.
