# M19 bounded independent review

This review checks only the new M19 proof and the precise interfaces
it uses. Numerical usage is zero. No earlier source family or
accepted theorem proof was rerun.

The completed checks below establish that the supplied coverage,
Cross1, and Cross2 arguments together support
\[
\tau/T\le64(1+L)^{1/3}
\]
for the entire stated left-matching class. A separate final section
records the bounded literal review of the integrated main manuscript.

## 1. Objects, quantifiers, and accepted interfaces

The reviewed objects use original masses at least \(\gamma\),
actual unrestricted TOTAL-risk \(U_k\), actual same-source
\(T=\max(\tau_{23},\tau_{34},\tau_{45})\), and \(t=2T\).
Output chains remain arbitrary deterministic noncontiguous
at-most chains. No original witness is assumed exactly flat
unless that conclusion is explicitly derived under failure.

Only the following earlier inputs are used:

- M9's adjacent factor-two interval witness theorem and scalar
  flat intervalization;
- M14's affordable-middle theorem with its explicit uniform
  certificate-threshold formulation;
- the accepted M16--M18 witness theorems, with threshold replaced
  only by a displayed fixed absolute multiple;
- the accepted general M8 bound when Cross1's uniform threshold
  is large;
- the accepted M15 lower family only for the final left-class
  lower interface.

The M14 conclusion and its explicit uniform-threshold paragraph
were checked at the statement/interface level. It gives
\(\tau\le32s[1+L/\log(e+L)]^{1/3}\), with no hidden
requirement \(s=2T\) inside the argument.
The M16--M18 formulas use the uniform witness threshold only
through its displayed budgets and \(s\ge2\), including their
general-bound branches. Their conclusions are
\(\tau\le16s(1+L)^{1/3}\).
No source-dependent \(U_4/U_5\) factor is incorporated into \(s\).

## 2. Exhaustiveness of the interval interfaces

An exact interval four-cell partition of six original atoms has
one interval triple or two disjoint interval pairs. There are
four possible triples and six possible disjoint pair choices.
The three pair choices retaining two of \(12,34,56\) refine the
given matching \(P_3\); they are ruled out by the costly-middle
condition because their risk is at least \(C_4(P_3)>2tU_4\).

The seven remaining shapes are exactly those in coverage.md.
Each has four nonempty interval cells, and an exact interval
three-cell coarsening is obtained by merging one of its three
adjacent cell pairs. Thus there are exactly \(7\cdot3=21\)
possible actual interfaces. The table lists all of them, with
no omitted nontrivial interval coarsening.

This restriction applies only to the selected low-risk adjacent
witness. It does not restrict flat \(U_k\), the original full
optimization, or the resulting candidate outputs.

## 3. The current-round right-path replacement lemma

The new lemma in coverage.md is valid. If each of
\(\rho_{34},\rho_{45},\rho_{56}\) exceeds \(rtv\), put
\(s_0=rt\), \(k=s_0-2\), \(v=U_5\).
The baseline correction gives all three merged pair risks
greater than \((s_0-1)v\).
The ordered right-half addition bound yields
\(z_3>kz_4\), \(z_4>kz_5\), and, if \(z_6>0\),
\(z_5>kz_6\). Positive \(R(56)\) gives \(z_5>0\);
ordering then also gives \(z_4>0\).
For \(z_6=0\), the needed fraction is handled directly.

The anchor at 56 has
\[
a=Z_{3456}/Z_{56}>k^2/2.
\]
The right-half chord and the entropy envelope give
\[
R(3456)/v>k^3/2\ge (rt)^3/16.
\]
The original-mass amplification bound is
\[
R(3456)\le H_{3456}+(L+1)Z_{3456}
\le v+(L+1)v/(2\log2).
\]
Its derivation uses original \(m_i\ge\gamma\), and zero
label terms contribute zero. Therefore the stated conservative
necessity \(L+1>r^3/32\) holds for \(r\ge16,t\ge2\).

Only this proved current-round lemma is needed from the formerly
unaccepted M15 auxiliary routes. No stronger old claim has been
silently imported.

## 4. Every covering construction and fixed-factor transfer

The following checks account for all 21 interfaces.

- For \(S_4=123\mid4\mid5\mid6\), the substituted chain
  \(123\mid456;\ 123\mid4\mid56;\ S_4;\ S_{23}\)
  has ratios at most \(2t,2t,t,t\). The old \(S_3\)
  is unnecessary.
- For \(S_4=1\mid234\mid5\mid6\), the actual new third
  layer \(1\mid234\mid56\) has risk
  \(R(S_4)+d_{56}\le2tU_3\). Every M18 certificate
  holds simultaneously at \(s=2t\). The resulting normalized
  constant is 64.
- For \(S_4=1\mid2\mid3\mid456\), the M16-compatible
  third layer \(1\mid23\mid456\) has risk at most
  \(tU_4+tU_5\le2tU_4\). Its fourth refinement
  \(1\mid23\mid4\mid56\) has no greater risk, so both
  the \(U_3\) and \(U_4\) budgets are valid at \(s=2t\).
  This is a genuine simultaneous transfer, with normalized
  constant 64.
- For \(S_4=1\mid2\mid345\mid6\), the substituted third
  layer \(12\mid345\mid6\) has risk at most \(2tU_3\)
  and refines the old parent. Fine choices 34 and 45
  both fit this fourth layer. Full-chain failure makes
  them expensive; \(\rho_{34}\le tU_4\), together with
  the costly-middle inequality for \(34+56\), then makes
  56 expensive. The new right-path lemma applies.
- For \(S_4=12\mid3\mid45\mid6\) and
  \(S_3=123\mid45\mid6\), replacing the fourth layer by
  \(1\mid23\mid45\mid6\) raises its risk by
  \(d_{23}-d_{12}\le tU_5\). The stated full chain has
  ratios \(2t,t,2t,t\).
- For the other two coarsenings of \(12\mid3\mid45\mid6\),
  the actual \(S_3\) refines the old parent. The fine-45
  chain is therefore valid without modification. Failure,
  the \(12\) budget, and the two relevant costly-middle
  inequalities give the three expensive right-path pairs.
- For the two shapes already retaining 23, their left-merged
  coarsenings \(123\mid45\mid6\) and \(123\mid4\mid56\)
  admit the actual ancestor \(123\mid456\), of risk at
  most \(R(S_3)+R(3456)\le2tU_2\).
  The remaining four interfaces are precisely M17, M16,
  new Cross1, and new Cross2 as labeled in the table.

Every indicated fine layer refines its actual fourth layer.
The subset-risk inequalities and all four level budgets were
checked. Neither transfer uses its old \(S_3\) as an unproved
compatible layer.

## 5. Cross1: the new conditional flat-parent rigidity

The new short Cross1 argument passes.

Under failure \(\tau>2s\), choose an interval flat-two
optimizer. A one-cell optimizer, a cut after 1, or a cut after
3 is already an at-most-two ancestor of
\(S_3=1\mid23\mid456\), producing a price-\(s\) full chain.

For a flat cut after 4 or 5, the new ancestor \(123\mid456\)
has left risk at most \(U_2\), while its right risk is at most
\(R(S_3)\le sU_3\le sU_2\). Thus it gives a price at most
\(s+1\le2s\). The only surviving interval flat cut is after
2, proving
\[
U_2=R(12\mid3456).
\]
This is a consequence of complete-chain failure, not an extra
hypothesis. No uniqueness among noncontiguous optimizers is claimed.

The actual two ancestors also yield
\[
L+1>(\log2)(r-1)U_2/U_5.
\]
Their risk differences are the displayed component gaps involving
the original atoms 2 and 3; both are paid by the cheap cross-half
pair. The capacity-three layer really is \(1\mid23\mid456\)
in these ancestor chains.

For small \(\lambda\), the triple-345 repair correctly forces
\(\rho_{345}>rsU_4\). Its third ratio is bounded by
\((1+r/(r-1))s<3s\), so it fits the test threshold.
The TOTAL-risk comparison with \(S_4\), before subtracting any
baseline, gives the exact minority relation
\(z_3>(r-1)Z_{45}\).
The genuine flat comparison gives
\(D=R(456)>(q\lambda-s)U_5\), and for \(s\le r/4\)
this is greater than \(q\lambda U_5/2>2U_5\).
This also makes \(Z_{45}>0\).
The \(z_6\ge Z_{45}\) alternative would force \(D\le2U_5\),
so the anchor has \(Z_{456}<2Z_{45}\), including \(z_6=0\).
Its lower bound \(R(3456)/U_5>q^2\lambda/8\) is valid.
Using the conditionally proved flat equality removes the
otherwise unjustified division by \(s\), and the cubic bound
follows.

The large-\(\lambda\) middle branch and the expensive-fine
branch also pass. In the latter, the additional matching
four-cell refinement makes 34 expensive, after which the
right-half anchor at 45 gives the displayed quadratic coarse
benchmark. This uses the old actual parent, not an unproved
budget for \(R(2345)\) or \(R(345)\) from the current \(S_3\).

For \(s>r/4\), the accepted general bound
\(\tau\le4\sqrt{L+1}\) gives
\(L+1>r^4/256\), stronger than the necessary cubic bound.
The endpoint and tie extension is by finite-objective
continuity at positive denominators. The finite inversion
gives exactly the stated \(\tau\le16s(1+L)^{1/3}\).

## 6. Cross2 interface

Provenance: cross_two.md was drafted in parallel by this
reviewing agent. This bounded review is independent of the
authors of Cross1, coverage, and the integrated main manuscript;
the discussion of Cross2 here is an author self-check and
interface check, not an independent second review of its proof.
The main agent separately checked Cross2 line by line and
restated it in THEORY.md, including every complete chain,
the \(U_3/U_5\) obstruction, all three budget branches,
\(Z\le2B_3\), and the cheap-23 anchor, with no gap found.

The changed-third-layer chain
\[
123\mid456;\quad123\mid4\mid56;\quad
1\mid23\mid4\mid56;\quad S_{23}
\]
gives its \(U_3/U_5\) coarse entropy obstruction. The matching
repair then either gives a quadratic \(U_3/U_5\) directly
or forces large \(R(34)\). The cross-half anchor inside 234
is paid by the actual 23 entropy budget; the parent 234
is never treated as a same-half group.
The cases \(z_4=0\), positive anchor mass, and \(U_5>0\)
were explicitly checked.

The result is uniform in \(s\ge2\), with
\(\tau\le16s(1+L)^{1/3}\), so at \(s=t=2T\) its normalized
constant is 32. It supplies exactly the second residual in
the coverage table.

## 7. Boundary extension and final class constant

A finite cross-half certificate forces \(U_5>0\), so all
normalized minima are continuous under fixed-mass perturbations
of the posteriors. Equal or endpoint means cause no hidden
division in the new path lemma or either crossing proof.

For M14, the strictly ordered approximation with
\(y=(.1,.2,.6,.7,.8,.9)\) preserves strict cross-half
ordering. The enlarged certificate
\(s_\varepsilon=(1+\delta)2T_\varepsilon\), for fixed
\(\delta>0\), has positive limiting slack for every matching,
fine, and \(C_4\) budget. Letting the posterior perturbation
vanish and then \(\delta\downarrow0\) preserves the original
normalized constant 64. The proof does not assume that
equality-constrained certificates survive without slack.

M9's selected interval pair and the scalar interval flat
optimizer can likewise be extended, if needed, to endpoints
and ties using a strict perturbation in the fixed original
index order, continuity of positive flat denominators and
adjacent prices, and a subsequence constant among the finitely
many interval hierarchies or cuts. The limiting adjacent
budget remains \(2T\); no extra factor or reordering of the
given matching is required.

The largest normalized constant among all verified interfaces
is 64. Thus the complete covering argument, including both
new crossings, certifies
\[
\boxed{\tau/T\le64(1+L)^{1/3}}
\]
for exactly the left-matching, cheap-cross-half class.
The accepted M15 lower family belongs to this larger class,
so its accepted all-small-\(\gamma\) lower interface gives
the stated class order \(\Theta(L^{1/3})\).
That lower family was not recalculated here.

No conclusion is obtained for the right parent, nonmatching
third layers, same-half fine pairs, or general \(G_6\).

## 8. Main-manuscript integration record

The completed THEORY.md was then read once in full. Its
integrated statements agree with the checked proof notes.
No mathematical blocking discrepancy or missing hypothesis
was found.

- Section 1 defines precisely the whole left-matching class:
  the matching and cheap cross-half certificates are actual,
  while the independent middle witness has no prescribed
  shape. The normalized minima retain all noncontiguous
  at-most outputs.
- Section 2 states the old inputs at the correct uniform
  thresholds. The only fixed-factor transfers later used
  are \(s=2t\), and neither one redefines the actual \(T\).
- Section 3's right-path constants and original-mass
  amplification agree with the independently checked
  current-round lemma.
- Section 4 faithfully retains Cross1's conditional
  flat-two rigidity and uses its derived equality only
  after complete-chain failure. The small-\(\lambda\)
  TOTAL comparison, all label-mass zero cases, the
  \(s\le r/4\) split, the general-bound complement, and
  the fine-case parent passage remain valid.
- Section 5 uses the changed third layer for Cross2.
  It does not assert that the changed coarse ancestor
  coarsens the original \(S_3\), and its entropy
  obstruction has the correct \(U_3/U_5\) scale.
  The cross-half anchor is charged to the actual 23
  entropy budget, not to a fictitious same-half parent.
- Section 6 lists and proves all 21 interval interfaces.
  The table agrees with the preceding constructions;
  the largest cost is \(32t=64T\), from the two
  fixed-factor transfers or the affordable-middle input.
- Section 7 now explicitly gives the fixed-index
  perturbation and finite interval-chain subsequence
  argument for M9 at endpoints and ties. It separately
  retains the necessary positive slack for M14.
  The accepted M15 family is used only to supply the
  broader class's lower bound, without recalculation.

The displayed \(\Theta(L^{1/3})\) statement is therefore
justified for exactly class (2) in the main manuscript.
Neither crossing alone is assigned a new matching lower
bound, and no right-parent, nonmatching, same-half-fine,
or general-\(G_6\) extension is asserted.

**Final review outcome:** the full M19 LEFT matching class
upper bound
\[
\tau/T\le64(1+L)^{1/3}
\]
and its class-specific order conclusion pass the bounded
independent integration check. No correction was required.
Numerical execution, old-source reruns, and writes outside
the current round are zero.

