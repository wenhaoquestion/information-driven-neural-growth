# M28: conditional cubic exits and right-half label depletion

This is a bounded complementary analytic note, not the round's formal
independent review. QUESTION.md, protocol.md and the full coordinator
seed NEXT_CHEAP34_SEED.md were read first. Only this M28 note is
written. Scientific numerical executions and runtime are zero.

The root subsequently closed the actual target \(t=2T\) by using
the additional independent low-price 4/5 witness supplied by M9.
That target argument is separate from this note's general-s central
analysis. The remaining general-s gap discussed here is not a claim
that the actual M28 target remains open.

## 1. Actual assumptions and supplied seed

Keep the six original indivisible ordered binary states, their original
mass floor, the true unrestricted noncontiguous deterministic at-most
TOTAL minima, and the one full-chain objective. Put
\[
 v=U_5>0,\quad\ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \quad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
For an original union D, write
\(\rho_D=H_0+R(D)-\sum_{i\in D}H_i\), with
\(H_0\le v\). At a common actual threshold \(s\ge2\), assume
\[
\begin{gathered}
 P_2=12|3456,\quad R(P_2)\le sU_2,\qquad
 P_3=12|34|56,\quad R(P_3)\le sU_3,\\
 \rho_{34}\le sv,\qquad
 C_3=1|2345|6,\quad R(C_3)\le sU_3,\\
 F_4=1|23|45|6,\quad R(F_4)\le sU_4.
\end{gathered}
\tag{1}
\]
The central third and its refining fourth are actual additional
witnesses at general s. They are not inferred from the original
three certificates at arbitrary s.

Let \(r\ge16\), \(q=r-1\), and suppose \(\tau>rs\).
The coordinator seed supplies the already verified necessary facts
\[
 d_{12},d_{56}>qsU_4,\qquad
 R(345)>(r-2)sU_4,\qquad
 p>q(r-2)\lambda^2.
\tag{2}
\]
They retain their supplied provenance and are not claimed as this
note's discovery. The seed and true-flat2 upper bound already close
the failure range \(\lambda\ge\sqrt r\). Below we may assume
\(\lambda<\sqrt r\), and in particular \(\lambda\le r\).
Thus \(S_{23}\), whose risk is at most \(R(F_4)\le sU_4\),
is affordable as a tested fine output at price at most \(rs\).
It is not a fixed-s cheap23 certificate.

## 2. A central third-level obstruction with its true denominator

If \(R(123)\le qsU_3\), the whole chain
\[
 123|456\longrightarrow123|45|6\longrightarrow F_4
                  \longrightarrow S_{23}
\tag{3}
\]
would have all four prices at most \(rs\). Indeed the coarse
risk is bounded by \(qsU_3+sU_2\le rsU_2\), because
\(R(456)\le R(3456)\le sU_2\). The third risk is at most
\(qsU_3+R(F_4)\le rsU_3\), and the last two prices are at
most \(s\) and \(s\lambda\le rs\). This chain does not
append the incompatible \(S_{34}\) below \(F_4\).

Failure therefore gives
\[
 R(123)>qsU_3,\qquad
 \ell Y_3\ge J(12,3)>(r-2)sU_3,
\tag{4}
\]
using \(R(12)+H_3\le R(P_3)\le sU_3\) and the accepted
directional increment. The actual central chain
\[
 1|23456\longrightarrow C_3\longrightarrow F_4
                    \longrightarrow S_{23}
\tag{5}
\]
has all finer prices within the tested threshold. Its coarse excess
over the actual left parent is
\(J(2,3456)-d_{12}\le\ell Z_2\), so
\[
                         \ell Z_2>qsU_2.
\tag{6}
\]
The actual pair23 budget is only at U4 scale:
\[
 sU_4\ge R(23)\ge F(Z_2,Y_3)\ge c_0\min(Z_2,Y_3).
\]
Combining (4),(6) yields
\[
                  \boxed{\ell>c_0(r-2)u/\lambda.}
\tag{7}
\]
This denominator is not U5. Root and the main central branch also
derived this interface; the present note records its actual chains.

## 3. A cubic exit when the cheap aggregate34 is in the left half

Let \(x_{34}\) denote the mean of the original pair34, not one
of its individual means. Suppose \(x_{34}\le1/2\).

First, if \(\rho_{234}>qsU_4\), subtracting the outside
intrinsic entropy gives
\(R(234)>(r-2)sU_4\). The actual central third pays
\(R(2345)\le sU_3\), so the ordered product on aggregates
2,34,5 gives
\[
 R(234)R(345)
 \le[H_2+R(34)+H_5]R(2345)\le s^2U_3v.
\tag{8}
\]
Both left factors have actual lower bounds, using (2). Therefore
\(u>(r-2)^2\lambda^2\). Equation (7) implies
\[
                  \ell>c_0(r-2)^3\lambda>r^3/8.
\tag{9}
\]
This large-\(\rho_{234}\) exit does not require the half condition.

Otherwise \(\rho_{234}\le qsU_4\). Consider the exact chain
\[
 1234|56\longrightarrow1|234|56
 \longrightarrow1|234|5|6\longrightarrow S_{34}.
\tag{10}
\]
Its third and fourth risks are exactly
\(\rho_{234}+d_{56}\) and \(\rho_{234}\).
The matching-third budget gives \(d_{56}\le sU_3\), so the
third price is at most \(qsU_4/U_3+s\le rs\). The fourth
price is at most \(qs\), and the fine price is at most \(s\).
Consequently its coarse risk must exceed \(rsU_2\).

The exact comparison with the actual left parent is
\[
 R(1234|56)-R(P_2)
      =J(12,34)-J(34,56)\le\ell Y_{34}.
\]
Thus \(\ell Y_{34}>qsU_2\). The genuine left-half entropy
chord applies to the actual cheap aggregate34:
\[
                 c_0Y_{34}\le R(34)\le\rho_{34}\le sv.
\tag{11}
\]
It follows that
\[
 \ell>c_0q p>c_0q^2(r-2)\lambda^2>r^3/8.
\tag{12}
\]
This is stronger than the condition \(x_4\le1/2\): the aggregate
may be in the left half even when atom4 is to the right. The chord
uses its actual paid risk \(R(34)\), not an artificial intrinsic
entropy or aggregate mass-floor bound.

Combining the seed large-lambda exit with (9)--(12), the explicitly
budgeted central configuration satisfying \(x_{34}\le1/2\)
has \(\tau\le16s\ell^{1/3}\).

## 4. Another cubic exit when atom2 is in the right half

Suppose instead \(x_2\ge1/2\). The same actual chain (5) gives
(6), while the genuine original-atom entropy chord gives
\(c_0Z_2\le H_2\le v\). Hence
\[
 \ell>c_0qs p
      >c_0q^2(r-2)s\lambda^2>r^3/8.
\tag{13}
\]
Again large lambda was already closed by the supplied seed, so
this central subdomain has the same \(16s\ell^{1/3}\) bound.
No claim about the unsolved interval between the two half exits
is implied. The remaining central domain may therefore be refined
to \(x_2<1/2<x_{34}\), together with the other failure-test
restrictions retained by the main proof.

## 5. Actual right-half label bounds that do not close the gap

For completeness, suppose \(x_{34}>1/2\). Then atoms5 and6
are also in the right half. Write \(z_i=m_i(1-x_i)\), and let
\[
 A=(r-2)s\lambda-1,\qquad B=qs\lambda-1.
\]
Both A and B are positive. The cheap aggregate chord now gives
\[
                         Z_{34}\le sv/c_0.
\tag{14}
\]
The strict lower bound on \(R(56)\) in (2) forces \(z_5>0\):
otherwise ordering would make both5 and6 pure label1. Monotonicity
of \(h(x)/(1-x)\), using \(x_{345}\le x_5\), yields
\[
 R(345)\le(1+Z_{34}/z_5)H_5
                     \le(1+Z_{34}/z_5)v.
\]
The supplied lower bound on \(R(345)\) then implies
\(Z_{34}>Az_5\). If \(z_6>0\), the same monotonicity gives
\[
 R(56)\le(1+z_5/z_6)H_6\le(1+z_5/z_6)v,
\]
so \(z_5>Bz_6\). If \(z_6=0\), the resulting upper bound
on \(z_6\) holds directly. Thus
\[
 z_5<\frac{sv}{c_0 A},\qquad
 z_6<\frac{sv}{c_0 AB}.
\tag{15}
\]
Since \(r\ge16\), \(s\ge2\), and \(\lambda\ge1\), these
also give the convenient estimates
\[
 z_5<\frac{2v}{c_0r\lambda},\qquad
 z_6<\frac{4v}{c_0r^2s\lambda^2}.
\tag{16}
\]
The only group label bound in this deduction is the actually paid
\(sv/c_0\) bound in (14), not \(v/c_0\). No lower bound on an
original mass is promoted to a bound on a label mass.

These label inequalities do not by themselves settle the remaining
cubic question. For example, combining \(d_{56}\le\ell z_5\)
with (2),(15) only gives
\(\ell>c_0q\lambda A\), of quadratic order in r when lambda
is bounded. A proposed parent-tail entropy amplification can have
an error paid only at the central U3 scale, which is not automatically
dominated by the available U4-scale lower bound. This missing error
comparison was not silently assumed.

The separate target proof can use information absent from (1): an
actual low-price nested fourth/fifth pair at \(t=2T\). Its fine
pair may transfer to an already accepted cheap23 class, or preserve34
and force a directly handled fourth shape. These additional witness
budgets are not manufactured for arbitrary s in this auxiliary note.

## 6. Attempts, endpoint handling, and costs

An initial thought was to make both triple risks directly large
enough for the central product to give a quadratic middle-ratio
bound. If the actual234 risk is small, that deduction is unavailable.
The separate tested triple234 chain instead supplies a group entropy
constraint, whose denominator remains its actual risk. Root and the
main central branch combine those distinct inequalities to obtain
the new general partial upper bound; this note does not relabel
that result as a completed cubic theorem.

Every chain here is exact and nested on the original six atoms.
Positive v keeps all normalized risks positive. The half chords
include equality. Equation (15) checks zero labels before division;
other arguments divide by no label mass. Accepted product and
directional interfaces allow tied and endpoint posteriors.

No new numerical batch, parameter scan, training, installation,
paid computation, upload, user chat, old-file edit, or formal
independent review was performed in this branch. The half exits
and depletion inequalities are conditional proved results, not a
legal faster family, matching lower bound, full cheap34 cubic
closure, all-matching integration, general G6 theorem, or claim
of external originality or practical neural advantage.
