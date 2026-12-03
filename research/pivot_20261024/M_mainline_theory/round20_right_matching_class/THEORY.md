# M20: a cubic upper bound for the entire right matching class

P09-M20-RIGHT-MATCHING-CLASS. All logarithms are natural. This round
proves an upper bound for the right-parent class, without assigning
it a sharp order or importing the M15 lower family. The proof uses
new actual-chain failure conditions at the correct right-parent
budgets and a self-contained entropy product inequality.

## 1. Model, hypotheses, and result

There are six original masses \(m_i\ge\gamma>0\), summing to one,
and ordered binary posteriors \(0\le x_1\le\cdots\le x_6\le1\).
For a cell \(E\), write
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
 R(P)=\sum_{E\in P}R(E),\quad U_k=\min_{|P|\le k}R(P).
\]
Every flat minimum permits arbitrary noncontiguous deterministic
partitions. Let \(Q\preceq P\) mean that \(Q\) refines \(P\).
The adjacent and complete prices are
\[
\begin{split}
 \tau_{k,k+1}
 &=\min_{\substack{Q\preceq P\\|P|\le k,\ |Q|\le k+1}}
       \max\{R(P)/U_k,R(Q)/U_{k+1}\},\\
 T&=\max\{\tau_{23},\tau_{34},\tau_{45}\},\qquad t=2T,\\
 \tau&=\min_{\substack{P_5\preceq P_4\preceq P_3\preceq P_2\\|P_k|\le k}}
       \max_{k=2,3,4,5}R(P_k)/U_k.
\end{split}                                                    \tag{1}
\]
All optimizations in (1) use the same source. The independent
adjacent optimizers are not assumed to form a complete chain.
Put
\[
 J(A,B)=R(A\cup B)-R(A)-R(B),\quad d_{ij}=J(i,j),\quad
 \rho_E=H_0+R(E)-\sum_{i\in E}H_i.
\]
Thus \(\rho_{ij}\) is the total risk of the exact-five partition
\(S_{ij}\) retaining only pair \(ij\).

The right matching class is defined by the actual certificates
\[
\begin{split}
 &P_2=1234\mid56,\qquad P_3=12\mid34\mid56,
       \qquad R(P_k)\le tU_k\quad(k=2,3),\\
 &\rho_{23}\le tU_5,\qquad x_2\le1/2\le x_3.
\end{split}                                                    \tag{2}
\]
There is no prescribed shape for the independent middle witness,
no assumed flat optimality of (2), and no affordable-middle
hypothesis. Let \(L=\log(1/\gamma)\), \(\ell=L+1\).

**Theorem.** Every source in (2) satisfies
\[
 \boxed{\tau/T\le64[1+\log(1/\gamma)]^{1/3}.}                    \tag{3}
\]
The constant is convenient, not optimized. This is an upper bound:
no matching lower bound for this right class has been established.
In particular, (3) is not a \(\Theta(L^{1/3})\) assertion.

Finite certificates ensure positive denominators. Define
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b,
\]
with its continuous boundary values. For
\(A=m_2(1-x_2)>0\) and \(B=m_3x_3>0\),
\(\rho_{23}\ge R(23)\ge F(A,B)>0\).
Thus a finite threshold forces \(v:=U_5>0\), all \(U_k>0\),
and \(t\ge2\). Endpoint and repeated posteriors are otherwise
allowed. Zero-risk sources outside this class would require a
separate \(0/0\) convention; no such division occurs here.

The output may change all four layers, including its coarse parent.
Every candidate below is one compatible chain. This does not
replace the original actual right-parent hypothesis by a left one.

## 2. An ordered three-cell entropy product inequality

**Lemma 1.** For three positive-mass aggregate cells \(A,B,C\)
with ordered binary posterior means, let
\[
 H=R(A)+R(B)+R(C),\qquad R=R(A\cup B\cup C).
\]
Then
\[
 \boxed{R(A\cup B)\,R(B\cup C)\le HR.}                         \tag{4}
\]
In particular \(\min\{R(A\cup B),R(B\cup C)\}\le\sqrt{HR}\).
There is no mass floor or common-half hypothesis.

**Proof.** First, \(F\) is log-supermodular on positive arguments.
Writing \(p=a/(a+b)\), direct differentiation gives
\[
 \partial_{ab}\log F(a,b)
 =\frac{h(p)-[-\log p][-\log(1-p)]}{F(a,b)^2}\ge0.
\]
For the sign, divide the numerator comparison by the positive
product of the two logarithms:
\[
 \frac{h(p)}{[-\log p][-\log(1-p)]}
 =\frac p{-\log(1-p)}+\frac{1-p}{-\log p}
 \ge(1-p)+p=1.
\]
Here \(-\log(1-p)\le p/(1-p)\) and
\(-\log p\le(1-p)/p\). Integrating the nonnegative mixed
derivative over a rectangle gives
\[
 F(x,u)F(v,y)\le F(v,u)F(x,y)\qquad(x\ge v>0,\ y\ge u>0).
                                                                    \tag{5}
\]

Let the middle mean be \(p\in(0,1)\).
Decompose the first cell into a pure-zero component and a
mean-\(p\) component of mass \(m_Ax_A/p\); decompose the last
cell into a mean-\(p\) component of mass
\(m_C(1-x_C)/(1-p)\) and a pure-one component.
These are algebraic decompositions of label masses for this
inequality, not changes to the task's source or admissible encoders.
Merge all mean-\(p\) components with \(B\), to mass
\[
 a=m_B+m_Ax_A/p+m_C(1-x_C)/(1-p).
\]
Let the residual pure-zero and pure-one masses be \(\alpha,\beta\).
Concavity of binary entropy gives \(H'=a h(p)\le H\), and the
total zero and one masses of \(ABC\) are unchanged.

Set \(u=ap\), \(v_*=a(1-p)\), \(x=v_*+\alpha\),
\(y=u+\beta\). The canonical left pair has risk \(F(x,u)\);
it contains all label masses of the original \(AB\), plus the
mean-\(p\) component taken from \(C\). Coordinate monotonicity
of \(F\) therefore makes this risk at least \(R(AB)\).
Likewise \(F(v_*,y)\ge R(BC)\).
Equation (5) proves
\[
 R(AB)R(BC)\le F(x,u)F(v_*,y)
 \le F(v_*,u)F(x,y)=H'R\le HR.
\]
If the middle mean is zero, the first two cells are pure zero
and \(R(AB)=0\); if it is one, \(R(BC)=0\). These boundary
cases are direct. The proof also permits posterior ties. \(\square\)

The independent derivation is preserved in
[product_bridge.md](product_bridge.md). The preliminary branch notes
used the accepted weaker \(5\sqrt{HR}\) guard from M12. Lemma 1
makes the main proof self-contained at this step and improves the
intermediate constant. No sharp constant for (3) is pursued.

## 3. Right-half entropy estimates on the original mass scale

For \(i\ge3\), set \(z_i=m_i(1-x_i)\) and
\(Z_E=\sum_{i\in E}z_i\); let \(c_0=2\log2>1\).
For right-side groups,
\[
 c_0Z_E\le H_E:=\sum_{i\in E}H_i\le H_0\le v.              \tag{6}
\]
If an earlier group \(A\) is added to a later receiver \(B\),
its zero fraction increases. For \(Z_B>0\), monotonicity of
\(h(u)/u\) gives
\[
 R(A\cup B)\le(1+Z_A/Z_B)R(B).                            \tag{7}
\]
For \(E\subseteq G\) with \(Z_E>0\), put \(a=Z_G/Z_E\ge1\).
The entropy envelopes give
\[
 R(G)\ge aR(E)-Z_G(1+\log a),
 \qquad
 \frac{R(G)}v\ge a\left(\frac{R(E)}v-\frac1{c_0}\right)     \tag{8}
\]
when \(G\) is right-sided. The first bound follows from
\(R(G)\ge Z_G\log(M_G/Z_G)\),
\(R(E)\le Z_E[\log(M_E/Z_E)+1]\), and \(M_G\ge M_E\);
the second uses (6) and \(1+\log a\le a\).

The original atom mass floor also gives
\[
 R(G)\le H_G+\ell Z_G\le v+\ell v/c_0.                    \tag{9}
\]
Indeed \(Z_G\ge m_i(1-x_i)\), \(M_G\le1\), and \(m_i\ge\gamma\)
in the upper entropy envelope yield
\[
 R(G)\le \ell Z_G+
          \sum_{i\in G}z_i\log\frac1{1-x_i}\le\ell Z_G+H_G.
\]
Zero-label terms contribute zero. In later uses every divided
label mass is proved positive first.

## 4. Uniform right-parent failure lemmas

For this section use any common actual threshold \(s\ge2\) for
the original right matching \(P_2,P_3\) and cheap 23 in (2).
This does not redefine \(T\). Put
\[
 q=r-1,\qquad r\ge16,\qquad \lambda=U_4/v\ge1,\qquad
 D=R(456),\quad G=R(3456).
\]
Assume \(\tau>rs\).

### 4.1 A common complete chain forces a large right triple

Suppose a fourth partition
\[
 Q_4=1\mid23\mid45\mid6,\qquad R(Q_4)\le2sU_4            \tag{10}
\]
is available. It is available whenever the actual low fourth
layer is any of
\[
 1\mid2\mid345\mid6,\quad12\mid3\mid45\mid6,\quad
 1\mid23\mid45\mid6.
\]
For the first shape, split \(345\) into \(3,45\) and insert 23,
at cost at most \(d_{23}\); for the second, the exact change is
\(d_{23}-d_{12}\); the third needs no change.

Test the single chain
\[
 123\mid456,\quad1\mid23\mid456,\quad Q_4,\quad S_{23}.
                                                                    \tag{11}
\]
Since \(R(123)\le R(1234)\le sU_2\), if \(D\le qsU_3\)
the four prices in (11) are at most
\[
 \frac{sU_2+qsU_3}{U_2},\quad
 \frac{sv+qsU_3}{U_3},\quad2s,\quad s,
\]
all at most \(rs\). Therefore
\[
 \boxed{D>qsU_3.}                                        \tag{12}
\]
This necessary condition uses a tested new ancestor and the actual
right parent, not a left-parent entropy inequality.

### 4.2 A large 34 risk already forces a cubic mass budget

If (10) holds and \(R(34)>rv\), then
\[
 \boxed{\ell>r^3/128.}                                   \tag{13}
\]
To prove this write \(\alpha=R(34)/v>r\).
Equation (12) gives \(D>qR(56)\) and \(D>q\alpha v\),
since both pair risks are at most \(R(P_3)\le sU_3\).
We have \(z_4>0\), because \(z_4=0\) would force all of
\(x_4,x_5,x_6\) to equal one and make \(D=0\).
If \(Z_{56}>0\), (7) gives
\[
 D\le(1+z_4/Z_{56})R(56),\qquad z_4>(q-1)Z_{56}.
\]
If \(Z_{56}=0\), directly \(Z_{456}=z_4\).
Thus in either case \(0<Z_{456}\le2z_4\).
Applying (7) at receiver 4 yields
\(z_3>(\alpha-1)z_4\), so
\[
 a=Z_{3456}/Z_{456}>(\alpha-1)/2.
\]
The anchor (8) gives
\[
 G/v>\frac{\alpha-1}{2}(q\alpha-1/c_0)
       >q\alpha^2/8>r^3/16.
\]
Equation (9) implies
\(\ell>c_0(r^3/16-1)>r^3/128\), proving (13).
The bound on \(G\) is a mass-floor bound. It does not assume
that \(3456\) is a cell of the actual right parent.

### 4.3 Moving atom 5 restores the original right ancestry

Suppose an actual low third layer is either
\[
 S_3=123\mid45\mid6
 \quad\text{or}\quad
 S_3=1\mid2345\mid6,\qquad R(S_3)\le sU_3.                \tag{14}
\]
Move atom 5 from its cell into singleton 6. Removing it reduces
risk by at least \(H_5\), while joining it to 6 adds
\(H_5+d_{56}\). The resulting third layers are respectively
\[
 Q_3=123\mid4\mid56,\qquad Q_3=1\mid234\mid56.
\]
Both refine \(P_2\), and both have risk at most
\(R(S_3)+d_{56}\le2sU_3\).
The full chain
\[
 P_2,\quad Q_3,\quad1\mid23\mid4\mid56,\quad S_{23}
\]
has four prices bounded by
\[
 s,\quad2s,\quad(\rho_{23}+d_{56})/U_4,\quad s.
                                                                    \tag{15}
\]
Consequently failure forces
\[
 \boxed{d_{56}>rsU_4-\rho_{23}\ge qsU_4,\qquad U_3>qU_4.} \tag{16}
\]
This additive transfer requires no positive tail-label mass and
does not use the original fourth layer.

### 4.4 Two tested triple repairs force quadratic coarse risk

Whenever \(d_{56}>qsU_4\), the following two full chains are legal:
\[
\begin{split}
 P_2&,\quad123\mid4\mid56,\quad123\mid4\mid5\mid6,\quad S_{23},\\
 P_2&,\quad1\mid234\mid56,\quad1\mid234\mid5\mid6,\quad S_{23}.
\end{split}                                                    \tag{17}
\]
For \(E=123\) or \(234\), the third and fourth risks are
\(\rho_E+d_{56}\) and \(\rho_E\).
If \(\rho_E\le rsU_4\), then \(U_3>qU_4\) and
\(d_{56}\le sU_3\) give
\[
 R_3\le rsU_4+sU_3<(1+r/q)sU_3<3sU_3.
\]
Thus all four prices would fit \(rs\). Both tests must fail:
\[
 \rho_{123},\rho_{234}>rsU_4,\qquad
 R(123),R(234)>(rs\lambda-1)v\ge qs\lambda v.             \tag{18}
\]
The three aggregate means of \(1,23,4\) are ordered, and their
input entropy satisfies \(H_1+R(23)+H_4\le\rho_{23}\le sv\).
Lemma 1 and (18), followed by the original right-parent budget, give
\[
 R(1234)>q^2s\lambda^2v,\qquad
 \boxed{U_2/v>q^2\lambda^2.}                             \tag{19}
\]
The earlier notes' weaker conclusion with a divisor 25 suffices
as well; (19) follows from the self-contained product bridge.

## 5. The six residual interfaces

In each case the actual \(S_3,S_4\) have their prescribed budgets
\(sU_3,sU_4\), unless a constructed fourth layer is explicitly
allowed \(2sU_4\). We prove the uniform implication
\[
 r\ge16,\quad\tau>rs\quad\Longrightarrow\quad\ell>r^3/128.
                                                                    \tag{20}
\]

### 5.1 Fourth layer \(12\mid3\mid45\mid6\)

This case needs no particular shape of the low third layer.
Construction (10) applies, so (12) holds.
If \(R(34)>rv\), Section 4.2 proves (20).
Otherwise \(\rho_{34}\le v+R(34)\le(r+1)v\le rsv\).
Since \(\rho_{12}\le R(S_4)\le sU_4\), the actual chain
\[
 P_2,\quad P_3,\quad12\mid34\mid5\mid6,\quad S_{34}
\]
has fourth risk
\[
 \rho_{12}+d_{34}\le sU_4+rv\le rsU_4
\]
and fifth risk at most \(rsv\), while its first two prices are
at most \(s\). This contradicts failure. Hence (20) holds.
In particular both previously residual coarsenings
\(123\mid45\mid6\) and \(12\mid345\mid6\) are covered.

### 5.2 \(S_3=12\mid345\mid6,\ S_4=1\mid2\mid345\mid6\)

Again (12) holds; if \(R(34)>rv\), Section 4.2 finishes.
In the complementary case fine 34 has price at most \(rs\).
It also refines the actual \(S_4\), so \(\rho_{34}\le sU_4\).
Test
\[
 P_2,\quad P_3,\quad1\mid2\mid34\mid56,\quad S_{34}.
\]
Its fourth risk is \(\rho_{34}+d_{56}\). Failure therefore
forces \(d_{56}>qsU_4\). Section 4.4 proves (19).
Now test the different coarse ancestor of the actual middle pair:
\[
 12\mid3456,\quad12\mid345\mid6,\quad1\mid2\mid345\mid6,\quad S_{34}.
                                                                    \tag{21}
\]
The last three prices are at most \(s,s,rs\).
Thus \(R(12)+G>rsU_2\); since \(R(12)\le sU_3\le sU_2\),
\[
 G>qsU_2.
\]
Equations (9) and (19) imply
\[
 \ell>c_0(qsU_2/v-1)>c_0(q^3s\lambda^2-1)>r^3/128.
                                                                    \tag{22}
\]
The newly tested left ancestor is not assumed to be an original
low-price witness.

### 5.3 \(S_3=123\mid45\mid6\) and an available 23/45 fourth layer

Assume (14)'s first third layer and the constructed \(Q_4\) in
(10). This covers \(S_4=1\mid23\mid45\mid6\) and also the
already settled shifted-pair shape.
Equation (16) supplies \(d_{56}>qsU_4\), so (19) holds.
Test
\[
 123\mid456,\quad S_3,\quad Q_4,\quad S_{23}.
\]
The last three prices are at most \(s,2s,s\).
Its coarse risk must exceed \(rsU_2\), whereas
\(R(123)\le R(S_3)\le sU_3\le sU_2\).
Hence \(D>qsU_2\). Applying (9) to \(456\), then (19),
gives (22) and proves (20).

### 5.4 The central third layer \(S_3=1\mid2345\mid6\)

Assume \(R(S_3)\le sU_3\), that (10) is available, and additionally
\[
 \rho_{45}\le sU_4.                                      \tag{23}
\]
These hold both when the actual fourth layer is
\(1\mid23\mid45\mid6\) and when it is \(1\mid2\mid345\mid6\):
in the latter case construct (10) at cost at most \(d_{23}\),
while fine 45 already refines the actual fourth layer.
Thus the original threshold \(s\) can be kept throughout.

The common failure (12), the additive repair (16), and the
triple repairs (19) all apply.
If \(R(34)>rv\), Section 4.2 proves (20). Otherwise fine 34
has price at most \(rs\).

Move atom 2 from the central cell to singleton 1. Removing it
reduces risk by at least \(H_2\), and adding it to 1 increases
risk by \(H_2+d_{12}\). Therefore
\[
 R(12\mid345\mid6)\le R(S_3)+d_{12}\le2sU_3.              \tag{24}
\]
If \(\rho_{345}\le rsU_4\), the full candidate
\[
 12\mid3456,\quad12\mid345\mid6,\quad1\mid2\mid345\mid6,\quad S_{34}
                                                                    \tag{25}
\]
has its last three prices at most \(2s,rs,rs\).
Failure forces \(G>qsU_2\), and (22) closes the case.

It remains that \(\rho_{345}>rsU_4\). Put \(E=R(345)\).
Its baseline correction and the actual central third budget give
\[
 E>(rs\lambda-1)v\ge qs\lambda v,\qquad E\le sU_3.
\]
Together with (12),
\[
 D>qE>q^2s\lambda v>2v.                                 \tag{26}
\]
We have \(Z_{45}>0\), since otherwise ordering would force
\(x_4=x_5=x_6=1\) and \(D=0\).
By (7) and (23),
\[
 E\le(1+z_3/Z_{45})R(45)\le(1+z_3/Z_{45})s\lambda v.
\]
Thus \(z_3>(q-1)Z_{45}\).
If \(z_6\ge Z_{45}>0\), (7) would give
\(D\le(1+Z_{45}/z_6)H_6\le2v\), contrary to (26).
So \(z_6<Z_{45}\), including the zero-tail case, and
\[
 0<Z_{456}<2Z_{45},\qquad
 a=Z_{3456}/Z_{456}>(q-1)/2.
\]
Anchoring \(G\) at \(456\) yields
\[
 G/v>\frac{q-1}{2}(q^2s\lambda-1/c_0)>r^3/32.
\]
For this relaxed constant, use \(q-1\ge r/2\),
\(q\ge r/2\), \(s\ge2\), \(\lambda\ge1\), and \(r\ge16\).
The mass-floor bound (9) again gives \(\ell>r^3/128\).
Every label-mass denominator has now been justified explicitly.

### 5.5 Finite inversion

Sections 5.1--5.4 cover all six residual interfaces and prove
(20). Set \(r=16\ell^{1/3}\ge16\).
Failure would imply \(\ell>r^3/128=32\ell\), a contradiction.
Each residual therefore satisfies
\[
 \boxed{\tau\le16s\ell^{1/3}.}                            \tag{27}
\]
No large-\(s\) exception or general M8 bound is needed by this
completed proof. The only enlarged intermediate fourth budget is
\(2sU_4\), displayed in (10); \(2s\le rs\) at every test.

## 6. Exhaustive class cover and the final constant

Return to \(s=t=2T\). The accepted M14 theorem explicitly permits
the right parent in (2). If
\[
 C_4(P_3)=H_0+\min(d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56})
              \le2tU_4,
\]
its uniform-threshold interface gives
\[
 \tau/T\le64[1+L/\log(e+L)]^{1/3}\le64\ell^{1/3}.          \tag{28}
\]

Otherwise choose the actual nested interval \(S_3,S_4\) supplied
by accepted M9, with both prices at most \(t\). This restricts
only the selected adjacent witness, not any flat or full-chain
optimization. Among the ten exact interval fourth-layer shapes,
the three retaining two of \(12,34,56\) refine \(P_3\), so are
excluded by \(C_4(P_3)>2tU_4\).
The remaining seven shapes each have three actual interval
three-cell coarsenings. Their full risk interfaces are as follows.

1. For \(S_4=123\mid4\mid5\mid6\) or \(1\mid234\mid5\mid6\),
   take respectively \(Q_3=123\mid4\mid56\) or \(1\mid234\mid56\).
   Each refines the original right parent. The chain
   \(P_2,Q_3,S_4,S_{23}\) has four prices at most \(t,2t,t,t\),
   since \(R(Q_3)=R(S_4)+d_{56}\le tU_4+tU_3\).
   This works for every actual \(S_3\).
2. For \(S_4=1\mid2\mid3\mid456\), use
   \(123\mid456;\ 1\mid23\mid456;\ 1\mid23\mid4\mid56;\ S_{23}\).
   The coarse risk is at most \(R(1234)+R(S_4)\le2tU_2\).
   The third risk is \(R(S_4)+d_{23}\le2tU_4\), and the
   fourth refinement has no greater risk. Thus the four prices
   are at most \(2t,2t,2t,t\), independently of the old \(S_3\).
3. For \(S_4=1\mid23\mid4\mid56\), actual
   \(S_3=123\mid4\mid56\) or \(1\mid234\mid56\) refines \(P_2\),
   giving four prices at most \(t\). For actual
   \(S_3=1\mid23\mid456\), use ancestor \(123\mid456\);
   its risk is at most \(R(1234)+R(S_3)\le2tU_2\),
   and the last three prices stay at most \(t\).
4. For \(S_4=1\mid2\mid345\mid6\) with
   \(S_3=1\mid2\mid3456\), use the chain (11).
   Its coarse risk is at most \(R(1234)+R(S_3)\le2tU_2\).
   Its new third risk is at most \(R(S_3)+d_{23}\le2tU_3\),
   and its new fourth risk is at most \(R(S_4)+d_{23}\le2tU_4\).
   These follow from \(R(3456)\ge H_3+R(456)\) and
   \(R(345)\ge H_3+R(45)\).
5. For \(S_4=12\mid3\mid45\mid6\) with
   \(S_3=12\mid3\mid456\), the same chain has third and
   fourth risk changes \(d_{23}-d_{12}\le d_{23}\).
   Its coarse risk has the same \(2tU_2\) bound.
   The four prices are at most \(2t,2t,2t,t\).
   The other two coarsenings are covered by Section 5.1.
6. For \(S_4=1\mid23\mid45\mid6\) with
   \(S_3=1\mid23\mid456\), use ancestor \(123\mid456\).
   Its price is at most \(2t\), and the three actual finer
   prices are at most \(t\). The other two coarsenings are
   covered by Sections 5.3--5.4.

The complete 21-interface enumeration is:

| Actual \(S_4\) | All actual interval \(S_3\) coarsenings | Proved route |
|---|---|---|
| \(123\mid4\mid5\mid6\) | \(1234\mid5\mid6;\ 123\mid45\mid6;\ 123\mid4\mid56\) | Direct item 1, all three |
| \(1\mid234\mid5\mid6\) | \(1234\mid5\mid6;\ 1\mid2345\mid6;\ 1\mid234\mid56\) | Direct item 1, all three |
| \(1\mid2\mid345\mid6\) | \(12\mid345\mid6;\ 1\mid2345\mid6;\ 1\mid2\mid3456\) | §5.2 / §5.4 / direct item 4 |
| \(1\mid2\mid3\mid456\) | \(12\mid3\mid456;\ 1\mid23\mid456;\ 1\mid2\mid3456\) | Direct item 2, all three |
| \(12\mid3\mid45\mid6\) | \(123\mid45\mid6;\ 12\mid345\mid6;\ 12\mid3\mid456\) | §5.1, first two; direct item 5 |
| \(1\mid23\mid45\mid6\) | \(123\mid45\mid6;\ 1\mid2345\mid6;\ 1\mid23\mid456\) | §5.3 / §5.4 / direct item 6 |
| \(1\mid23\mid4\mid56\) | \(123\mid4\mid56;\ 1\mid234\mid56;\ 1\mid23\mid456\) | Direct item 3, all three |

Every table entry has a proved compatible chain or a new failure
argument above. The costly-middle branch satisfies
\(\tau/T\le32\ell^{1/3}\) by (27) and the direct chains.
The affordable branch (28) supplies the common constant 64 in (3).
The preliminary coverage and branch records are preserved in
[coverage.md](coverage.md), [right_triple.md](right_triple.md), and
[right_pair.md](right_pair.md).

## 7. Boundary extension, dependencies, and remaining questions

The new product bridge, additive transfers and right-parent failure
arguments cover ties and endpoint means directly. Positive risks
exclude zero anchor denominators wherever needed; pure tails are
handled without division.

For the strict-mean formulations of the accepted M9 and M14 inputs,
fix the original masses and perturb
\[
 x_i(\epsilon)=(1-\epsilon)x_i+\epsilon y_i,\qquad
 y=(.1,.2,.6,.7,.8,.9).
\]
These sources are strictly ordered and interior, retain the
cross-half condition, and preserve the original mass floor.
All partition risks and, at \(v>0\), all normalized finite
partition/chain minima \(U_k,T,\tau,C_4\) are continuous.
For M9 choose a subsequence with the same nested interval
partitions, possible because there are finitely many; its limiting
budgets are exactly \(tU_3,tU_4\). Exactification can preserve
the interval nesting without increasing risk.
For M14 use the uniform threshold
\(s_\epsilon=(1+\delta)2T_\epsilon\) for fixed \(\delta>0\).
The required matching, cheap-pair and affordable-middle
certificates hold for small \(\epsilon\) with positive slack.
Apply its right-parent theorem, then send \(\epsilon\to0\)
and \(\delta\to0\). This preserves (28).

The main proof imports only the accepted M9 adjacent witness
theorem and M14 affordable-middle theorem. Its entropy product
and right-side comparisons are proved here. M12's weaker guard
in the preliminary notes is not necessary to the main proof;
M8, M15 auxiliary routes, and the M19 left-class theorem are
not needed. In particular no reflection converts cheap23 to
another pair, and no original left-parent failure inequality
is reused.

The result is an upper bound for precisely (2). M15 lower-family
membership in this right class has not been established, so its
left-class lower bound is not assigned to this class. Whether
the right-class worst order is cubic or smaller remains open.
Nonmatching witnesses, same-half cheap fine pairs and unrestricted
general \(G_6\) remain outside this round. The general established
range stays \(cL^{1/3}\le G_6(\gamma)\le C\sqrt L\).

All work is analytic: numerical runs, parameter searches, training
and old-source recomputation are zero. Only the current round is
written. No external originality or neural-network quality,
scale or total-cost gain is certified, and no later task is started.
