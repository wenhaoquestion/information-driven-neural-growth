# M22 affordable left parent: exact relabel bounds and the remaining gap

This note concerns only the actual left parent
\[
 P_2=12\mid3456,\qquad P_3=12\mid34\mid56,
\]
ordered binary posteriors, original masses at least \(\gamma\), and
the actual unrestricted TOTAL minima \(U_k\). Put
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \quad \lambda=U_4/v,\quad u=U_3/v,\quad p=U_2/v.
\]
Use a common actual threshold \(s\ge2\):
\[
 R(P_2)\le sU_2,\quad R(P_3)\le sU_3,\quad
 \rho_{23}\le sv,\quad C_4(P_3)\le2sU_4.                 \tag{1}
\]
For the requested class, \(s=t=2T\). No midpoint restriction is
imposed in Sections 2--5. This note does not close the entire
affordable left class.

## 1. Bounded check of the already accepted upper-half argument

The affordable M14 proof uses the hypothesis \(x_3\ge1/2\) to
place atoms \(3,4,5,6\) in one half and to compare the two label
masses of atom3. It does not use \(x_2\le1/2\).

More precisely, the three relevant uses in the accepted proof are:

1. \(c_0Z_{3456}\le H_3+H_4+H_5+H_6\).
2. \(Y_3\ge Z_3\), when the cheap23 entropy budget is used to
   obtain logarithmic depletion.
3. The ordered zero-label cascade and the entropy anchor on
   the right four atoms, whose half-group input is supplied
   by item 1.

The simultaneous relabel operations in that argument require
ordered receiver means, not \(x_2\le1/2\). Its cheap23 lower
bound \(R(23)\ge F(Z_2,Y_3)\) is also valid without that condition.

Consequently the accepted affordable M14 finite obstruction and
upper bound extend directly to every \(x_3\ge1/2\), including
\(x_2>1/2\):
\[
 \tau/T\le64
 \left[1+\frac{L}{\log(e+L)}\right]^{1/3},
 \qquad L=\log(1/\gamma).                              \tag{2}
\]
This is a hypothesis audit and a corollary of the accepted proof,
not a new proof of M14 or a new lower-bound claim. No replacement
by the M21 directional estimate is needed.

If a posterior is an endpoint or is tied, use a strictly ordered
interior perturbation that keeps atoms 3--6 above \(1/2\).
Original masses stay fixed. Positive \(v\), finite partition
risks, their minima, and the fixed-certificate normalized costs
are continuous. Apply the accepted general common-threshold
form with a threshold tending to \(s\), then pass to the limit.
Thus the old proof's positive-coordinate presentation creates
no extra endpoint assumption here.

The genuinely missing domain of that accepted route is
\(x_3<1/2\): \(Z_{3456}\) then need not be a minority mass.

## 2. Two exact complete chains from directional increments

Write \(Y_i=m_ix_i\), \(Z_i=m_i(1-x_i)\).
We use the accepted, midpoint-free M21 directional estimate
\[
 J(A,B)\le\ell\min(Z_A,Y_B)\qquad(x_A\le x_B).            \tag{3}
\]
In particular,
\[
 J(12,3)\le\ell Y_3,\quad
 J(2,34)\le\ell Z_2,\quad
 J(2,3456)\le\ell Z_2.                                 \tag{4}
\]

Fix an actual matching fourth refinement \(Q_4\) with
\(R(Q_4)\le2sU_4\). It splits one of the three matching pairs.
The two new third and second layers are
\[
\begin{array}{c|c|c}
 &\text{second layer}&\text{third layer}\\ \hline
 \text{move 3 toward 2}&123\mid456&123\mid4\mid56\\
 \text{move 2 toward 3}&1\mid23456&1\mid234\mid56 .
\end{array}                                                    \tag{5}
\]
Their exact risk differences from the old layers are
\[
\begin{split}
 R(123\mid456)-R(P_2)
   &=J(12,3)-J(3,456)\le\ell Y_3,\\
 R(123\mid4\mid56)-R(P_3)
   &=J(12,3)-d_{34}\le\ell Y_3,\\
 R(1\mid23456)-R(P_2)
   &=J(2,3456)-d_{12}\le\ell Z_2,\\
 R(1\mid234\mid56)-R(P_3)
   &=J(2,34)-d_{12}\le\ell Z_2.                          \tag{6}
\end{split}
\]
These are comparisons with the actual left parent. In particular,
no \(R(1234)\le sU_2\) assertion is made.

The cheap23 certificate gives the coordinate bound
\[
 sv\ge\rho_{23}\ge R(23)\ge
 F(Z_2,Y_3)\ge c_0\min(Z_2,Y_3).                        \tag{7}
\]
We will choose one entire chain in (5), according to which
coordinate is smaller. No layers are selected independently.

## 3. New stronger interface when an affordable fourth layer retains 56

Assume that a matching refinement of price at most \(2s\) retains
56. This means that it is either
\[
 Q_4=1\mid2\mid34\mid56
 \quad\hbox{or}\quad
 Q_4=12\mid3\mid4\mid56.
\]
The same new fourth layer works for both rows of (5):
\[
 W_4=1\mid23\mid4\mid56.
\]
Its exact risk change from \(Q_4\) is respectively
\(d_{23}-d_{34}\) or \(d_{23}-d_{12}\). Therefore
\[
 R(W_4)\le R(Q_4)+d_{23}
          \le2sU_4+sv.                                \tag{8}
\]
It refines both new third layers in (5), and \(S_{23}\)
refines \(W_4\). The two output chains are exact and nested.

For \(a=Y_3\) in the first chain and \(a=Z_2\) in the second,
all four prices are bounded by
\[
 \boxed{\left(
 s+\frac{\ell a}{U_2},\
 s+\frac{\ell a}{U_3},\
 2s+\frac{sv}{U_4},\
 s\right).}                                           \tag{9}
\]
Because \(U_2\ge U_3\ge U_4\ge v\), choosing the smaller
coordinate in (7) proves the explicit upper bound
\[
 \boxed{\frac{\tau}{s}\le
 \max\left\{3,\ 1+\frac{\ell}{c_0u}\right\}.}            \tag{10}
\]
This is a risk-valued complete-chain statement, not just a
source-dependent ratio comparison.

Equivalently, for every \(r\ge3\),
\[
 \boxed{\tau>rs\quad\Longrightarrow\quad
 \ell>c_0(r-1)\,\frac{U_3}{v}.}                         \tag{11}
\]
Before using (7), failure of the individual chains gives the
stronger separate necessary conditions
\[
 \ell Y_3>(r-1)sU_3,\qquad
 \ell Z_2>(r-1)sU_3.                                   \tag{12}
\]
Zero coordinates cause no problem: if one is zero, its candidate
has price at most \(3s\), immediately excluding that failure.

The conclusion requires only the existence of an affordable
matching fourth layer retaining 56. If several minimizing
refinements are tied and one retains 56, this stronger interface
is available.

## 4. The remaining split56 fourth layer

If the available affordable refinement is
\[
 Q_4=12\mid34\mid5\mid6,
\]
use the fourth layers
\[
 W_4^L=123\mid4\mid5\mid6,\qquad
 W_4^R=1\mid234\mid5\mid6
\]
in the corresponding two rows of (5). Both are refined by
\(S_{23}\). Their exact differences from \(Q_4\) are
\[
 R(W_4^L)-R(Q_4)=J(12,3)-d_{34}\le\ell Y_3,
 \qquad
 R(W_4^R)-R(Q_4)=J(2,34)-d_{12}\le\ell Z_2.             \tag{13}
\]
For the same coordinate \(a\), the four actual prices are now
\[
 \boxed{\left(
 s+\frac{\ell a}{U_2},\
 s+\frac{\ell a}{U_3},\
 2s+\frac{\ell a}{U_4},\
 s\right).}                                           \tag{14}
\]
Choosing the smaller coordinate by (7) proves
\[
 \boxed{\frac{\tau}{s}\le2+\frac{\ell}{c_0\lambda}.}     \tag{15}
\]
Thus, for every \(r>2\),
\[
 \boxed{\tau>rs\quad\Longrightarrow\quad
 \ell>c_0(r-2)\,\frac{U_4}{v}.}                         \tag{16}
\]
Here the fourth-layer increment is paid at \(U_4\), not \(U_3\).
Equations (11) and (16) must not be conflated. The split56 case
does not acquire (11) from the same recoding argument.

These bounds remain valid for all ordered means, whether 23
straddles, lies below, or lies above the midpoint.

## 5. What this proves, and the exact unresolved implication

For orientation, the accepted matching-pair insertion argument
gives a separate elementary necessity. Retaining any original
matching pair \(e\in\{12,34,56\}\) in a fourth refinement costs
at most \(2sU_4+d_e\). Hence, for \(r\ge4\),
\[
 \tau>rs\quad\Longrightarrow\quad
 \rho_{12},\rho_{34},\rho_{56}>(r-2)sv.                 \tag{17}
\]
This uses a full chain retaining the original parent and third
layer. For the two pairs retained by the affordable \(Q_4\),
\[
 \rho_i+\rho_j=R(Q_4)+H_0\le2sU_4+v.
\]
Combining with (17) yields the finite ratio necessity
\[
 \lambda>r-2-\frac1{2s}.                               \tag{18}
\]
The new bounds (11)/(16), together with (18), already give
quadratic obstructions. They do not alone give the required cubic
obstruction.

In the retaining56 branch, a further actual inequality
\(U_3/v\ge r^2/C\), for an absolute \(C\), would combine with
(11) to give \(\ell\ge c r^3\).
In the split56 branch, the analogous sufficient input is
\(U_4/v\ge r^2/C\), or a different complete-chain construction
that removes its fourth-layer increment.
These are sufficient missing inputs, not asserted necessary
properties of every failed chain.

In particular, a lower bound on \(p=U_2/v\) alone does not
replace either one: \(U_3\) and \(U_4\) may be much smaller
than \(U_2\). To combine the new internal-pair product bridge
with this note, one would need an additional construction
giving the genuinely coarse-scale condition
\(\ell\gtrsim r\,U_2/v\), or a proved transfer of that
large coarse risk to one of the displayed middle risks.
Neither transfer is established here.

The obstruction is more precise than the loss of a right-half
minority bound. The two relabel chains explicitly exhibit which
level can fail:

- If an affordable fourth layer retains 56, its recoded fourth
  layer is already paid at \(3sU_4\). Failure must occur at
  capacity 2 or 3, and (12) records the resulting \(U_3\) scale.
- If the available affordable fourth layer splits 56, the
  recoded fourth layer itself can be responsible, producing
  only (16).

The actual left-parent restriction is indispensable for any
counterexample attempt. It implies
\[
 R(3456)\le R(P_2)\le sU_2
 \le s\,[R(123)+R(456)].                               \tag{19}
\]
Thus an informal construction with a much more expensive
\(3456\) cell than the admissible cut3 risk is not a member
of this class. No candidate family is certified in this note.

The entire \(x_3<1/2\) affordable subclass remains unclosed
by these arguments. The note supplies the new exact-chain
bounds (10) and (15), the sharp distinction in their actual
normalization levels, and the bounded \(x_3\ge1/2\) corollary
audit. It does not borrow the right-parent fourth-root theorem,
announce a full left-class theorem, or claim a faster family.

Numerical executions and searches: zero. Only the M22 directory
was written; older scientific files and controls were read-only.

