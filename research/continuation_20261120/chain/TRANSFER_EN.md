# A linear terminal-gap condition for the full held chain

The earlier M102 sufficient condition bounds the *unscaled* positive excess between two weighted label vectors by a square-root function of their Jensen gap. Allowing a factor of two in the comparison of the two vectors gives a linear dependence on the Jensen gap. Combined with the M84 prefix it enlarges the scalar certificate for the nine-row D8 problem. [M102, §§3–6](../../pivot_20261024/M_mainline_theory/round102_nine_row_eighth_cutoff_full_chain/THEORY.md) · [M103 definitions](../../pivot_20261024/M_mainline_theory/round103_five_cell_hold_full_chain/QUESTION.md)

Use the definitions in the [nine-row separation](HOLD_SEPARATION_EN.md). Write $g=U_8-H$, $v=U_4$, and $c_0=2/(1-1/\sqrt2)^2<24$. On the full domain one has
$$
\tau_h\le \min\left\{
144TB+1+2c_0 B^2 g/U_7,\quad
\max(48TB,8Tv/U_8)
\right\}. \tag{1}
$$
In particular $g\le T U_7/B$ gives $\tau_h\le193TB$. The prior scalar certificate required $g\le 2(TU_7/B)^2$ and had a smaller numerical constant. The new linear criterion can be much less restrictive for small original risks. The required order-$TB$ bound outside both criteria is still open.

## Risk from reassigning a whole row

Choose a pair attaining $g$ and denote its weighted vectors by $u=xp$, $v'=yq$ with $x\ge y\ge\gamma$. Put $r=(v'-2u)_+$ and $\rho=\|r\|_1$. Write $z=(xp+yq)/(x+y)$. The weighted Jensen gap is $g=xD(p\|z)+yD(q\|z)$. The scalar inequality $a\ln(a/b)-a+b\ge(\sqrt a-\sqrt b)^2$ followed by the weighted least-squares identity gives
$$
g\ \ge\ \frac{xy}{x+y}\|\sqrt{p}-\sqrt q\|_2^2.
$$
On every coordinate with $r_a>0$, $q_a>2p_a$. Hence $\rho\le y\sum_{r_a>0} q_a\le c_0g$, including boundary coordinates. This is the step where allowing dominance by $2u$ matters.

Move row $j$ of mass $y$ into the cell containing row $i$ at each level of a single given nested prefix. This move preserves refinement because it uses the same row map at every stage. The receiver has joint vector $C\ge u$, hence $C+v'\le3C+r$. The donor only loses mass, and $F$ is coordinatewise nondecreasing. Entropy homogeneity and the source-indicator mixing inequality give
$$
 R(P'_k)\le3R(P_k)+F(r)+\Phi(3,\rho),
\qquad
\Phi(a,b)=a\ln(1+b/a)+b\ln(1+a/b).
$$
The expression holds by continuity at $\rho=0$. Let $M=x+y$. For clarity, choose a maximum coordinate of the pair posterior. Its off-coordinate mass $D$ is at least $y\,\mathrm{TV}(p,q)\ge\rho$. The first inequality follows from $\mathrm{TV}(p,q)\le (1-p_c)+(1-q_c)$ and $x\ge y$. The second follows from $r_a\le y(q_a-p_a)_+$. If $D\le M/2$, the pair entropy is at least $M h(D/M)\ge M h(\rho/M)$. If $D>M/2$, the min-entropy bound gives pair entropy at least $M\ln2$, which implies the same inequality. Thus $F(u+v')\ge \rho\ln(y/\rho)$. Together with $F(r)\le\rho\ln4$, $\Phi(3,\rho)\le\rho[1+\ln4-\ln\rho]$, and $B^2\ge1+\ln9>\ln16$, this proves
$$
F(r)+\Phi(3,\rho)\le F(u+v')+2B^2\rho\le U_8+2c_0 B^2 g .
$$
The residual may be arbitrarily small. Only the original row mass $y$ needs a lower bound.

## Chain and scope

Use the established M84 prefix $Z_2\preceq\cdots\preceq Z_5$ with prices at most $48TB$ at 2–4 and raw risk $R(Z_5)\le8Tv$. Keep $Z_5$ through 7 so its relative price is at most $8TB$ by D8. Apply the whole-row reassignment synchronously to 2–7 and attach the actual eight-cell endpoint consisting of the chosen pair and the other seven singletons. At every prefix stage $U_k\ge U_7>U_8$; the preceding estimate gives the first candidate in (1). A separate legal witness simply keeps the original prefix through 8, which gives the second. These are complete alternative chains. [M84 early construction, §3](../../pivot_20261024/M_mainline_theory/round84_four_label_square_root/THEORY.md)

As a consequence, any family for which $\tau_h/(TB)\to\infty$ needs **both** $Bg/(TU_7)\to\infty$ and $v/(BU_8)\to\infty$. Since $U_7>v/B$, the first condition forces $(U_8-H)/(Tv/B^2)\to\infty$. The tests narrow a possible counterexample to an intermediate terminal-gap regime. The explicit width-hold family has bounded $\tau_h/(TB)$ and cannot resolve that remaining regime.
