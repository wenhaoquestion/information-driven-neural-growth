# M26 bounded independent key review

**Disposition: accepted. No mathematical blocker or substantive
correction was found in the reviewed main proof.**

The four original certificates alone, at any common actual
threshold \(s\ge2\), imply
\[
 \tau\le64s[1+\log(1/\gamma)]^{1/3}.
\]
At the target \(s=2T\), the normalized constant is 128.
No independent third/fourth witness and no midpoint hypothesis
are needed by the final theorem.

This is the round's one designated formal bounded independent
key review. I checked THEORY.md, matching_shapes.md and
affordable_amplification.md. I did not author their new main
tail split or left-half amplification proof. I authored the
separate nonmatching_transfer.md, so that auxiliary note is
explicitly excluded from this independent review. It is not
a dependency of the main theorem.

Accepted old inputs were checked at their actual call conditions;
no accepted old proof was rerun. I read the original M8 theorem
statement and the finite M23 tail interface, including its
already accepted parameter and zero-label scope. Scientific
numerical executions, runtime, training, and scans are zero.

## 1. The strengthening to four certificates is supported

The main proof uses only the actual left parent and matching
third layer, cheap23, and an affordable matching fourth
refinement. Its new third/fourth layers are constructed and
paid explicitly. No independent low-price S3/S4 pair is used,
either explicitly or inside a whole fixed-witness theorem call.
Consequently the general-\(s\) strengthening is legitimate.
The target substitution \(s=2T\) does not require or redefine
an auxiliary adjacent benchmark.

All three matching fourth refinements are retained. A minimizing
affordable fourth layer exists among these three finite choices;
ties permit any choice. Every one retains at least one of the
internal pairs34 and56. No costly-branch exclusion enters this
argument.

## 2. Matching insertion and the two distinct ratio necessities

For an original matching pair \(e\), keeping it in a matching
fourth refinement costs at most
\(C_4(P_3)+d_e\le2sU_4+d_e\). The exact chain
\(P_2\to P_3\to Q_4^{(e)}\to S_e\) is nested. If
\(\rho_e\le(r-2)sv\), all four prices fit \(rs\).
Thus strict failure simultaneously forces
\[
 \rho_{12},\rho_{34},\rho_{56}>(r-2)sv.
\]
The TOTAL baseline is correctly preserved both here and in
the identity
\[
 \rho_i+\rho_j=R(Q_4)+H_0\le2sU_4+v.
\]
It follows that
\[
 \lambda>r-2-1/(2s)>3r/4
 \qquad(r\ge64,\ s\ge2).
\]

The separate M22 internal-pair invocation uses the actual
common threshold \(b=2s\) and failure parameter \(R=r/2\).
The original parent and matching third budgets fit \(b\),
the retained internal pair has \(\rho_e\le bU_4\), and
\(R\ge32\). Therefore
\[
 p>(r/2-2)^2\ge r^2/16
\]
is valid. It remains a coarse-ratio conclusion throughout.
It is never treated as a quadratic bound for \(u\) or
\(\lambda\).

The raw pair conversion also keeps its baseline:
\[
 R(34)\ge\rho_{34}-v>[(r-2)s-1]v>asv,
 \qquad a=r/4,
\]
so the actual matching-third budget gives only \(u>a\)
at this step, exactly as stated.

## 3. The large-s and large-W exits

M8's original statement is
\(\tau\le(1+\sqrt\ell)/\log2\). For \(\ell\ge1\),
this is at most \(4\sqrt\ell\). Its fixed-mass
finite-partition continuity extension applies at ties and
endpoints when \(v>0\). The special M26 certificates are
not required on the perturbing sources, because this M8
bound is global. Strict failure with \(s>r/4\) therefore
gives the stated cubic obstruction.

In the remaining \(s\le r/4\) range, the true unrestricted
flat-four competitor \(1|23|45|6\) has exact risk
\(\rho_{23}+d_{45}\). Hence
\[
 R(45)\ge d_{45}\ge(\lambda-s)v>rv/2.
\]
If raw \(W=R(56)>asU_4\), the accepted original456
product reads
\[
 R(45)W\le(H_4+H_5+H_6)D\le vD.
\]
Both left factors have actual lower bounds, so the direction
is valid. It yields
\[
 D>3r^3sv/32,\qquad p>3r^3/32
\]
using only \(D\le G\le sU_2\). The true flat2 upper
bound \(p\le1+\ell/c_0\) completes this exit. No large
merge gap is inferred merely from a large raw W.

## 4. The small-W fourth layer is paid at the test price

For \(W\le asU_4\), the constructed exact fourth layer
\(Q_4^*=1|23|4|56\) has risk
\[
 \rho_{23}+d_{56}\le sv+W\le(a+1)sU_4<rsU_4.
\]
The proof never promotes this to an actual \(sU_4\)
witness. This distinction is maintained in all subsequent
chains and in the finite tail estimate call.

For the left-half branch, the chain
\[
 123|456\to123|4|56\to Q_4^*\to S_{23}
\]
is nested. If \(B\le asU_3\), its coarse risk is at most
\((a+1)sU_2\), using \(D\le sU_2\). Its third risk is
at most \(B+R(P_3)\le(a+1)sU_3\); specifically,
\(H_4+R(56)\le R(P_3)\). The fourth and fifth risks
are already paid. Therefore failure forces
\[
 B>asU_3,\qquad \ell Y_3>(a-1)sU_3.
\]
This is the correct new third-level statement, not an
unsupported upgrade of the old split56 interface.

## 5. Left-half depletion and its endpoints

When \(x_4\le1/2\), the preceding strict inequality
forces \(Y_3>0\). The monotonicity of \(h(x)/x\) then
applies without a zero denominator and yields
\[
 R(34)\le(1+Y_4/Y_3)H_3\le(1+Y_4/Y_3)v.
\]
Only atom4 receives the genuine left-half chord
\(c_0Y_4\le H_4\le v\). Combining it with
\(R(34)>asv\) gives
\[
 Y_3<v/[c_0(as-1)].
\]
Together with \(u>a\), this proves
\[
 \ell>c_0(a-1)s(as-1)u>r^3/64>r^3/256.
\]
The endpoint \(x_4=1/2\) is included. If \(x_3=0\),
the earlier forced positivity already rules out failure;
positive tied posteriors preserve the same monotonicity
inequality. No right-half assumption is applied to atom3.

## 6. Right-tail small-D coarse alternative

If \(D\le asU_3\), the constructed third layer
\(1|23|456\) has risk at most \(sv+D\le(a+1)sU_3\).
Thus, if also \(B\le asU_2\), the whole chain
\[
 123|456\to1|23|456\to Q_4^*\to S_{23}
\]
has all four prices below the test threshold. Failure
therefore gives \(B>asU_2\), and the actual matching
budget \(R(12)+H_3\le sU_3\le sU_2\) yields
\(\ell Y_3>(a-1)sU_2\).

The other whole chain, with coarse layer \(1|23456\)
and the same three finer layers, has all its finer prices
paid. Its coarse failure gives
\(\ell Z_2>(r-1)sU_2\) by comparison with the actual
left parent. Cheap23 therefore implies
\[
 \ell>c_0(a-1)p>c_0r^3/128>r^3/256.
\]
Both simultaneous consequences come from individually
legal complete chains; layers from different candidates
are not assembled into a nonexistent cheap chain.

## 7. Right-tail large-D finite entropy estimate

In the remaining branch \(x_4>1/2\), \(D>asU_3\),
all hypotheses of the accepted M23 finite entropy estimate
are supplied as actual risks:
\[
 H_0\le v,\quad R(34)>asv,\quad
 R(34),R(56)\le sU_3,\quad G\le sU_2.
\]
Its parameter is \(q=a\), with
\(r_{\rm tail}=a+1\ge17\); the common threshold remains
\(s\). No whole M23 fixed-witness theorem is invoked.

The zero-label details are correct. If \(z_4=0\),
ordering makes tail456 pure one-label and contradicts
\(D>0\). If \(Z_{56}=0\), use \(z=Z_{456}=z_4>0\)
directly. Otherwise the entropy-per-zero-label estimate
and \(D>aW\) give \(z_4>(a-1)Z_{56}\). Hence always
\(z_4\le z\le2z_4\). The raw34 bound supplies
\(z_3>(as-1)z_4\), so \(A=Z_{3456}/z>as/2\).

Only the actual right-half tail receives the bound
\(z\le v/c_0\). Since \(Y_4\ge z_4\), the actual
34 risk pays
\[
 z\log A\le2R(34)\le2sU_3.
\]
The full error is at most \(v/c_0+2sU_3<D/2\), using
\(a\ge16\), \(s\ge2\) and \(v\le U_3\).
The accepted anchor thus gives
\[
 p>a^2su/4>a^3s/4\ge r^3/128.
\]
Finally \(\ell\ge c_0(p-1)>r^3/256\) for \(r\ge64\).
Neither \(Z_3\) nor \(Z_{3456}\) is assigned a false
intrinsic minority-entropy bound.

## 8. Finite conclusion and exact nonclaims

Large s, large W, and the two posterior halves in the small-W
branch exhaust the four-certificate class. Every branch gives
\[
 \tau>rs,\quad r\ge64\quad\Longrightarrow\quad
 \ell>r^3/256.
\]
The choice \(r=64\ell^{1/3}\) is admissible and would
make strict failure imply \(\ell>1024\ell\). This verifies
the displayed 64s bound and its normalized 128T constant.

All constructed cells are nonempty original-state unions and
all output chains are exact and nested, hence valid for the
unrestricted noncontiguous at-most objective. The original
mass floor is not promoted to an ancestor entropy budget.
No actual witness is assumed flat-optimal, no right-parent
budget is borrowed, and no source-dependent multiplier is
hidden inside a fixed theorem constant.

The theorem completes the specified affordable upper-bound
question. It does not establish matching lower-family
membership, a Theta claim for this class, the separately
reserved whole-left-class integration, or general G6 closure.
It makes no external-originality or actual neural quality,
scale, or total-cost claim. No second review or further
research task was initiated.
