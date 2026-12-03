# M25 bounded independent key review

**Disposition: accepted after one statement-level dependency correction.**
The integrated proof establishes
\[
 \tau\le16s\ell^{1/3},\qquad
 \tau/T\le32[1+\log(1/\gamma)]^{1/3}
 \quad\text{at }s=2T
\]
for the actual crossing-triple configuration, with no midpoint
restriction. No mathematical blocker remains.

This is the round's one formal bounded independent key check.
Its scope is THEORY.md and triple_transfer.md Sections 1--6.
The M22 and M23 inputs are checked only for their actual call
conditions; their old proofs were not reopened. I read the
original M8 upper-bound statement, not its proof.

I authored flat_transfers.md, so it is not independently reviewed
here. alternative_product.md is neither a main dependency nor
part of this formal review. Scientific numerical executions: zero.

## 1. The statement-level correction and its resolution

The initial integration referred to an older upper-half finite
obstruction constant. The new proof itself never uses \(x_3<1/2\):
its only posterior half condition is \(x_4>1/2\), needed for
the true right-half tail456 in the accepted entropy estimate.

The coordinator therefore broadened the new finite implication
to
\[
 r\ge16,\quad\lambda>r,\quad x_4>1/2,\quad\tau>rs
 \quad\Longrightarrow\quad\ell>r^3/128.
\]
This removes the separate older \(x_3\ge1/2\) constant dependency.

I verified the updated implication in both current sources and
the corresponding integration in THEORY.md Sections 6--7.
The final proof now uses exactly three covering domains:
\(\lambda\le r\), \(x_4\le1/2\), and
\(\lambda>r,\ x_4>1/2\).
The final constant \(16s\) is unchanged.
This was a single interface correction within the present review,
not an additional research or review round.

## 2. The global M8 bound is called at its proper scope

The original statement gives
\[
 \tau\le\frac{1+\sqrt{L+1}}{\log2}.
\]
With \(\ell=L+1\ge1\), \(1+\sqrt\ell\le2\sqrt\ell\) and
\(\log2\ge1/2\), this implies the used bound
\[
                              \tau\le4\sqrt\ell.
\]
The original strict-interior statement extends to tied and
endpoint posteriors by the accepted finite-partition continuity
argument with fixed original masses. Because \(v>0\), every
normalized denominator stays positive locally. The global bound
does not require the current special certificates to hold on
the perturbing sources.

Thus \(s>r/2\) and \(\tau>rs\) genuinely imply
\[
 \ell>\frac{r^2s^2}{16}>
       \frac{r^4}{64}\ge\frac{r^3}{4}>r^3/128.
\]
The remaining proof may safely assume
\(s\le r/2<\lambda/2\). No source-dependent threshold is
silently absorbed into a constant.

## 3. Large raw \(W=R(56)\): the flat candidate and product directions

For \(W>qsU_4\), the exact-four partition
\(1|23|45|6\) is a true competitor for unrestricted \(U_4\).
Its TOTAL risk is exactly \(\rho_{23}+d_{45}\), so
\[
 d_{45}\ge U_4-\rho_{23}\ge(\lambda-s)v>\lambda v/2.
\]
The proof correctly uses this as a lower bound on
\(R(45)\ge d_{45}\). It does not assign this candidate
an actual low \(sU_4\) witness budget.

For original ordered atoms456, the accepted product is
\[
 R(45)W\le(H_4+H_5+H_6)D\le vD.
\]
Both factors on its left have proved lower bounds.
Consequently
\[
 D>\frac{qs\lambda^2v}{2},
 \qquad p>\frac{q\lambda^2}{2}.
\]
The second implication uses only \(D\le G\le sU_2\).

The actual group obstruction retains its \(U_4\) denominator:
\[
 \ell>c_0q\,p/\lambda
      >c_0q^2\lambda/2>c_0q^2r/2>r^3/128.
\]
The extra factor \(\lambda\) is canceled exactly where it is
available. The small-\(\lambda\) parent bound is not used here.

The branch split is on raw \(W\), not \(d_{56}\). The large
branch uses raw \(W\) in the product; it never infers a large
gap from a large raw cell risk.

## 4. Small \(W\): both fourth-layer budgets are \(rsU_4\)

Assume \(W\le qsU_4\). The main text explicitly does not
claim \(W\le sU_4\).

First, the actual coarse ancestor \(1|23456\), attached to
\(S_3,S_4,S_{23}\), yields
\(\ell Z_2>qsU_2\).
If \(B=R(123)>qsU_2\), then
\(J(12,3)>(r-2)sU_2\), because
\(R(12)+H_3\le sU_3\le sU_2\).
Cheap23 pays \(F(Z_2,Y_3)\), giving the valid coarse-scale
obstruction
\[
 \ell>c_0(r-2)p>c_0(r-2)^3.
\]

Otherwise \(B\le qsU_2\), and the new full chain is
\[
 123|456\to1|23|456\to1|23|4|56\to S_{23}.
\]
The new fourth risk is exactly
\[
 \rho_{23}+d_{56}\le sv+W
                    \le sv+qsU_4\le rsU_4.
\]
The coarse risk is at most \(B+D\le rsU_2\).
If \(D\le qsU_3\), the third risk is at most
\(\rho_{23}+D\le rsU_3\), and the fine price is at most \(s\).
Therefore failure forces \(D>qsU_3\).
All four output layers are nested; the original triple234
fourth layer is not used under the new third layer.

Second, the matching chain
\[
 P_2\to P_3\to1|2|34|56\to S_{34}
\]
has fourth risk
\[
 \rho_{34}+d_{56}\le sU_4+W\le rsU_4.
\]
Here \(\rho_{34}\le sU_4\) is genuinely supplied by the
original triple234 fourth witness. The two coarser prices
are at most \(s\). Thus fine34 must fail:
\[
 \rho_{34}>rsv,\qquad
 R(34)\ge\rho_{34}-v>rsv-v\ge qsv.
\]
This retains the outside intrinsic entropy baseline.
Since \(R(34)\le sU_3\), it also gives \(u>q\).

Both new fourth layers fit the failure threshold \(rsU_4\).
Neither has been promoted to a fixed \(sU_4\) certificate.

## 5. The M23 invocation is its finite entropy estimate

The call to M23 uses only the following risk hypotheses:
\[
\begin{gathered}
 x_4>1/2,\quad D>qsU_3,\quad R(34)>qsv,\quad H_0\le v,\\
 R(34),R(56)\le sU_3,\quad G\le sU_2,\quad r\ge16,\ s\ge2.
\end{gathered}
\]
Every item follows from the current certificates and the two
complete chains checked above.

This is not an invocation of the whole M23 theorem with a
fictional fixed-price fourth witness. The accepted entropy
estimate does not require such a witness. Its conclusion is
\[
 p>\frac{q^2su}{4}>
       \frac{q^3s}{4}\ge\frac{q^3}{2}.
\]

The label-mass scope is also correct. Only
\(z=Z_{456}\) receives the genuine minority bound \(z\le v/c_0\).
The estimate proves \(z\le2z_4\), \(a=Z_{3456}/z>qs/2\),
and
\[
 z\log a\le2R(34)\le2sU_3.
\]
It never assigns an intrinsic minority bound to
\(Z_{3456}\) or atom3. Its error is less than \(D/2\),
and the original parent then pays the resulting lower
bound on \(G\).

The zero-label cases remain covered:
\(z_4=0\) would make the ordered tail456 pure one-label,
contradicting \(D>0\); if \(Z_{56}=0\), use
\(z=z_4>0\) directly. No hidden denominator is introduced
by the current application.

Combining the conclusion with
\(p\le1+\ell/c_0\) gives
\[
 \ell>c_0(q^3/2-1)>r^3/128,
\]
which closes the low-\(W\) branch.

## 6. The corrected domain integration and finite constant

For \(\lambda\le r\), the accepted M22 result is exactly
\(p>(r-2)^2\lambda\). Combining it with
\(\ell>c_0q\,p/\lambda\) gives the required cubic
obstruction. The extra factor is not transferred to the
large-\(\lambda\) domain.

For \(x_4\le1/2\), all original atoms1234 are in the left
half. The actual right ancestor has the exact decomposition
\[
 R(1234|56)=R(P_3)+J(12,34)
 \le sU_2+\ell Y_{1234}\le sU_2+\ell v/c_0.
\]
It coarsens the original \(S_3,S_4,S_{23}\).
Its failure therefore yields
\[
 \ell>c_0qsp>c_0qs(r-2)^2>r^3/128.
\]
The endpoint \(x_4=1/2\) is included by the same entropy chord.
No separate older upper-half constant is required.

Together with the new \(\lambda>r,\ x_4>1/2\) implication,
these domains exhaust the ordered source class.
Every branch gives
\[
 \tau>rs,\ r\ge16\quad\Longrightarrow\quad\ell>r^3/128.
\]
Because \(\ell\ge1\), taking \(r=16\ell^{1/3}\) is allowed.
Strict failure would imply \(\ell>32\ell\).
The constants \(16s\) and \(32T\) are therefore valid.

## 7. Original model, endpoints, and exact nonclaims

The positive \(v=U_5\) keeps all risk denominators positive.
Other endpoints and tied means are covered by the accepted
continuous entropy interfaces and the explicit zero-label
handling above. All constructed cells are nonempty unions
of the six original states. Each tested chain is exact
and nested and hence admissible for the unrestricted
noncontiguous at-most objective.

The proof assumes neither actual parent is flat-optimal,
does not borrow \(R(1234)\le sU_2\), does not split a source
atom, and never promotes a fine-cell mass floor to an
ancestor. No source-dependent ratio is hidden in the
final constant.

The theorem closes this specified crossing-triple
configuration only. It imports no M15 matching lower
membership and makes no \(\Theta\) assertion for the
subclass. The affordable left class, the full left class,
and general \(G_6\) remain outside the conclusion.

No external originality or neural-network quality, scale,
or total-cost benefit is certified. No numerical work,
old-proof rerun, or additional review round was started.

