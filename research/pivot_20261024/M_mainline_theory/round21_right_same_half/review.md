# M21 bounded independent review

**Disposition: accepted within the stated right-matching class.**
The current THEORY.md proves
\[
 \tau/T\le32\ell^{1/3},\qquad
 \ell=1+\log(1/\gamma),
\]
without a midpoint restriction, and proves the stronger affordable-middle
bound
\[
 \tau/T\le3+2(1+\ell/(2\log2))^{1/4}
          \le6\ell^{1/4}.
\]
I found no mathematical correction needed in the integrated proof.

This is one bounded review of the new round. It does not re-audit the
earlier research program or establish a matching lower bound.

## 1. Review independence and inputs

I independently checked the new arguments in crossing_four.md,
left_parent_half.md, and the complete integrated THEORY.md. This includes
the directional increment proof, the actual chains behind both new
coarse obstructions, the residual case closure, and the final coverage.

I authored affordable.md. My check of that note and its integration is
therefore **author self-check**, not an independent second verification.
The root agent separately reported an independent check of its full-chain
budgets, half-partition mass bound, and finite inversion.

The M9 adjacent factor-two interval-witness theorem and the M20 ordered
three-aggregate product theorem are accepted statement-level inputs.
Their old proofs were not reopened. No old numerical family was rerun.
Numerical executions in this review: zero.

## 2. Directional risk and mass-floor checks

For ordered aggregate means, the locally proved bound
\[
 J(A,B)\le
 Z_A[1+\log((M_A+M_B)/M_A)]
\]
is valid without a midpoint condition. In the zero-label part of the
Jensen gap, the contribution of the right aggregate is nonpositive.
The remaining zero-label contribution is at most the displayed logarithmic
term. The positive one-label contribution is at most
\[
 Y_B\frac{q-q_B}{1-q}
 =M_A(q_A-q_B)\frac{Y_B}{Y_A+Y_B}\le Z_A.
\]
Reflection gives the companion bound using \(Y_B\).
Every aggregate used in the proof contains original atoms, so its mass
is at least \(\gamma\), and the union mass is at most one. Hence
\[
 J(A,B)\le\ell\min(Z_A,Y_B).
\]
Endpoint values follow by continuity. This does not assert that either
label mass is an intrinsic-entropy minority mass.

The separate universal comparison
\[
 U_2\le(1+\ell/c_0)H_0\le(1+\ell/c_0)v,\qquad
 c_0=2\log2,\quad v=U_5,
\]
is valid because it uses the actual partition into posterior halves.
Within each half the designated minority mass \(Z\) satisfies
\(c_0Z\le H\), and the original atom mass floor gives
\(R\le H+\ell Z\). The proof never applies that minority bound to
an arbitrary group such as \(3456\).

The coordinate lower bound
\[
 R(E)\ge F(Z_A,Y_B)\ge c_0\min(Z_A,Y_B)
\]
uses disjoint subsets \(A,B\subseteq E\), as required in every application.

## 3. Both new coarse obstructions have actual complete chains

Throughout this section, all matching, parent, cheap23, and actual
middle certificates have the original common threshold \(s\ge2\).
The failure test is \(\tau>rs\), with \(r\ge16\) and \(q=r-1\).

### 3.1 The \(U_4\) bridge from cuts 3 and 5

The original right parent is \(1234\mid56\). When the actual third layer
is \(123\mid45\mid6\), use it. Otherwise, under
\(R(123)\le qsU_3\), construct that same third layer. Its risk obeys
\[
 R(123\mid45\mid6)
 \le qsU_3+\rho_{45}\le qsU_3+sU_4\le rsU_3.
\]
The common fourth layer \(1\mid23\mid45\mid6\) has risk at most
\(2sU_4\), and the fine layer \(S_{23}\) has risk at most \(sv\).
Thus each of the following is one actual nested full chain:
\[
 123\mid456\ \longrightarrow\
 123\mid45\mid6\ \longrightarrow\
 1\mid23\mid45\mid6\ \longrightarrow S_{23},
\]
and the same chain with coarse layer \(12345\mid6\).

All three finer prices fit \(rs\). Therefore both coarse prices must
exceed \(rs\), and the exact differences from the old parent give
\[
\begin{split}
 R(123\mid456)-R(1234\mid56)
 &=J(4,56)-J(123,4)\le\ell Z_4,\\
 R(12345\mid6)-R(1234\mid56)
 &=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\]
The ordering hypotheses in both applications of \(J\) hold.
Consequently \(Z_4,Y_5>qsU_2/\ell\). The actual separate budget
\(R(45)\le\rho_{45}\le sU_4\) proves
\[
 \ell>c_0q\,U_2/U_4.
\]
In particular, this argument does not pay for a fine45 layer at the
\(U_5\) scale.

### 3.2 The \(U_3\) bridge for central and matching-triple witnesses

For actual \(1\mid2345\mid6\), the coarse ancestors are cuts 1 and 5.
Their actual finer chain uses the original third layer, the common
fourth layer, and \(S_{23}\), with prices at most \(s,2s,s\).
The exact comparisons force
\[
 Z_{234},Y_5>qsU_2/\ell.
\]
Both selected coordinates lie in the actual cell \(2345\), whose
risk is at most \(sU_3\). This proves
\[
 \ell>c_0q\,U_2/U_3.
\]

For actual \(12\mid345\mid6\), the two coarse ancestors are cuts 2
and 5. In the required range \(\lambda=U_4/v<r\), \(S_{45}\)
refines either actual fourth layer and has risk at most
\(sU_4=s\lambda v<rsv\). The actual middle layers therefore
complete both candidate chains. Their exact differences force
\[
 Z_{34},Y_5>qsU_2/\ell.
\]
These coordinates lie in the actual cell \(345\), again paid for
at \(sU_3\), yielding the same bridge. No left-parent failure
identity is used in either case.

If any selected label coordinate is zero, its candidate coarse
risk cannot exceed the required failure threshold. The proof
therefore obtains strict positivity before using the entropy
lower bound; there is no division by an unproved positive mass.

## 4. All six residuals retain the original \(s\)

The six actual pairs in THEORY.md (17) are correctly listed.
For each, the constructed common fourth layer satisfies
\[
 R(1\mid23\mid45\mid6)\le2sU_4,\qquad
 \rho_{45}\le sU_4.
\]
These are separate budgets. The first is obtained by splitting
the original triple if needed and inserting 23, or by the exact
gap change \(d_{23}-d_{12}\). The second follows because
\(S_{45}\) refines each original fourth layer.

Thus the two transferred cases do not require replacing \(s\)
by \(2s\). In every new coarse test, \(2s\le rs\) already suffices.

The necessary expensive56 condition is also a genuine full-chain
test. For the central and \(123\mid45\mid6\) third layers,
moving atom5 to singleton6 increases third risk by at most
\(d_{56}\le sU_3\). The resulting third layer refines the old
right parent and has risk at most \(2sU_3\).
For the matching-triple third layer, the actual fourth budget
supplies either affordable fine34 or fine12, and its \(U_5\)
budget follows specifically from \(\lambda<r\).
These tests prove
\[
 d_{56}>qsU_4,\qquad U_3>qU_4.
\]

The two triple tests then prove
\[
 R(123),R(234)>rsU_4-v\ge qsU_4.
\]
The subtraction of \(v\) correctly accounts for all outside
intrinsic entropies. In particular, these inequalities concern
raw cell risks, not falsely identified \(\rho\) risks.

## 5. Large and small \(R(123)\), and the finite constants

The general product chain gives
\[
 \tau/s\le1+\frac1{s\lambda}+\frac{\sqrt p}{\lambda},
 \qquad p=U_2/v.
\]
Full failure therefore forces
\[
 p>(r-2)^2\lambda^2.
\]
Together with \(p\le1+\ell/c_0\), this closes the entire
\(\lambda\ge r\) range.

For the remaining central or matching-triple cases:

- If \(R(123)\le qsU_3\), the changed-third construction and
  \(U_4\) bridge give
  \(\ell>c_0q(r-2)^2\lambda\).
- If \(R(123)>qsU_3\), the actual product bound
  \(R(123)R(234)\le s^2vU_2\) gives
  \(U_2/U_3>q^2\lambda\). The \(U_3\) bridge then gives
  \(\ell>c_0q^3\lambda\).

For actual \(123\mid45\mid6\), the \(U_4\) bridge applies
directly, without the \(R(123)\) split.

Every branch implies the stated relaxed finite obstruction
\[
 r\ge16,\quad\tau>rs\quad\Longrightarrow\quad
 \ell>r^3/128.
\]
Since \(\ell\ge1\), choosing \(r=16\ell^{1/3}\) is permitted
and contradicts that obstruction. Hence
\(\tau\le16s\ell^{1/3}\). At \(s=t=2T\), the resulting
constant is \(32\), as stated in the main theorem.

The affordable branch chooses between two complete chains;
it does not combine selected layers from different chains.
Its fourth-root finite inversion and its conversion to
\(6T\ell^{1/4}\) are consistent with the integrated theorem.
This last check is the author self-check identified in Section 1.

## 6. Coverage, boundary cases, and claim scope

I checked the complete interval census and the displayed risk
constructions in THEORY.md Section 7. Three of the ten exact
interval fourth shapes refine the original matching third
layer and are excluded in the costly-middle branch. The
remaining seven fourth shapes each have three interval third
coarsenings: 15 interfaces have the displayed direct complete
chains, and the remaining six are exactly the new residuals.

Each direct construction is nested and has its stated price at
most \(2t\). In particular, the constructions that change both
middle layers are controlled by the actual old third and fourth
budgets separately; they do not silently promote a \(U_3\) bound
to a \(U_4\) bound.

The interval restriction is imposed only on the selected M9
adjacent witness. All \(U_k\), the adjacent minima, and the
full-chain optimization remain unrestricted. The proof constructs
admissible exact chains, which are also valid for the specified
at-most objective.

The explicit condition \(U_5>0\) keeps every normalized
denominator positive. The endpoint/tie argument in THEORY.md
Section 8 is valid: with original masses fixed, a strict-order
posterior perturbation has continuous finite partition risks and
continuous normalized minima locally. A subsequence fixes the
finite interval witness shapes, and their limiting risks have
the required original thresholds. The special right-parent
certificates need not hold on the approximating sources, since
only the independent adjacent witness is being obtained this way.

The result establishes an upper bound for the actual right-parent,
matching-third, cheap23 class. It gives no matching right-class
lower bound, no sharp constant, no \(\Theta\) claim, and no
general unrestricted \(G_6\) upper theorem. The two accepted older
interfaces are used only in their stated domains. No further
old-round verification is claimed.

The earlier parallel notes retain developmental constants or
scope wording. For the completed six-interface statement, the
integrated THEORY.md and its original-\(s\) budgets are the
controlling formulation. This is an editorial history difference,
not a mathematical discrepancy in the final proof.

