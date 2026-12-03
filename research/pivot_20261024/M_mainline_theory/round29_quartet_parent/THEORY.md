# M29: the end-quartet third layer has a cubic-root upper bound

## 1. Model and main theorem

There are six indivisible original states of masses
\(m_i\ge\gamma>0\), summing to one, and ordered binary
posteriors \(0\le x_1\le\cdots\le x_6\le1\). All entropies
use natural logarithms. For an original union \(D\), write
\[
 R(D)=M_Dh(x_D),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
 \quad d_D=R(D)-\sum_{i\in D}H_i,\quad\rho_D=H_0+d_D.
\]
For a pair \(e\), the exact-five partition retaining only that
pair is \(S_e\), with risk \(\rho_e\). Every \(U_k\) is the
original source's true deterministic at-most \(k\)-cell TOTAL
minimum, including noncontiguous cells. Let
\[
 v=U_5>0,\quad\ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \qquad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Thus \(p\ge u\ge\lambda\ge1\), and \(H_0\le v\).
For a partition, \(R(P)=\sum_{D\in P}R(D)\); for disjoint
cells, \(J(A,B)=R(A\cup B)-R(A)-R(B)\ge0\).
The full price \(\tau\) minimizes the largest original risk
ratio over one complete nested at-most 2/3/4/5 chain. Retain
the same-source benchmark
\[
 T=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T.
\]

**Target theorem.** If the actual nested certificates satisfy
\[
 P_2=1234|56,\qquad R(P_2)\le tU_2,
 \qquad P_3=1234|5|6,\qquad R(P_3)\le tU_3,
\tag{1}
\]
then, without any midpoint or additional witness-shape condition,
\[
                 \boxed{\tau/T\le32\ell^{1/3}.}
\tag{2}
\]
No cheap pair or cheap fourth refinement of the original \(P_3\)
is assumed. In particular, the argument never assumes
\(R(56)\le tU_3\) or \(R(3456)\le tU_2\).

We prove the following explicit common-threshold version. Let
\(s\ge2\), assume (1) with \(s\) in place of \(t\), and
also assume an actual exact interval bottom edge
\[
 Q_5\text{ refines }Q_4,\qquad
 R(Q_4)\le sU_4,\qquad R(Q_5)\le sv.
\tag{3}
\]
Then
\[
                         \tau\le16s\ell^{1/3}.
\tag{4}
\]
At a general \(s\), (3) is an additional hypothesis, not a
consequence of the original two certificates. At \(s=t=2T\),
M9 supplies it, proving (2). No independent 3/4 edge is needed
by the final argument.

## 2. Accepted inputs and the actual finite reduction

We use the accepted M20 ordered three-aggregate product, M21
directional increments and true-flat-two bound, and M12's
three-atom entropy guard:
\[
\begin{gathered}
 R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC),\\
 J(A,B)\le\ell\min(Z_A,Y_B)\quad(x_A\le x_B),
 \qquad p\le1+\ell/c_0,\\
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b
                         \ge c_0\min(a,b),\\
 \min\{R(12),R(23)\}
       \le5\sqrt{(H_1+H_2+H_3)R(123)}.
\end{gathered}
\tag{5}
\]
Here \(Y_D=\sum_{i\in D}m_ix_i\) and
\(Z_D=\sum_{i\in D}m_i(1-x_i)\). For disjoint subsets
\(A,B\) of a cell \(D\), coordinate monotonicity gives
\(R(D)\ge F(Z_A,Y_B)\). Every group in the directional
bound has mass at least the original \(\gamma\). The guard
uses merged TOTAL pair risks and does not require a common
posterior half; its original statement explicitly selects12 or23.
These are accepted tools, not new M29 results.

Their source statements are [M20's product](../round20_right_matching_class/product_bridge.md),
[M21, Section 2](../round21_right_same_half/THEORY.md), and
[M12, Theorem 1](../round12_normalized_upper/THEORY.md).
The adjacent-edge and containment inputs are
[M9, Theorems 2--3](../round9_adjacent_composition/THEORY.md).

M9 Theorem 2 applies to each \(k=2,3,4\). Its \(k=4\)
case gives an exact interval bottom pair of price at most
\(2\tau_{45}\le t\). For endpoints and ties, keep masses
fixed and approximate the posteriors by strictly ordered interior
ones. Because \(v>0\), all finite partition risks, true flat
minima, and normalized adjacent minima are continuous locally.
A constant subsequence from the finite set of exact interval
4/5 pairs gives (3) in the limit. The special certificates (1)
need not hold on the perturbing sources.

The following reduction was already supplied in QUESTION, using
M9's whole-cell exchange. If \(Q_4\) refines \(P_2\),
at least two whole \(Q_4\)-cells lie inside1234. Merge them,
retain \(P_2,Q_4,Q_5\), and obtain a third risk at most
\(s(U_3+U_4)\); thus \(\tau\le2s\).
If \(Q_4=1|2|3|456\), the two successive merges1/2 and
12/3 give \(\tau\le3s\). These are existing direct exits.

Of the ten exact interval fourth shapes, those crossing4|5 and
not covered by those exits are precisely
\[
 B=1|2|345|6,\qquad E=12|3|45|6,\qquad F=1|23|45|6.
\tag{6}
\]
An exact-five refinement respectively retains34 or45,12 or45,
and23 or45. All six remaining cases retain both actual budgets
in (3). The reduction is only an entry point; Sections 3--6
provide the new quantitative closure.

## 3. New quartet-refinement tests and the three internal fine pairs

Suppose \(\tau>rs\) for \(r\ge16\), and put \(q=r-1\).
The original third \(P_3\) admits the exact fourth refinements
\[
 D_{123}=123|4|5|6,\qquad D_{234}=1|234|5|6,\qquad
 D_M=12|34|5|6.
\tag{7}
\]
For an internal pair \(e\), test the complete chains beginning
with the unchanged \(P_2,P_3\) and ending at \(S_e\):
\[
\begin{array}{c|c|c|c}
e&\text{tested fourths}&\text{forced raw risks}
                         &\text{product aggregates}\\\hline
12&D_{123},D_M&R(123),R(34)&12,3,4\\
23&D_{123},D_{234}&R(123),R(234)&1,23,4\\
34&D_M,D_{234}&R(12),R(234)&1,2,34.
\end{array}
\tag{8}
\]
Assume for this test that
\[
                      \rho_e\le sU_4,\qquad\rho_e\le rsv.
\tag{9}
\]
Every listed chain is exact and nested, and its second, third
and fifth prices are already at most \(rs\). Failure therefore
forces its fourth risk above \(rsU_4\). A triple fourth
has risk \(\rho_{123}\) or \(\rho_{234}\); subtracting
outside intrinsic entropy at most \(v\le sU_4\) shows its
raw risk exceeds \(qsU_4\). For \(D_M\), subtract the
retained pair's \(\rho_e\le sU_4\); the other pair's gap,
and hence raw risk, exceeds \(qsU_4\). Thus each of the two
risks in each applicable row of (8) exceeds \(qsU_4\).

The product's merged risk is always the actual
\(R(1234)\le sU_3\). Its input is at most \(\rho_e\).
Consequently we have two different, explicitly budgeted implications:
\[
\begin{array}{ll}
 \rho_e\le sv&\Longrightarrow\quad u>q^2\lambda^2,\\
 \rho_e\le sU_4\text{ and }\lambda\le r
             &\Longrightarrow\quad u>q^2\lambda.
\end{array}
\tag{10}
\]
The second row uses \(\rho_e\le s\lambda v\le rsv\)
only as a tested fifth price. It is not a fixed-\(s\) cheap
certificate. Both products use two genuine lower factors.
The unchanged quartet third is what pays every tested third
layer; no matching-third budget for56 is required.

For the actual bottom cases \((E,S_{12})\), \((F,S_{23})\)
and \((B,S_{34})\), the first row of (10) applies. We next
construct compatible third and coarse layers for their actual
bottom edges.

For \(E\) or \(F\), set \(A_3=123|45|6\). Its risk
is at most \(R(1234)+R(Q_4)\le2sU_3\). Both
\(C_3=123|456\) and \(C_5=12345|6\) are its coarse
ancestors. The full chains \(C_j\to A_3\to Q_4\to S_e\)
have all finer prices paid. Exact comparison with the original
parent gives
\[
\begin{split}
 R(C_3)-R(P_2)&=J(4,56)-J(123,4)\le\ell Z_4,\\
 R(C_5)-R(P_2)&=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\tag{11}
\]
Thus \(\ell Z_4,\ell Y_5>qsU_2\). The actual
\(R(45)\le sU_4\) pays \(F(Z_4,Y_5)\), giving
\(\ell>c_0q p/\lambda\).

For \(B\), set \(A'_3=12|345|6\), again of risk at most
\(R(1234)+R(B)\le2sU_3\). Its coarse ancestors are
\(C_2=12|3456\) and \(C_5=12345|6\), with exact differences
\[
\begin{split}
 R(C_2)-R(P_2)&=J(34,56)-J(12,34)\le\ell Z_{34},\\
 R(C_5)-R(P_2)&=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}
\tag{12}
\]
Failure of these whole chains gives
\(\ell Z_{34},\ell Y_5>qsU_2\). The actual
\(R(345)\le sU_4\) pays \(F(Z_{34},Y_5)\), giving
the same obstruction. In all three internal-pair cases,
\[
 \ell>c_0q p/\lambda>c_0q^3\lambda>r^3/8.
\tag{13}
\]
This proves the required cubic failure bound for these cases.

## 4. Cheap45 with lambda at most r: E and F

Now suppose \(Q_5=S_{45}\), so \(\rho_{45}\le sv\),
and first assume \(\lambda\le r\). For \(Q_4=E\),
its other pair12 has \(\rho_{12}\le R(E)\le sU_4\).
For \(Q_4=F\), the corresponding statement holds for23.
These pairs have fifth test prices at most \(rs\), so the
second row of (10) gives
\[
                              u>q^2\lambda.
\tag{14}
\]

Retain the actual \(Q_4,S_{45}\) under
\(A_3=123|45|6\), whose risk is at most \(2sU_3\).
The two complete chains with coarse ancestors in (11) force
\(\ell Z_4,\ell Y_5>qsU_2\). This time the actually
cheap pair pays at the finer scale:
\[
 sv\ge R(45)\ge F(Z_4,Y_5),\qquad
                     \ell>c_0q p.
\tag{15}
\]
Together with (14), this gives
\(\ell>c_0q^3\lambda>r^3/8\). No tested internal pair
has been passed to a fixed-price theorem.

## 5. Cheap45 with lambda at most r: the triple345 bottom

Let \(Q_4=B\) and still \(\lambda\le r\).
Its refinement retaining34 has
\(\rho_{34}\le R(B)\le sU_4\le rsv\).
The original-quartet tests in row34 of (8) give more explicitly
\[
 d_{12}>qsU_4,\qquad R(234)>qsU_4,\qquad
                         u>q^2\lambda.
\tag{16}
\]
The actual bottom chains with \(A'_3=12|345|6\) and the
coarse ancestors in (12) remain valid with fine45 in place
of fine34. Their group obstruction is
\[
                           \ell>c_0q p/\lambda.
\tag{17}
\]
The smaller denominator in (17) alone is insufficient with (16),
so a further real chain or entropy increase is necessary.

If \(d_{23}\le qsU_4\), construct a new fourth layer
\(F'=1|23|45|6\). Its actual risk is
\[
 R(F')=\rho_{45}+d_{23}\le sv+qsU_4\le rsU_4.
\tag{18}
\]
It is a tested fourth layer, not an actual \(sU_4\) witness.
The third \(A_3=123|45|6\) satisfies
\(R(A_3)\le R(P_3)+d_{45}\le2sU_3\), and
\(S_{45}\) refines \(F'\). Both coarse ancestors in (11)
therefore give complete chains whose finer prices are within
\(rs\). Their failure yields the cheap45 obstruction (15).
Combining with (16) again gives \(\ell>r^3/8\).

If instead \(d_{23}>qsU_4\), both raw risks
\(R(12),R(23)\) exceed \(qsU_4\). Apply the ordered
product to the three **original atoms**1,2,3. Its input is
\(H_1+H_2+H_3\le v\), not \(sv\) or \(sU_4\).
Consequently
\[
 R(123)>q^2s^2U_4^2/v,\qquad
              u>q^2s\lambda^2,
\tag{19}
\]
where the second inequality uses the actual
\(R(123)\le R(1234)\le sU_3\).
Equation (17) now gives
\(\ell>c_0q^3s\lambda>r^3/8\).
This closes the B case without inventing a right-scale budget
for \(R(3456)\) or borrowing \(R(56)\le sU_3\).

## 6. Cheap45 with lambda greater than r: two uses of the guard pair

This new large-ratio argument needs only the actual original
\(P_2,P_3\) and \(\rho_{45}\le sv\). It does not use
the shape or budget of \(Q_4\). Assume \(\lambda>r\).

Apply the accepted guard in (5) to original atoms1,2,3.
It supplies \(e\in\{12,23\}\) with
\[
 R(e)\le5\sqrt{vR(123)}\le5v\sqrt{su},\qquad
                    \rho_e\le v(1+5\sqrt{su}).
\tag{20}
\]
Choose an exact fourth refinement of the original \(P_3\)
that contains \(e\), and append \(S_e\). Such a fourth
exists, and its risk is at most \(R(P_3)\le sU_3\).
This is one complete chain retaining \(P_2,P_3\), so
\[
                 \tau\le\max\{s,su/\lambda,1+5\sqrt{su}\}.
\tag{21}
\]
Under strict failure \(\tau>rs\), either
\(u>r\lambda>r^2\), or
\(u>(rs-1)^2/(25s)\ge r^2s/100\ge r^2/50\).
Thus in all cases
\[
                              u>r^2/50.
\tag{22}
\]

Use the same pair \(e\), disjoint from45, to form the
fourth partition \(V_4\) with pairs \(e,45\) and the
two remaining singletons. It refines \(A_3=123|45|6\),
and \(S_{45}\) refines it. Its TOTAL risk is bounded by
\[
 R(V_4)=\rho_{45}+d_e\le v(s+5\sqrt{su}),\qquad
                       R(A_3)\le2sU_3.
\tag{23}
\]

If the displayed fourth bound exceeds the test threshold,
\(s+5\sqrt{su}>rs\lambda\), then
\[
 u>\frac{s}{25}(r\lambda-1)^2
      \ge\frac{s r^2\lambda^2}{100}>r^4/50.
\tag{24}
\]
The true-flat-two inequality in (5) yields
\(\ell\ge c_0(p-1)>c_0(r^4/50-1)>r^3/128\)
for \(r\ge16\). This branch is a valid sufficient exit
even if the actual fourth risk happens to be smaller than its
upper estimate.

Otherwise \(R(V_4)\le rsU_4\). Both full chains
\[
 C_3\to A_3\to V_4\to S_{45},\qquad
 C_5\to A_3\to V_4\to S_{45}
\tag{25}
\]
have finer prices at most \((2s,rs,s)\). Their coarse
failures, the exact identities (11), and cheap45 give
\[
 \ell>c_0q p>c_0q r^2/50>r^3/100>r^3/128.
\tag{26}
\]
This proves the uniform large-ratio implication
\[
 \tau>rs,\quad r\ge16,\quad\lambda>r,\quad\rho_{45}\le sv
                     \quad\Longrightarrow\quad\ell>r^3/128.
\tag{27}
\]
The two guard chains have different fourth/fifth layers. Each is
used as its own complete chain; their layers are not spliced.

## 7. Closing the theorem, endpoints, and scope

The supplied direct branches already have \(\tau\le3s\).
Every other actual bottom pair is one of the six cases in (6).
Internal pairs give (13). For fine45, \(\lambda\le r\)
is covered by Sections 4--5, and \(\lambda>r\) by Section 6.
Thus, for every source satisfying the explicit general-\(s\)
assumptions (1),(3),
\[
                \tau>rs,\quad r\ge16
                    \quad\Longrightarrow\quad\ell>r^3/128.
\tag{28}
\]
Choose \(r=16\ell^{1/3}\ge16\). Strict failure would
give \(\ell>32\ell\), which is impossible. This proves
(4); substituting the unchanged actual \(s=t=2T\) proves (2).

All constructed cells are nonempty unions of the six original
states. All tested and output chains are exact and nested, hence
legal for the unrestricted noncontiguous at-most objective. All
normalizations use the original positive \(U_k\). Entropy
products, directional increments, and homogeneous entropy
monotonicity allow endpoints and ties. The accepted guard extends
to endpoints by continuity with masses fixed; it divides by no
label mass in its application here. The only denominators in
this proof are positive \(v,U_k,s,\lambda\). The case
\(\lambda=r\) and the equality in (18) belong to the tested
affordable side.

The M28 matching corollary was read at its actual common-threshold
scope. A genuine cheap56 transfer or a bounded \(R(56)/U_3\)
transfer remains valid, but neither is required by this proof.
The final argument also does not require a common endpoint with
the independent M9 3/4 edge. These explored routes and their
limitations are retained in the branch notes.

Detailed contributions are recorded in [internal_pairs.md](internal_pairs.md),
[cross45.md](cross45.md), and [alternative.md](alternative.md).
The supplied finite reduction and accepted entropy tools retain
their provenance; the new work is the quartet-scale product
failure test, the cheap45 triple-bottom switch, and the two
guard-chain large-ratio closure.

This establishes an upper bound for the specified end-quartet
source class only. No matching lower family, Theta statement for
this class, other nonmatching-third classes, or general-G6
closure is asserted. The older full mathematical and actual neural
quality, scale, and total-cost obligations remain open. Scientific
numerical executions, training, scans, and numerical runtime are zero.
