# M23: true-flat exits and an aggregate entropy-density obstruction

Only the frozen second-crossing configuration is considered:
\[
 P_2=12|3456,\quad P_3=12|34|56,\quad
 S_3=1|234|56,\quad S_4=1|23|4|56,\quad
 \rho_{23}\le sv,
\]
where all actual displayed certificates have threshold \(s\ge2\),
\(v=U_5>0\), and \(x_3<1/2<x_4\).
The \(U_k\) remain unrestricted TOTAL flat minima.
Write
\[
 \ell=1+\log(1/\gamma),\quad c_0=2\log2,\quad
 p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
The requested threshold is \(s=t=2T\).

This note proves three new reductions:

* Several true flat2 and flat3 optima give actual fixed-factor
  transfers to already closed classes.
* A new risk inequality closes the present crossing whenever the
  aggregate \(3456\), rather than each of its atoms, has mean at
  most \(1/2\).
* If those exits fail, the exact remaining true-flat shapes and
  joint parent constraints can be stated without replacing any
  actual denominator.

This auxiliary route does not itself close the entire M23 class.
The full theorem was subsequently completed in THEORY.md using
the right-tail anchor. Residual-obstacle language below records
the limits of this particular route, not the final task status.

## 1. Fixed-factor exits from actual flat2 optima

Use the accepted scalar entropy fact that an unrestricted flat
minimum has an interval representative. Exact capacities may be
chosen here: splitting a nonempty interval cell cannot raise risk,
and there are six positive original atom masses. This selection
does not restrict the definition of \(U_2\) or \(U_3\).

If an interval flat2 optimum has cut 1 or cut 4, it is respectively
\[
 1|23456\quad\hbox{or}\quad1234|56.
\]
Both coarsen the actual \(S_3,S_4,S_{23}\). The complete chain
therefore has prices at most \(1,s,s,s\), giving
\[
                         \tau\le s.                    \tag{1}
\]

If a flat2 optimum has cut 5, form the actual right parent
\(\widehat P_2=1234|56\). Its risk obeys
\[
\begin{split}
 R(\widehat P_2)
 &=R(1234)+H_5+H_6+d_{56}\\
 &\le R(12345)+H_6+d_{56}
   =U_2+d_{56}
 \le U_2+sU_3\le(s+1)U_2.                              \tag{2}
\end{split}
\]
The original matching \(P_3\) refines this right parent and still
costs at most \(sU_3\); cheap23 still costs at most \(sv\).
The accepted midpoint-free M21 right-parent theorem thus applies
at the common threshold \(s+1\):
\[
 \boxed{\tau\le16(s+1)\ell^{1/3}\le24s\ell^{1/3}.}        \tag{3}
\]
This is an actual fixed-factor right-parent transfer, not an
assumption that \(R(1234)\le sU_2\).

Consequently, unless one of these known-theorem exits already
closes the problem, an interval flat2 optimum can have only
cut 2 or cut 3. If any optimal representative has one of the
excluded cuts, its exit suffices, regardless of other tied optima.

## 2. Fixed-factor exits and an exact census for actual flat3 optima

Three interval flat3 shapes transfer directly to the closed
retained23 class:
\[
 1|2|3456,\qquad1|23|456,\qquad12|3|456.                 \tag{4}
\]
For the middle shape, keep that actual optimum as the new third
layer. For the other two, set
\[
                  \widehat S_3=1|23|456.
\]
If \(1|2|3456\) is optimal, then
\[
 R(\widehat S_3)
 =H_1+R(23)+R(456)
 \le R(1|2|3456)+d_{23}
 \le U_3+sv.
\]
The inequality uses \(R(3456)\ge H_3+R(456)\).
If \(12|3|456\) is optimal, the exact difference is
\[
 R(\widehat S_3)-R(12|3|456)=d_{23}-d_{12}\le d_{23}.
\]
Thus in both cases \(R(\widehat S_3)\le(s+1)U_3\).
The actual \(S_4=1|23|4|56\) refines \(\widehat S_3\), and
\(S_{23}\) refines \(S_4\). All other old certificates retain
their actual budgets at threshold \(s+1\).
The accepted M22 retained23 theorem gives exactly the bound (3).
For an optimal \(1|23|456\), threshold \(s\) already suffices.

Now assume a high-price test \(\tau>rs\), \(r\ge16\).
The accepted changed-third necessity is
\[
                       R(123)>(r-1)sU_3.               \tag{5}
\]
It excludes any flat3 optimum having a cell containing 123.
Thus the following three interval shapes cannot be flat optima
under this failure:
\[
 123|4|56,\qquad123|45|6,\qquad1234|5|6.                 \tag{6}
\]
Combining (4)--(6), the only interval flat3 shapes not already
handled by these exits are
\[
 \boxed{
 1|234|56,\quad1|2345|6,\quad12|34|56,\quad12|345|6.}     \tag{7}
\]
This is a true-flat selection result. It is not a census of
arbitrarily chosen low-price witnesses, and no flat optimality
of the supplied \(P_3\) or \(S_3\) is assumed.

## 3. A new cross-label inequality

For nonnegative coordinates, homogeneous binary entropy satisfies
\[
 F(a+c,b+d)
 \le F(a,b)+F(a,d)+F(c,b)+F(c,d).                       \tag{8}
\]
Indeed, for a fixed nonnegative second coordinate, \(F\) is concave
in its first coordinate and vanishes at zero, hence is subadditive
there. The same holds with the coordinates exchanged. Apply those
two subadditivity statements successively. Boundary values follow
directly or by continuity.

For two aggregate cells \(A,B\), subtracting their intrinsic
cell risks from (8) gives
\[
 J(A,B)\le F(Z_A,Y_B)+F(Z_B,Y_A).                        \tag{9}
\]
This is a cross-label TOTAL risk inequality. It does not require
a midpoint assumption or an atom mass floor.

Also, for fixed \(z\ge0\), \(F(z,y)/y\) is nonincreasing for \(y>0\).
For \(z>0\), differentiation gives
\[
 \frac{d}{dy}\frac{F(z,y)}y
 =-\frac{z\log(1+y/z)}{y^2}\le0;                       \tag{10}
\]
the zero case is immediate.

These two elementary inequalities are used below in addition
to the accepted failure interfaces.

## 4. New entropy-density depletion from the actual coarse failure

Let
\[
 G=3456,\qquad R_G=R(G),\qquad Y_G=\sum_{i=3}^6Y_i,
 \qquad Z_G=\sum_{i=3}^6Z_i,\qquad x_G=\frac{Y_G}{Y_G+Z_G}.
\]
Keep \(r\ge16\), \(q=r-1\), and \(\tau>rs\).
We may discard the accepted branch \(u>r^2\), which already
implies a cubic obstruction using
\(\ell>c_0(r-2)u\). In the remaining branch, the accepted
interfaces give
\[
 R(34)>qsv,\qquad u>q,\qquad
 Z_2>qZ_G,\qquad
 \ell Y_3>(r-2)sU_3.                                  \tag{11}
\]
In particular \(Y_3>0\). If \(Y_3=0\), sorting would give
\(x_1=x_2=x_3=0\) and contradict (5).
Also \(Y_G\ge Y_3>0\).

The actual finer chain \(S_3,S_4,S_{23}\) attaches to
\(C=1|23456\). Failure implies
\[
 R(C)>rsU_2\ge rR(P_2).                                \tag{12}
\]
Using
\[
 R(C)=H_1+H_2+R_G+J(2,G),\qquad
 R(P_2)=H_1+H_2+d_{12}+R_G,
\]
equation (12) gives the strictly stronger relative-risk relation
\[
 J(2,G)>qR_G+q(H_1+H_2)+r d_{12}.
\]
Since \(q\ge1\), it follows that
\[
                         J(2,G)-H_2>qR_G.              \tag{13}
\]

On the other hand, \(Z_2>qZ_G\ge Z_G\). By (9),
coordinate monotonicity, and \(H_2=F(Z_2,Y_2)\),
\[
 J(2,G)-H_2\le F(Z_2,Y_G).
\]
Using (10), \(Y_G\ge Y_3\), and the cheap23 risk,
\[
 F(Z_2,Y_G)
 \le\frac{Y_G}{Y_3}F(Z_2,Y_3)
 \le\frac{Y_G}{Y_3}\rho_{23}
 \le sv\,\frac{Y_G}{Y_3}.                              \tag{14}
\]
Combining (13),(14) yields the new label depletion inequality
\[
 \boxed{Y_3<\frac{sv}{q}\,\frac{Y_G}{R_G}.}             \tag{15}
\]
There is no use of \(c_0Z_G\le H_0\), which would be false in
general here. The factor \(R_G/Y_G\) is the actual aggregate
entropy per unit one-label mass.

Finally, combine (15) with the last inequality of (11):
\[
 \boxed{\ell>
 q(r-2)u\,\frac{R_G}{Y_G}
 =q(r-2)u\,\frac{h(x_G)}{x_G}.}                        \tag{16}
\]
This is an actual risk inequality derived from a failed complete
coarse chain, the actual parent budget, and cheap23.

## 5. A newly closed aggregate-mean subdomain

If \(x_G\le1/2\), then
\[
                    R_G/Y_G=h(x_G)/x_G\ge c_0.
\]
Since \(u>q\), (16) proves
\[
 \ell>c_0q^2(r-2)>r^3/8.                               \tag{17}
\]
The previously discarded \(u>r^2\) branch has the same relaxed
cubic conclusion from the accepted coarse interface.
Therefore
\[
 \boxed{x_{3456}\le1/2
 \quad\Longrightarrow\quad
 \tau\le16s\ell^{1/3}.}                                \tag{18}
\]
At \(s=t=2T\), the normalized constant is 32.

This is compatible with the frozen atomic crossing
\(x_3<1/2<x_4\): a large atom3 can make the entire aggregate
3456 have mean below \(1/2\). It is not a restatement of either
M22's atomwise \(x_4\le1/2\) or \(x_3\ge1/2\) branch.

More generally, if \(x_G\le a<1\) for a fixed source-independent
\(a\), then \(R_G/Y_G\ge h(a)/a>0\). Equation (16) gives a
cubic obstruction with a constant depending only on that chosen
\(a\). This does not give a uniform constant as \(a\) tends to
one. The entropy-density factor in (16) must be retained when
\(x_G\) is unrestricted.

## 6. Joint constraints in the remaining true-flat cases

The fixed-factor exits in Sections 1--2 and the new subdomain
in Section 5 can be removed before further analysis. In any
remaining high-price case, every selected interval flat2
representative has cut 2 or cut 3, and a flat3 representative
must have one of the four forms (7).

For cut 2 one has the additional equality
\[
                   U_2=R(12)+R_G.                     \tag{19}
\]
For cut 3, writing \(D=R(456)\), one has
\[
                   U_2=R(123)+D.                      \tag{20}
\]
Optimality against the old cut 2 then gives the exact increment
comparison
\[
 J(3,456)\ge J(12,3)>(r-2)sU_3.                        \tag{21}
\]
The actual left-parent budget remains simultaneously necessary:
\[
 R_G\le s[R(123)+D]-R(12).                             \tag{22}
\]
These are joint constraints, not interchangeable candidate
upper bounds.

For example, in the cut3 case, if additionally \(\lambda<r\)
and \(q>s\), the accepted strengthened matching failure
\(R(34)>qsU_4\) and the actual product input give
\[
 R(34)D
 \le (H_3+H_4+R(56))R_G
 \le s^2U_4U_2=s^2U_4[R(123)+D].
\]
Consequently
\[
 \boxed{D<\frac{s}{q-s}R(123),\qquad
 U_2<\frac{q}{q-s}R(123).}                             \tag{23}
\]
The dependence on \(s\) and \(q-s\) is explicit. This comparison
does not force \(u\gtrsim r^2\), and is not stated when \(q\le s\).

The remaining obstacle is now concrete. The new density bound
(16) can lose strength only when \(R_G/Y_G\) is small, equivalently
when the aggregate mean approaches one. In that domain, no proof
here transfers the large true \(U_2\) risk from the remaining
cut2/cut3 candidates to a quadratic \(U_3/v\) lower bound.
Neither (19) nor (20)--(23) establishes a fixed-factor right-parent
certificate on its own.

No faster family is certified, and no claim about the other M22
interfaces, the whole left class, or general \(G_6\) is made.
Numerical executions and parameter searches are zero. Only the
M23 directory was written.

