# Finite corollary: the whole actual matching-certificate class

This note integrates M21, M22--M26 and M27--M28, and supplies the
short remaining left-parent/cheap12 chain argument. It is a bounded
finite integration, not a new scientific batch or a second review of
M28's main proof. No numerical work or old theorem recomputation is
used. No control file is changed.

## 1. Class, original benchmark, and common-threshold statement

There are six indivisible original atoms with masses at least
\(\gamma>0\), summing to one, and ordered binary posteriors, including
ties and endpoints. Entropy uses natural logarithms. All \(U_k\) are
the same source's unrestricted deterministic at-most \(k\)-cell TOTAL
flat minima; noncontiguous cells are allowed. Assume \(v=U_5>0\),
put \(\ell=1+\log(1/\gamma)\), and retain

\[
 T=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T.
\]

The full price \(\tau\) minimizes the largest normalized risk over
one nested at-most 2/3/4/5 chain. Its definition is not restricted to
interval chains. Let \(H_0\) be the sum of the six intrinsic entropies,
\(d_{ij}=R(ij)-H_i-H_j\), and \(\rho_{ij}=H_0+d_{ij}\).
The exact-five partition retaining only pair \(ij\) is \(S_{ij}\).

**Common-threshold corollary.** Fix \(s\ge2T\). Suppose the source
has the actual certificates

\[
 P_3=12|34|56,\qquad R(P_3)\le sU_3,
\]
\[
 P_2\in\{12|3456,\;1234|56\},\qquad R(P_2)\le sU_2.
\tag{1}
\]

Then

\[
 \boxed{\tau\le64s\ell^{1/3}.}
\tag{2}
\]

No cheap pair needs to be prescribed in (1). Equivalently, the same
conclusion holds if an additional actual adjacent cheap pair
\(\rho_e\le sv\) is specified: every possible \(e\) is covered below.
No midpoint, matching-fourth affordability, or shape condition on the
independent adjacent witnesses is required.

At the original target \(s=t=2T\), this is

\[
 \boxed{\tau/T\le128\ell^{1/3}.}
\tag{3}
\]

For later use, setting \(s=2t=4T\) instead gives
\(\tau\le128t\ell^{1/3}=256T\ell^{1/3}\). This does not redefine
\(T\), and the factor two must not be omitted when normalizing.

## 2. The actual independent witnesses and reflection

[M9, Theorem 2](../round9_adjacent_composition/THEORY.md) supplies
both an exact interval 3/4 pair and an exact interval 4/5 pair:

\[
 S_4\text{ refines }S_3,\quad R(S_k)\le2\tau_{34}U_k\le sU_k,
\]
\[
 Q_5\text{ refines }Q_4,\quad R(Q_j)\le2\tau_{45}U_j\le sU_j.
\tag{4}
\]

The two pairs need not fit each other or the actual \(P_2,P_3\).
They are used as separate inputs only where the chosen proof needs
them. An exact interval five-cell partition of six atoms retains
exactly one adjacent pair. Consequently \(Q_5=S_e\) for some
\(e\in\{12,23,34,45,56\}\), and \(\rho_e\le sv\).

The endpoint extension is the finite-partition argument already used
by M27--M28: keep masses fixed, perturb posteriors to strictly ordered
interior values, and select a subsequence with constant interval
witnesses. Since \(v>0\), all relevant positive denominators and the
finite minima defining \(T\) are continuous. The limiting witnesses
retain (4). The special certificates (1) need not persist on the
perturbing sources, since M9 is applied globally there.

The exact reflection

\[
 m'_i=m_{7-i},\qquad x'_i=1-x_{7-i}
\tag{5}
\]

preserves ordering, the mass floor, all partition risks, every
\(U_k\), \(\tau\), each adjacent optimum, and \(T\). It exchanges
the two parents in (1), preserves matching \(P_3\), and maps
\(12\leftrightarrow56\), \(23\leftrightarrow45\), and
\(34\leftrightarrow34\).

## 3. Short direct completion: left parent and cheap12

This paragraph needs only a common \(s\ge2\), actual left \(P_2\)
and matching \(P_3\) with the budgets (1), \(\rho_{12}\le sv\),
and one actual nested exact interval \(S_3,S_4\) with budgets
\(sU_3,sU_4\). It proves \(\tau\le4s\).

Write

\[
 C_4(P_3)=H_0+\min(d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56}).
\]

If \(C_4(P_3)\le2sU_4\), a minimizing matching fourth refinement
can retain12 at an extra cost at most \(d_{12}\le sv\). Together
with \(P_2,P_3,S_{12}\), it forms one complete chain of price at
most \(3s\).

Otherwise the two matching refinements retaining12 show
\(d_{34},d_{56}>2sU_4-\rho_{12}\ge sU_4\). An actual fourth
partition of risk at most \(sU_4\) therefore cannot have34 or56
inside a cell, by TOTAL-risk refinement monotonicity. Among the ten
interval exact-four shapes, only the following remain:

\[
 A=123|4|5|6,\qquad E=12|3|45|6,\qquad F=1|23|45|6.
\tag{6}
\]

For \(A\), use the exact chain

\[
 123|456\ \longrightarrow\ 123|4|56\ \longrightarrow\ A
       \ \longrightarrow\ S_{12}.
\tag{7}
\]

Its coarse risk is at most \(R(A)+R(P_2)\le2sU_2\), since
\(R(123)\le R(A)\) and \(R(456)\le R(3456)\le R(P_2)\).
Its third risk is exactly \(R(A)+d_{56}\le sU_4+sU_3\le2sU_3\).
The actual matching third budget supplies the bound on \(d_{56}\).
The other prices are at most \(s\).

For \(E\), the three possible actual interval third ancestors are
\(12|345|6\), \(12|3|456\), and \(123|45|6\). The first two
already refine the actual left parent; append \(E,S_{12}\) to get
price at most \(s\). For the third, use coarse ancestor \(123|456\).
Its risk is at most
\(R(S_3)+R(3456)\le sU_3+sU_2\le2sU_2\), while the remaining
three prices are at most \(s\). Thus this E argument gives
\(\tau\le2s\) **without any costly premise**.

For \(F\), move original atom2 from23 into1, giving \(E\). The
fourth-risk change is \(d_{12}-d_{23}\le d_{12}\le sv\). Its
possible third ancestors and chosen new thirds are

| Actual third of F | Chosen third of E | Exact risk change |
| --- | --- | --- |
| 123∣45∣6 | 123∣45∣6 | 0 |
| 1∣2345∣6 | 12∣345∣6 | \(d_{12}-J(2,345)\le d_{12}\) |
| 1∣23∣456 | 12∣3∣456 | \(d_{12}-d_{23}\le d_{12}\) |

Here \(J(B,C)=R(B\cup C)-R(B)-R(C)\ge0\). The new third and
fourth budgets are at most \(2sU_3,2sU_4\); the original matching
and cheap12 certificates also fit the common threshold \(2s\).
Apply the preceding E argument at that threshold to obtain
\(\tau\le4s\). No costly assumption is carried through this
transfer, and \(T\) is unchanged.

All displayed chains are nested exact-capacity chains of original
atoms, hence admissible for the unrestricted at-most objective.
Reflection gives the same direct result for right parent and cheap56.

## 4. Actual common-threshold interfaces of the accepted results

The use of \(s\ge2T\) here is justified by the following input
inspection; it is not a free renaming of a theorem stated at \(t=2T\).

* **Left cheap23:** [M26](../round26_left_affordable/THEORY.md)
  gives \(64s\ell^{1/3}\) for any common \(s\ge2\) in the
  affordable branch \(C_4(P_3)\le2sU_4\). The costly cover in
  [whole_left_corollary.md](../round26_left_affordable/whole_left_corollary.md)
  requires the actual nested 3/4 pair in (4). With budgets \(sU_k\),
  the same exclusion removes matching fourth shapes only when
  \(C_4(P_3)>2sU_4\). Its M22--M25 inputs have explicit general
  common-threshold interfaces. The two constructed transfers use
  \(2s\), giving at most \(32s\ell^{1/3}\) in the costly cover.
  The \(x_3\ge1/2\) part uses the bounded M22 audit of M19:
  M19 Section 2 explicitly records the general-threshold interface
  of its inputs; its finite cover needs only the supplied 3/4 budgets.
  Thus the whole left cheap23 bound is \(64s\ell^{1/3}\).
* **Right cheap23:** [M21](../round21_right_same_half/THEORY.md),
  Sections 3--6, proves its residual results at a common \(s\ge2\).
  Section 7 uses \(t=2T\) to obtain the actual independent 3/4 pair.
  Supplying (4) at budget \(s\) permits its same finite cover:
  direct cases cost at most \(2s\), and all residuals at most
  \(16s\ell^{1/3}\). Its affordable bound is smaller. Hence the
  common-threshold whole class bound is \(16s\ell^{1/3}\).
* **Right cheap12:** [M27](../round27_right_internal_pair/THEORY.md),
  Section 2, gives its fixed E configurations at arbitrary common
  \(s\ge2\), with no costly premise. Section 7 uses only actual
  3/4 budgets to reduce to A, E, F. Its F transfer pays \(2s\)
  explicitly and invokes that fixed theorem, yielding
  \(32s\ell^{1/3}\). The original \(T\) is not enlarged.
* **Left cheap34:** [M28 THEORY.md](THEORY.md), Sections 2--4,
  needs the actual low 4/5 pair in (4). At common \(s\), its
  affordable branch gives \(3s\). In the costly branch,
  \(d_{12},d_{56}>sU_4\), so the pair retained by \(Q_5\) is
  23,45, or34. Pair23 supplies an actual cheap23 certificate for
  the preceding whole-left interface; pair45 supplies the reflected
  right-cheap23 interface. If it is34, the compatible actual fourth
  is B=1∣234∣5∣6 or C=1∣2∣345∣6. M28 Section 3 states the B
  theorem at arbitrary common \(s\ge2\), with its actual fourth
  budget explicit, giving \(16s\ell^{1/3}\); C gives \(2s\).
  The maximum is therefore \(64s\ell^{1/3}\).

In particular, the M28 common-threshold conclusion here **does not**
assert a cubic bound from only arbitrary-\(s\) matching, cheap34,
and central F middle certificates. Its necessary additional low 4/5
edge is guaranteed here by \(s\ge2T\). The separate general-\(s\)
central-F cubic question is not answered by this integration.

## 5. Exhaustive pair table and the lower family

The following entries are coefficients \(C\) in
\(\tau\le Cs\ell^{1/3}\). For the two direct entries, the
stronger estimate is \(\tau\le4s\). Every reflected application
uses (5) and preserves the same \(s,T,U_k\).

| Actual cheap pair e | Left P2=12∣3456 | Right P2=1234∣56 |
| --- | --- | --- |
| 12 | 4, Section 3 | 32, M27 |
| 23 | 64, M26 whole-left | 16, M21 |
| 34 | 64, M28 | 64, reflected M28 |
| 45 | 16, reflected M21 | 64, reflected M26 whole-left |
| 56 | 32, reflected M27 | 4, reflected Section 3 |

By (4), at least one row applies to every source with (1). The largest
entry proves (2), and \(s=2T\) gives (3).

For the exact target class (1) at \(s=2T\), the accepted
[M15 family](../round15_costly_middle/THEORY.md) is an actual member
for every sufficiently small \(\gamma\): its continuously varying
parameter \(b\) has exact minimum mass \(\gamma=\exp(-b^3)\),
\(U_5\sim\exp(-b^3)>0\), left-parent ratio eventually one,
matching-third ratio tending to \(3/2\), and true \(T\to3/2\).
Thus both actual matching budgets fit \(t=2T\to3\). Its cheap23
ratio tends to \(1+2\log2<3\), though that extra certificate is not
required in the present class definition. M15 Section 6 proves
\(\tau\ge b/16\) for all unrestricted noncontiguous at-most full
chains. Taking \(b=[\log(1/\gamma)]^{1/3}\) realizes all sufficiently
small mass floors, rather than only a subsequence.

Consequently, if \(\mathcal M_\gamma\) denotes precisely the
ordered six-atom class (1) with mass floor \(\gamma\), \(v>0\),
and \(s=2T\), then

\[
 \boxed{\sup_{\mathcal M_\gamma}\tau/T
       =\Theta\!\left([\log(1/\gamma)]^{1/3}\right)
       \quad(\gamma\downarrow0).}
\tag{8}
\]

This lower statement is for the union of all matching-certificate
cases. It does not establish a matching lower bound for each row,
parent, cheap34 subclass, or affordable subclass separately.

## 6. Scope retained

The remaining nonmatching P3 configurations have not been converted
to (1) by this note. In particular, the existence of an arbitrary
low-price 2/3 edge does not itself prove actual matching certificates
at \(2T\), or at any other fixed multiple. Such a transfer would
require its own same-chain, original-denominator argument. General
\(G_6\) therefore retains the known range between orders
\(L^{1/3}\) and \(\sqrt L\).

The old full mathematical-verification and final neural-network
quality, scale, and total-cost obligations remain open. This finite
partition result certifies neither external originality nor training
advantage. Scientific numerical executions, training, scans, and
numerical runtime in this integration: zero.
