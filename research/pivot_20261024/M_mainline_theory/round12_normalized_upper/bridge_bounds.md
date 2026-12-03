# M12: a universal three-cell entropy guard and a source-dependent full-chain bridge

P09-M12-NORMALIZED-UPPER, 2026-10-25. The current QUESTION.md and protocol.md were read. Live controls matched CONTINUE26/RESUME10 and active M12, and all three STOP paths were absent. Only this M12 directory is written. No numerical computation or old-certificate re-audit is used.

The new result below removes the same-half hypothesis from the accepted three-cell entropy guard, with a universal constant. A full-chain consequence then bounds the finest level obtainable inside every nonmatching three-cell witness. This does not yet prove the desired universal normalized fourth-root upper bound.

## 1. Universal three-cell entropy guard

**Theorem.** Let three positive-mass aggregate cells have arbitrary interior binary means. Write

\[
H=\sum_{i=1}^3m_i h(x_i),\quad
M=\sum_{i=1}^3m_i,\quad Z=\sum_{i=1}^3m_ix_i,
\quad R=Mh(Z/M).
\]

After ordering the means x1<=x2<=x3, at least one adjacent pair obeys

\[
\boxed{\min\{R(12),R(23)\}\le5\sqrt{HR}.} \tag{1}
\]

The costs in (1) are merged TOTAL risks of the indicated pair. No mass floor, normalization, asymptotic limit, common-half condition, or original-state-count assumption is needed. Tied means are permitted.

**Proof.** Reflect all three binary means if necessary so that x2<=1/2. Put

\[
c_0=2\log2,\qquad u=H/R\in(0,1].
\]

The accepted same-half three-cell guard already proves (1), with the smaller coefficient 1+1/c0, when x3<=1/2. Thus assume x3>1/2. The new argument below handles this mixed-half case.

We use h(x)<=x[log(1/x)+1] for 0<x<1, and the chord bound h(x)>=c0 x on (0,1/2]. For fixed M, the envelope z[log(M/z)+1] is nondecreasing on 0<z<=M. Also the exact entropy perspective M h(z/M) is nondecreasing in M at fixed z.

### 1.1 The combined mean exceeds one half

Suppose mu=Z/M>1/2 and put W=M−Z. Let M12=m1+m2 and z12=m1x1+m2x2. Since x1,x2<=1/2,

\[
M_{12}\le2W,\qquad z_{12}\le H/c_0.
\]

The reflected chord bound at the combined mean gives R>=c0 W. Hence M12<=2R/c0. Increasing the mass bound to 2R/c0 and the label-mass bound to H/c0 in the entropy envelope is legitimate because H<=R. It gives

\[
R(12)\le\frac{H}{c_0}\left[\log\frac{2R}{H}+1\right].
\]

Dividing by sqrt(HR), and using sqrt(u) log(1/u)<=2/e, yields

\[
\frac{R(12)}{\sqrt{HR}}
\le\frac{(1+\log2)\sqrt u+\sqrt u\log(1/u)}{c_0}
\le\frac{1+\log2+2/e}{c_0}<2. \tag{2}
\]

This proves more than (1) in this case.

### 1.2 The combined mean is at most one half: large middle log

Now suppose mu<=1/2 and set

\[
S=R/Z=h(\mu)/\mu\ge c_0,\qquad
q=\log(1/x_2)\ge\log2.
\]

First consider q>=S sqrt(u). The left pair's label mass obeys z12<=H/q. Also H/q<=M, since H<=M log2 and q>=log2. The entropy envelope therefore gives

\[
\begin{aligned}
R(12)&\le\frac Hq\left[\log\frac{Mq}{H}+1\right]\\
&\le\frac Hq\left[S+\log\frac{q}{uS}+1\right],
\end{aligned} \tag{3}
\]

where log(M/Z)<=S and H=uZS were used. Put v=q/[S sqrt(u)]>=1. Dividing (3) by sqrt(HR)=R sqrt(u) gives

\[
\frac{R(12)}{\sqrt{HR}}
\le\frac1v+
\frac{\log v+\log(1/\sqrt u)+1}{vS}.
\]

The first term is at most one. The log(v) term is at most 1/(e c0), because log(v)/v<=1/e and S>=c0. Finally

\[
\frac{\log(1/\sqrt u)+1}{vS}
=\frac{\sqrt u}{q}[\log(1/\sqrt u)+1]
\le\frac1{\log2},
\]

using sqrt(u)[1+log(1/sqrt(u))]<=1. Thus

\[
\frac{R(12)}{\sqrt{HR}}
\le1+\frac1{e c_0}+\frac1{\log2}<3. \tag{4}
\]

### 1.3 The combined mean is at most one half: small middle log

It remains that q<=S sqrt(u). The intrinsic entropy of cell 2 gives

\[
m_2x_2q\le H,
\qquad \frac{m_2}{Z}\le\frac{uS e^q}{q}. \tag{5}
\]

Since x3>1/2, m3<=2m3x3<=2Z. The right pair has total mass at most m2+2Z and label mass at most Z. Its entropy is bounded by

\[
R(23)\le Z\left[1+\log\left(2+\frac{m_2}{Z}\right)\right]. \tag{6}
\]

To justify (6) even when Z exceeds the pair's total mass, separate two cases. If Z is no larger than that mass, increase its label mass to Z in the entropy envelope. If Z is larger, R(23)<=M23 log2<=Z log2, which is smaller than the right side of (6).

Combining (5) and (6), and explicitly factoring out the exponential before using a logarithmic bound,

\[
\begin{aligned}
\frac{R(23)}R
&\le\frac{1+\log[2+(uS/q)e^q]}S\\
&\le\frac{1+q+\log(2+uS/q)}S\\
&\le\frac qS+\frac{1+\log2}S+\frac{u}{2q}.
\end{aligned} \tag{7}
\]

The second line follows from 2+(uS/q)e^q<=e^q(2+uS/q). The last line uses log(2+a)<=log2+a/2 for a>=0; it is applied after the exponential has been removed.

Now q/S<=sqrt(u), 1/S<=sqrt(u)/q, q>=log2, and u<=sqrt(u). Therefore

\[
\frac{R(23)}R
\le\left[2+\frac{3}{2\log2}\right]\sqrt u
<5\sqrt u. \tag{8}
\]

Together, the same-half input and (2), (4), (8) prove (1) for every three-cell configuration. All transformations are homogeneous in the original masses; there is no renormalization of source probabilities.

## 2. A quantitative obstruction for the inexpensive-pair graph

In the six-state model define rho(e)=H0+d_e and E_s={e:rho(e)<=sU5}, as in QUESTION.md. If a triple A of original atoms has no internal edge in E_s and sU5>H0, then every one of its pair risks exceeds sU5−H0: indeed R(e)=rho(e)−H0+H_e. Theorem (1) therefore implies

\[
\boxed{R(A)>\frac{(sU_5-H_0)^2}{25H_A}
\ge\frac{(sU_5-H_0)^2}{25H_0},} \tag{9}
\]

where H_A is that triple's original intrinsic entropy. This uses actual total risks and applies to every original triple, with no half or contiguity hypothesis. In particular, a purported cheap-pair-independent triple cannot simultaneously have a low merged risk and a small intrinsic entropy.

For s>1, H0<=U5 gives the weaker but denominator-only statement R(A)>(s−1)^2 U5/25. A partition cell containing such a triple must pay at least this risk as well. Thus the failure to find an affordable internal pair inside a three-or-more-atom cell has a quadratic risk consequence, rather than being only a combinatorial obstruction.

## 3. A full-chain bridge inside a nonmatching three-cell witness

Work now in the M12 six-original-state model. Let P3 refine P2 be any exact 2/3 witness with

\[
R(P_2)\le tU_2,\qquad R(P_3)\le tU_3,
\]

and suppose at least one P3-cell contains three original atoms. This includes the shapes 3+2+1 and 4+1+1, with arbitrary noncontiguous memberships. Put

\[
p=U_3/U_5,\qquad b=U_3/U_4.
\]

Choose any three original atoms in that cell C. Their total intrinsic entropy is at most H0, and their combined total risk is at most R(C)<=R(P3), because adding a disjoint cell cannot lower total risk. Theorem (1) supplies an original pair e contained in C with

\[
R(e)\le5\sqrt{H_0 R(P_3)}.
\]

The exact-five partition retaining only e has risk

\[
\rho(e)=H_0+d_e
\le H_0+R(e)
\le H_0+5\sqrt{tH_0U_3}.
\]

It refines P3. Insert any exact-four level between this exact-five partition and P3. Its risk is at most R(P3). Keeping the original P2 gives one complete chain, with four ratios bounded by

\[
t,\qquad t,\qquad tb,\qquad
\frac{H_0}{U_5}+5\sqrt{t\frac{H_0}{U_5}p}.
\]

Since H0<=U5,

\[
\boxed{\tau_{2345}
\le\max\{t,\ tb,\ 1+5\sqrt{tp}\}.} \tag{10}
\]

This is a new source-sensitive full-chain bound. The finest-level dependence is square-root in p, rather than the linear p from arbitrary refinement. The common three-cell partition is retained throughout. No flat layer is forced, and the witness need not be continuous.

For example, choosing an actual adjacent witness with t<=2T, (10) proves the desired normalized fourth-root order whenever this witness is not of shape 2+2+2, b=O((1+L)^(1/4)), and p=O(T sqrt(1+L)). These are sufficient quantitative conditions, not asserted universal facts.

Equivalently, if every full price exceeds a threshold s and a threshold-t 2/3 witness has a cell of size at least three, at least one of tb>s or 1+5 sqrt(tp)>s must hold. This is a risk-valued obstruction to failure of cheap-pair insertion inside that witness, not only a census of its shape.

## 4. A sharper conditional bridge when its middle edge is already affordable

Suppose in addition the same P3 has a four-cell refinement S4 with R(S4)<=tU4, and P3 has shape 3+2+1. The chosen pair e lies inside its triple. The accepted pair-insertion lemma has no 4+1+1 double-collision exception in this shape, so one may replace S4 by S4' refining P3, retaining e, with

\[
R(S_4')\le R(S_4)+d_e
\le tU_4+5\sqrt{tH_0U_3}.
\]

The resulting five-cell partition retaining e, S4', the original P3, and the original P2 are one chain. In particular,

\[
\boxed{\tau_{2345}\le t+1+5\sqrt{tp}.} \tag{11}
\]

This conditional statement does not assume that independently chosen 2/3 and 3/4 witnesses already share P3. The shared-middle hypothesis in (11) must actually be supplied. For shape 4+1+1, (10) remains valid, but (11) needs the separate insertion exception to be resolved.

## 5. A stronger four-cell bound when each half contains two cells

The following mixed-half case has an exponential obstruction, stronger than a polynomial product bound. Let four ordered aggregate means satisfy x1<=x2<=1/2<x3<=x4. Write H for their original entropy sum and R for their fully merged total entropy. If

\[
R(12),R(34)\ge rH,\qquad r\ge1,
\]

then

\[
\boxed{R/H\ge\exp(c_0r-1)-1,\qquad c_0=2\log2.} \tag{12}
\]

**Proof.** The minority-label mass of either same-half pair is at most H/c0 by the chord bound. Its total mass Mpair is at least Rpair/log2>=H/log2, so increasing the minority mass to H/c0 in the entropy envelope is legitimate. Consequently

\[
rH\le R(\text{pair})
\le\frac H{c_0}\left[\log\frac{c_0M_{\rm pair}}H+1\right].
\]

Both pair masses must therefore be at least H exp(c0r−1)/c0. In the combined four-cell collection, label-one mass is at least the right-pair mass minus H/c0, and label-zero mass is at least the left-pair mass minus H/c0. The chord bound h(x)>=c0 min(x,1−x) now gives

\[
R\ge c_0\min(M_{12},M_{34})-H
\ge H[\exp(c_0r-1)-1],
\]

proving (12).

Equivalently, without an r>=1 assumption,

\[
\boxed{\min\{R(12),R(34)\}
\le\frac H{c_0}\left[1+\log(1+R/H)\right].} \tag{13}
\]

When the minimum pair risk is at least H, rearrange (12). Otherwise (13) is automatic, because R>=H and [1+log2]/c0>1. This proof uses total risks and original masses, and requires no mass floor.

Thus a four-atom cell containing two means in each half offers an internal pair with a logarithmic merged-risk bound in R/H. This does not cover a 3+1 division between halves. It also does not by itself relate a same-half four-cell collection's minority mass to the actual adjacent witnesses; no such depletion condition is assumed or inferred here.

## 6. Status and precise remaining issue

The universal mixed-half triple guard (1), graph obstruction (9), complete-chain consequence (10), and balanced-half four-cell bound (12) are the new results of this route. They apply beyond the particular M11 path. They do not force the minority-label depletion condition in the root's same-half four-cell product argument.

The universal M12 fourth-root upper bound is still unproved by this file. The remaining possibilities include an affordable 2/3 witness of shape 2+2+2, large source ratios outside the sufficient conditions following (10), or lack of a common affordable middle edge. Independent witnesses may not be joined without another exchange proof. No counterexample to the M12 target is asserted.

Numerical and training runs: zero. No parameter scan, installation, payment, upload, new/contacted user chat, or modification outside the current M12 directory. Accepted earlier results are used at their stated interfaces without rerunning their certificates.
