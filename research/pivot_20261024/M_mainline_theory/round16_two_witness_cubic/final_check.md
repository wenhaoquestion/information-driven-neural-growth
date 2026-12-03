# M16: bounded independent integration check

The main theorem passes this round's bounded independent review.
No mathematical blocking issue was found. The reviewed statement is
the upper bound for exactly the actual two-witness subclass in
QUESTION.md, with the accepted M15 lower interface giving its order.
No older theorem was re-proved and no numerical calculation was run.

## 1. Material and scope checked

The integrated THEORY.md and the new middle_branch.md were read in
full. The fine-branch argument was independently derived in
fine_branch.md before the main manuscript was written. Only the
statement and definitions in M8 THEORY.md, Section 1, equations
(1)--(3), were read to verify the precise previously accepted
large-\(t\) input. M15 is used solely as an accepted lower-bound
interface; its family was not recalculated.

The main manuscript consistently uses the actual unrestricted
TOTAL-risk \(U_2,U_3,U_4,U_5\), same-source adjacent optimum \(T\),
and \(t=2T\). It does not assume \(P_2\) is flat optimal,
\(\rho(56)\le tU_5\), or an affordable original matching fourth
layer. The two actual witnesses are not identified with each other.

## 2. Every candidate is a single complete chain

All four candidates in Section 2 were checked across every interface.

- C12 keeps \(12\mid3456\), then uses \(12\mid3\mid456\) and
  \(12\mid3\mid4\mid56\). Both \(S_{12}\) and \(S_{56}\)
  refine its fourth layer. The third- and fourth-risk differences
  from the given \(S_3,S_4\) are exactly \(d_{12}-d_{23}\).
  Its four stated bounds \(t,2t,t+d_{12}/U_4\), and
  \(\min(\rho_{12},\rho_{56})/U_5\) are correct.
- C34 keeps the actual \(P_2,P_3\), and the fourth layer
  \(1\mid2\mid34\mid56\) refines \(P_3\). Both indicated
  fifth-layer choices refine it. Its fourth-risk difference
  from \(S_4\) is exactly \(d_{34}-d_{23}\).
- CL and CR respectively use \(123\mid456\) and \(1\mid23456\)
  above the actual \(S_3,S_4,S_{23}\). Each of those three
  finer ratios is at most \(t\). The only possible failure
  of these candidates at threshold \(rt\), \(r\ge2\), is their
  actual coarse risk.

These are already exact-capacity chains and hence permitted
at-most chains. No continuity of an optimized hierarchy or
simultaneous intervalization of independently optimized levels
is needed.

## 3. New coarse entropy lemma

Section 3's original-atom increment inequality is valid also at
posterior endpoints. The component-indicator mutual information
bound gives
\[
J(D,i)\le M\log(1+m_i/M)+m_i\log(1+M/m_i)
\le m_i[1+\log((M+m_i)/m_i)]\le m_i(L+1).
\]
The last step uses the original \(m_i\ge\gamma\) and total mass
\(M+m_i\le1\), not an aggregate minimum or label-mass floor.

The exact coarse-risk differences are
\[
N_L-R(P_2)=J(12,3)-J(456,3),\qquad
N_R-R(P_2)=J(3456,2)-d_{12}.
\]
Thus failure of both actual coarse replacements implies
\[
(r-1)tU_2<\min(m_2,m_3)(L+1).
\]
The cross-half constraints give
\(\min(m_2,m_3)\le2\min(A_2,B_3)\).
The actual fine-pair entropy budget gives
\(2\log2\min(A_2,B_3)\le tU_5\).
Eliminating these quantities proves exactly
\[
L+1>(\log2)(r-1)U_2/U_5.
\]
Its direction, strict inequality, and cancellation of the actual
\(t\) are correct.

## 4. Completeness of the small-\(t\) case split

For \(r\ge16\), \(t\le r/2\), failure of C12 implies the union
of the two alternatives
\[
d_{12}>(r-1)tU_4
\quad\hbox{or}\quad
\rho_{12},\rho_{56}>rtU_5.
\]
They may overlap; disjointness is neither asserted nor needed.
Their union is exhaustive because the first two C12 bounds
already fit below \(rt\).

Write \(q=r-1\), \(v=U_5\), \(\lambda=U_4/v\).

### Expensive middle, \(\lambda\ge r\)

The actual matching budget bounds \(d_{12}\le tU_3\le tU_2\).
Hence \(U_2/v>q\lambda\), and the coarse entropy lemma gives
\[
L+1>(\log2)q^2\lambda>r^3/128.
\]
No flat optimality of the parent is used.

### Expensive middle, \(\lambda<r\)

The actual \(S_4\) gives
\(\rho_{56}\le tU_4<rtv\). Thus \(S_{56}\) is affordable
at the test threshold in both C12 and C34. Their failure
forces both \(d_{12}>qtU_4\) and \(d_{34}>qtU_4\).
Both belong to the same actual \(P_3\), so
\(U_3>2qU_4\).

With \(D=R(456)\), the genuine flat comparison
\(U_3\le R(S_3)\le\rho_{23}+D\) then yields
\[
D>(2q\lambda-t)v.
\]
The two simplifications in the manuscript are valid uniformly:
\(q\lambda>t\), and
\[
(2q-2t)\lambda-t\ge r/2-2>0.
\]
Consequently \(D>q\lambda v\) and
\(D>2tU_4\ge2R(56)\).

If \(Z_{56}>0\), the zero-fraction addition bound gives
\(D\le(1+z_4/Z_{56})R(56)\), hence \(z_4>Z_{56}\).
If \(Z_{56}=0\), then \(R(56)=0\), and \(D>0\) forces
\(z_4>0\) directly. Thus \(Z_{456}<2z_4\) in both cases,
and all subsequent divisions by \(z_4,Z_{456}\) are legitimate.

The large \(34\) gap then gives
\(z_3/z_4>qt\lambda-1\). The anchor
\(a=Z_{3456}/Z_{456}\) satisfies \(a>qt\lambda/4\).
Using \(c_0Z_{3456}\le H_0\le v\) in the actual entropy
envelope gives
\[
R(3456)/v>q^2t\lambda^2/8.
\]
The original parent budget therefore yields
\(U_2/v>q^2\lambda^2/8\), and the coarse lemma gives
\[
L+1>(\log2)q^3\lambda^2/8>r^3/128.
\]
The \(q=r-1\) factors, the direction of the flat comparison,
and the endpoint \(Z_{56}=0\) case all pass.

### Expensive fine choices

Fine failure and the actual \(S_4\) imply \(\lambda>r\).
The legal four-cell competitor \(1\mid23\mid45\mid6\)
satisfies \(U_4\le\rho_{23}+d_{45}\); thus
\(d_{45}>(r-t)v\ge rv/2\).

The independent fine proof verifies
\[
R(456)/v>r^2t/16.
\]
The integrated version then correctly shortens the conclusion:
the actual \(S_3\) budget gives
\(R(456)\le tU_3\le tU_2\), hence \(U_2/v>r^2/16\).
The coarse lemma supplies the required cubic bound.
Throughout this branch the entropy baseline is charged to
\(v=U_5\), while \(U_4/U_5\) is retained in the flat comparison.
Neither 45 nor 56 is treated as a \(tU_5\)-affordable pair.

If \(z_6=0\), the fraction \(z_5/(z_5+z_6)\) equals one.
Also \(z_5>0\) follows from the positive \(R(56)\) forced
by fine failure. Thus no zero-label ratio is used implicitly.

## 5. Entropy envelopes, constants, and large \(t\)

The envelope
\[
R(G)\ge aR(E)-Z_G(1+\log a),\qquad a=Z_G/Z_E,
\]
follows from the stated entropy bounds and \(M_G\ge M_E\);
it does not require \(Z_G\le M_E\).
The half-interval chord and \(1+\log a\le a\) justify
the common normalized form. Every anchor used has
\(Z_E>0\), as checked above.

All finite constants have slack. For example
\(q\ge r/2\), \(\log2>1/2\), and \(\lambda\ge1\)
give the most delicate middle estimate
\[
(\log2)q^3\lambda^2/8>r^3/128.
\]
The fine estimate is strictly stronger than the same constant.

The cited accepted M8 statement is exactly
\[
\tau\le(1+\sqrt{L+1})/\log2\le4\sqrt{L+1}.
\]
The precise source reference was verified, without reviewing its
proof. Its extension to endpoint or repeated posteriors on
\(U_5>0\) follows from the finite-partition continuity argument
in the manuscript. The approximating sources do not have to
preserve the special witnesses because this input is general.

If \(t>r/2\), the accepted bound and \(\tau>rt\) give
\(L+1>r^4/64\ge r^3/4\) for \(r\ge16\).
Thus the uniform necessity \(L+1>r^3/128\) holds over the
entire stated case split.

## 6. Inversion, degenerate domain, and final scope

For \(\ell=L+1\), choose \(r=16\ell^{1/3}\ge16\).
Failure would imply
\(\ell>r^3/128=32\ell\), which is impossible. Hence
\[
\tau/T\le32(1+L)^{1/3}.
\]
This inversion is finite, not merely asymptotic.
In the small-\(t\) proof, failure of all four explicit candidates
alone suffices for the contradiction, so the asserted existence
of one candidate meeting all budgets is also justified.
For large \(t\), the accepted general whole-chain theorem supplies
the required chain.

The main theorem explicitly uses \(U_5>0\). Its discussion of
\(U_5=0\) is mathematically correct: all positive-mass atoms must
have pure labels, a zero-risk nested at-most chain exists, and
normalization requires a stated convention. No positive ratio
is obtained by division by zero. All other endpoint and tie cases
are included.

The final clarification that a finite cross-half witness itself
excludes \(U_5=0\) was also checked: positive original masses
give \(A_2,B_3>0\), hence
\(\rho_{23}\ge F(A_2,B_3)>0\), contrary to a finite
\(\rho_{23}\le tU_5\) if \(U_5=0\). The degenerate-domain
discussion therefore does not add such a source to the
finite-threshold subclass.

The accepted M15 lower interface has the two actual witnesses
required here. It is correctly used to conclude the subclass
order \(\Theta(L^{1/3})\), while the manuscript leaves the
shifted-witness and general six-state upper questions open.

## 7. Nonblocking presentation corrections

Two typographical defects in the initially reviewed main draft
were reported to the coordinator: an unescaped “quad” in the
witness display, and an extra “+” before “retains” in the C34
paragraph. They do not affect any formula or inference.
Both repairs were subsequently verified in the saved main file.

The final main manuscript has passed the bounded independent
integration check. No
additional mathematical condition, exact-flat assumption, or
fine-budget assumption is required. Numerical usage is zero.

