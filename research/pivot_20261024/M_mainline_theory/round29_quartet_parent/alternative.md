# M29: the large-U4/U5 cheap45 branch from two guard chains

This is a bounded analytic branch, not the round's formal independent
review. It read the current QUESTION.md, the complete M28 matching
corollary, M9 composition.md, and the relevant accepted M12 guard
statement. Only this current-round note is written. Scientific
numerical executions, scans, training and numerical runtime are zero.

The new result is a complete large-ratio failure obstruction for
cheap45. It does not require a particular bottom fourth layer, an
actual shared third/fourth endpoint, or any independent third/fourth
budget. Two different whole chains use the same entropy-guard pair:
one retains the original quartet parent, and one ends at cheap45.

## 1. Original model, actual inputs, and the finite claim

Keep six indivisible original states with masses at least
\(\gamma>0\), ordered binary posteriors (endpoints and ties are
allowed), and natural-log Shannon TOTAL risks. Every \(U_k\) is
the original source's unrestricted deterministic at-most flat
minimum, including noncontiguous cells. The full-chain objective
\(\tau\) uses these same denominators. Write
\[
 v=U_5>0,\quad u=U_3/v,\quad\lambda=U_4/v,\quad p=U_2/v,
 \quad\ell=1+\log(1/\gamma),\quad c_0=2\log2>1.
\]
Thus \(p\ge u\ge\lambda\ge1\), and the intrinsic baseline
\(H_0=\sum_iH_i\) obeys \(H_0\le v\). For a cell \(D\),
write \(d_D=R(D)-\sum_{i\in D}H_i\) and
\(\rho_D=H_0+d_D\). The exact-five partition retaining pair
\(e\) has risk \(\rho_e\) and is denoted \(S_e\).

At any common \(s\ge2\), assume only
\[
 \begin{gathered}
 P_2=1234|56,\qquad R(P_2)\le sU_2,\\
 P_3=1234|5|6,\qquad R(P_3)\le sU_3,\qquad
 \rho_{45}\le sv.
 \end{gathered}
\tag{1}
\]
No midpoint, actual bottom shape, shared middle endpoint, or matching
third budget is assumed. The new finite implication is
\[
 \boxed{r\ge16,\quad\lambda>r,\quad\tau>rs
                \quad\Longrightarrow\quad\ell>r^3/128.}
\tag{2}
\]
The range \(\lambda>r\) is part of a failure test, not a source
class defined independently of the tested threshold. In the target
argument one may set \(s=t=2T\); the original \(T\) is not
redefined. Combining (2) with the other branch's small-ratio result
can use \(r=16\ell^{1/3}\), since then the conclusion of (2)
would be \(\ell>32\ell\).

## 2. The accepted triple guard and its exact use here

[M12 THEORY, Theorem 1](../round12_normalized_upper/THEORY.md)
states that for three ordered aggregate cells of positive masses,
with input entropy \(H\) and merged entropy \(R\),
\[
                       \min\{R(12),R(23)\}\le5\sqrt{HR}.
\tag{3}
\]
It has no common-half or mass-floor premise. The indicated pairs
are the two adjacent pairs, so no noncontiguous pair is required.
Its interior proof extends to endpoints and ties by continuity of
these raw entropy risks. No normalized denominator is involved in
that extension. In particular it also covers zero input entropy.

Apply (3) to the original atoms1,2,3. Their input entropy satisfies
\(H_{123}\le H_0\le v\), and the actual quartet certificate
gives \(R(123)\le R(1234)\le sU_3\). Therefore there exists
\(e\in\{12,23\}\) with
\[
                   R(e)\le5\sqrt{svU_3},\qquad
                   \rho_e\le v+5\sqrt{svU_3}.
\tag{4}
\]
The second estimate retains the outside intrinsic baseline:
\(\rho_e=H_0+R(e)-H_e\le v+R(e)\).
The pair supplied by (4) is not claimed to be cheap at threshold
\(s\). Its actual fine price is used below.

## 3. First guard chain: the quartet forces u above a quadratic scale

Retain the original \(P_2,P_3\). If \(e=12\), take
\(V_4=12|34|5|6\); if \(e=23\), take
\(V_4=1|234|5|6\). In each case
\[
                         P_2\to P_3\to V_4\to S_e
\tag{5}
\]
is an exact nested chain of original atoms. The fourth layer refines
\(P_3\), so its TOTAL risk is at most \(sU_3\); the fifth
risk is controlled by (4). Consequently
\[
             \tau\le\max\{s,\;su/\lambda,\;1+5\sqrt{su}\}.
\tag{6}
\]
This statement needs no actual independent fourth witness.

Suppose \(r\ge16\), \(\lambda>r\), and \(\tau>rs\).
If both \(u\le r\lambda\) and
\(u\le(rs-1)^2/(25s)\), all terms in (6) would be at most
\(rs\). Hence
\[
 u>\min\left\{r\lambda,\frac{(rs-1)^2}{25s}\right\}.
\]
Since \(rs\ge32\), \(rs-1\ge rs/2\), and \(s\ge2\),
\[
 r\lambda>r^2,\qquad
 \frac{(rs-1)^2}{25s}\ge\frac{r^2s}{100}\ge\frac{r^2}{50}.
\]
Thus the actual full-chain failure gives the useful new necessity
\[
                               \boxed{u>r^2/50.}
\tag{7}
\]
This avoids trying to obtain the same fact from raw flat-four
lower bounds, which would leave an uncontrolled factor of \(s\).

## 4. Second guard chain: a paid cheap45 middle with two coarse ancestors

Let
\[
 A_3=123|45|6,
 \qquad
 W_4=\begin{cases}
       12|3|45|6,&e=12,\\
       1|23|45|6,&e=23.
      \end{cases}
\]
Both possible \(W_4\) refine \(A_3\), and \(S_{45}\)
refines \(W_4\). Their actual budgets are
\[
 \begin{split}
 R(A_3)&\le sU_3+sv\le2sU_3,\\
 R(W_4)&=\rho_{45}+d_e
              \le sv+5\sqrt{svU_3}.
 \end{split}
\tag{8}
\]
For the first inequality, either use
\(R(123)\le sU_3\) and \(R(45)+H_6\le\rho_{45}\le sv\),
or the sharper identity comparison
\(R(A_3)\le R(P_3)+d_{45}\). Thus atom6's intrinsic entropy
has not been dropped. The second inequality uses (4) and
\(d_e\le R(e)\).

There are two cases. If the upper bound for the fourth risk in (8)
exceeds \(rsU_4\), then
\[
 1+5\sqrt{u/s}>r\lambda,
 \qquad
 u>\frac{s(r\lambda-1)^2}{25}
      \ge\frac{sr^2\lambda^2}{100}>\frac{r^4}{50}.
\tag{9}
\]
Here \(r\lambda>r^2\ge256\) justifies
\(r\lambda-1\ge r\lambda/2\). The accepted true-flat-two
bound \(p\le1+\ell/c_0\), together with \(p\ge u\), gives
\[
 \ell\ge c_0(p-1)>r^4/50-1>r^3/128\qquad(r\ge16).
\tag{10}
\]
The last relaxed comparison follows, for example, from
\(r/50-1/r^3\ge16/50-1/4096>1/128\).
This branch already proves the required obstruction; no actually
unaffordable chain is used to infer a coarse failure.

Otherwise the actual \(W_4\) is paid at \(rsU_4\). Each of
the following is a complete exact nested chain:
\[
 \begin{split}
 123|456&\to A_3\to W_4\to S_{45},\\
 12345|6&\to A_3\to W_4\to S_{45}.
 \end{split}
\tag{11}
\]
Their third, fourth and fifth prices are at most \(2s,rs,s\),
respectively, so \(r\ge16\) and strict full-chain failure
force both coarse risks above \(rsU_2\). Write \(q=r-1\).
The exact differences from the actual original parent are
\[
 \begin{split}
 R(123|456)-R(P_2)
      &=J(4,56)-J(123,4)\le\ell Z_4,\\
 R(12345|6)-R(P_2)
      &=J(1234,5)-d_{56}\le\ell Y_5.
 \end{split}
\tag{12}
\]
These use only the accepted directional entropy inequalities and
ordered means. No \(R(3456)\) budget or matching third budget
is borrowed. The two coarse failures yield
\[
                       \ell Z_4,\ell Y_5>qsU_2.
\]
The actual cheap pair45 pays both coordinates:
\[
 sv\ge R(45)\ge F(Z_4,Y_5)\ge c_0\min(Z_4,Y_5).
\]
Consequently
\[
                    \ell>c_0q p\ge c_0q u
                       >r^3/100>r^3/128,
\tag{13}
\]
where (7), \(q\ge r/2\), and \(c_0>1\) were used.
Equations (10) and (13) prove (2).

## 5. A separate independent-middle reduction, and why it was insufficient

The initial alternative route examined the actual interval third
layer of the independent M9 3/4 pair. If that third layer contains
56 in any cell, it supplies \(R(56)\le sU_3\). Since the
original quartet pays \(R(12)+R(34)\le R(1234)\le sU_3\),
the matching third has risk at most \(2sU_3\). For
\(s\ge2T\), the accepted matching corollary at threshold
\(2s\) then gives \(\tau\le128s\ell^{1/3}\).

If \(R(56)>sU_3\), such a low interval third cannot contain
56, and its only possibilities are
\[
 1234|5|6,\quad1|2345|6,\quad12|345|6,\quad123|45|6.
\]
For cheap45, the last three contain the desired fine pair. The
interval pair-insertion construction has no double-pair collision
for45 in these shapes. It can therefore pay a compatible fourth
at an extra \(d_{45}\), but does not pay a coarse ancestor.
This is a valid reduction, not itself a target proof.

A second exploratory route used true flat-four lower bounds on
pairs disjoint from cheap45. It only gave estimates such as
\(R(12),R(23)\ge(\lambda-s)v\). After the actual quartet
budget \(R(1234)\le sU_3\), the resulting middle-ratio estimate
retained an unwanted factor of \(s\). That route did not close
the large-ratio branch and was not used in the proof above.
The two explicit guard chains replace it with the threshold-scaled
necessity (7) and a separately paid coarse test.

## 6. Endpoints, scope and costs

All cells are nonempty original-atom unions. Each full output
chain is exact and nested, so it is an admissible candidate for
the unrestricted noncontiguous at-most objective. The original
\(U_k\) remain positive because \(v>0\). The proof divides
only by positive \(s,U_k,v\); it does not divide by a label mass.
Both entropy-guard and directional inequalities extend to ties
and endpoints as stated above. No particular actual independent
witness is assumed in the new large-ratio theorem.

This note proves only the stated large-ratio cheap45 implication
and the separately delimited middle reduction. Other bottom cases
are the responsibility of the other branches. It supplies no
counterexample, matching lower bound, Theta statement, general-G6
closure, external-originality certificate or neural training claim.
No scientific computation, numerical search, training, installation,
paid operation, upload, old-file edit, control change, user-chat
creation or user-chat message occurred. No formal independent
review was performed by this author.
