# M7: independent verification of the five-cell cheapest-merge continuation lemma

2026-10-25. Verdict: the parent's proposed lemma is correct. The proof below covers an arbitrarily fixed globally cheapest first merge, ties, all threshold placements, the central KL estimates, and the small-C case. No numerical check or old-result re-audit was used.

## 1. Statement

Let five aggregate cells have positive masses m_i>=gamma, mass sum one, and binary posterior means in (0,1). They need not have distinct means. Their original total entropy is

\[
H=\sum_{i=1}^5m_i h(x_i),\qquad
L=\log(1/\gamma),\quad
\lambda=\log(L+1),\quad
C=(L+1)/\lambda,\quad K=1+C.
\]

Fix **any** globally cheapest pair e among their ten pair merge gaps. Let Q be the resulting four-cell partition. Then Q admits a three-cell coarsening P with

\[
\boxed{R(P)\le8KH.} \tag{1}
\]

Thus the cheapest first merge is retained. The choice of P may depend on that chosen pair e; the proof does not switch to another first merge.

All five masses are at least gamma, so gamma<=1/5 and L>=log5>1. In particular the accepted M5 bounds are in their valid range. Aggregate masses retain their original scale.

## 2. Estimates used in the check

Set t=1/(L+1), and use threshold intervals

\[
\mathcal L=(0,t],\qquad
\mathcal M=(t,1-t),\qquad
\mathcal R=[1-t,1).
\]

The accepted threshold-to-three-groups construction has total risk at most KH. For a pair wholly in one threshold interval its gap is at most C times its original entropy sum.

We also need the same elementary tail calculation at a different cutoff. For any nonempty collection G whose means are at most b<1, write x_* for its largest mean, s=log(1/x_*), M for its total mass, z for its positive-label mass, and H_G for its original entropy sum. Since z>=gamma*x_* and M<=1,

\[
R(G)=Mh(z/M)\le z(L+s+1),\qquad H_G\ge zs.
\]

It follows that

\[
R(G)\le\left(1+\frac{L+1}{s}\right)H_G. \tag{2}
\]

For a pair the corresponding increment obeys

\[
J(G)\le\frac{L+1}{s}H_G. \tag{3}
\]

The reflected statements hold near one. These calculations are valid for the actual masses, including vanishing aggregate masses.

A nonadjacent pair cannot be globally cheapest when all five means are distinct. Indeed, for x<y<z, with masses a,b,c and q=(ax+cz)/(a+c), if y<=q then

\[
J(x,y)\le a\,d(x\Vert y)
\le a\,d(x\Vert q)<J(x,z),
\]

and if y>=q the reflected comparison gives J(y,z)<J(x,z). This uses only monotonicity of KL in its report away from the target. If any means coincide, the global minimum gap is zero; strict concavity of entropy means every minimizing pair with zero gap has equal means. Such a chosen pair lies in one threshold interval. Thus the cross-interval case below necessarily has a positive minimum gap and distinct means, so the adjacency argument is legitimate.

## 3. Small C

Suppose C<4. Apply the accepted M5 four-cell lemma to any four of the five cells. It supplies a pair with gap at most C times the selected entropy, hence at most CH. The globally cheapest selected e has no greater gap. Thus

\[
R(Q)=H+d_e\le KH.
\]

Apply M5 again to the four cells of this fixed Q. Their masses are still at least gamma. It supplies a compatible three-cell coarsening with

\[
R(P)\le K R(Q)\le K^2H<5KH<8KH,
\]

because K<5. This proves (1) in this range without changing the chosen e.

## 4. Large C and the residual placement

Now suppose C>=4. Define

\[
\alpha=C^{-1/2},\qquad \sigma=\log(1/\alpha)=\tfrac12\log C.
\]

The required parameter inequalities are

\[
t\le\alpha\le\tfrac12,\qquad
\sigma\ge\log2,\qquad
\sigma\ge\lambda/4. \tag{4}
\]

For the last one, log C=lambda-log lambda, so it is equivalent to
lambda>=2 log lambda. The function lambda-2 log lambda has its global minimum at lambda=2, where its value is 2-2log2>0. For t<=alpha, use alpha^2=lambda*t and t<=1/2<log2<=lambda, which follows from L>=1. The other two inequalities follow directly from C>=4.

If the chosen pair e lies in one threshold interval, the threshold coarse partition is compatible with Q and has risk at most KH. If it has fewer than three nonempty groups, refine it along whole Q cells until there are exactly three groups. Q has four cells, so this is possible, preserves the chosen first merge, and decreases risk.

Next suppose e crosses threshold intervals, but two of the three cells outside e lie in one common interval. Call that disjoint pair f. Its gap obeys d_f<=C H_f. Global minimality gives d_e<=d_f. Merging e and then f produces three cells with

\[
R(P)=H+d_e+d_f\le H+2CH_f\le(1+2C)H<8KH. \tag{5}
\]

The only remaining case has the three cells outside e occupying the three different intervals, one in each. By adjacency, e cannot jump from the left interval to the right one because a middle cell exists between them. After reflection if necessary, e crosses the left/middle boundary. Sorting all five means, the placement is necessarily

\[
x_1\le x_2\le t<x_3\le x_4<1-t\le x_5,\qquad e=\{2,3\}. \tag{6}
\]

In particular this residual classification is 221, or its reflection 122. The 212 placement always has a same-interval pair outside a crossing e, so was already handled by (5).

## 5. The three exhaustive residual subcases

Throughout this section Q has the four cells 1|23|4|5, and H_i=m_i h(x_i).

### Subcase A: x3<=alpha

All three means x1,x2,x3 lie in the widened left tail. For G={1,2,3}, the s in (2) is at least sigma>=lambda/4. Thus the coarsening

\[
P=123\mid4\mid5
\]

has

\[
R(P)\le(1+4C)(H_1+H_2+H_3)+H_4+H_5
\le(1+4C)H\le8KH. \tag{7}
\]

It retains the chosen pair 23.

### Subcase B: x4>=1-alpha

Both x4 and x5 lie in the widened right tail, because x5>=1-t>=1-alpha. Equation (3) and reflection give

\[
d_{45}\le4C(H_4+H_5).
\]

Since d23 is globally minimal, d23<=d45. Therefore

\[
P=1\mid23\mid45
\]

has

\[
R(P)=H+d_{23}+d_{45}
\le H+8C(H_4+H_5)
\le(1+8C)H\le8KH. \tag{8}
\]

Again the prescribed first merge is kept.

### Subcase C: alpha<x3<=x4<1-alpha

Let

\[
\mu=\frac{m_2x_2+m_3x_3}{m_2+m_3}
\]

be the mean of the chosen pair. Both x3,x4 lie in the central interval [alpha,1-alpha], while mu<=x3<1-alpha. Hence 1-mu>=alpha.

Evaluate the 34 pair at report x4. Global minimality and the central entropy bound imply

\[
d_{23}\le d_{34}\le m_3d(x_3\Vert x_4)\le m_3\sigma. \tag{9}
\]

The final inequality holds because both x4 and 1-x4 are at least alpha: dropping -h(x3) from KL leaves a convex combination of two logarithms, each at most sigma.

On the other hand,

\[
d_{23}\ge m_3d(x_3\Vert\mu)
\ge m_3\{x_3\log(x_3/\mu)-x_3\}. \tag{10}
\]

For the latter inequality, the negative-label term is at least mu-x3>=-x3, by log z>=1-1/z. Combining (9)–(10),

\[
\log(x_3/\mu)\le\sigma/x_3+1\le\sigma/\alpha+1.
\]

Since x3>=alpha,

\[
\log(1/\mu)\le\sigma+\sigma/\alpha+1,
\qquad
\log(1/(1-\mu))\le\sigma. \tag{11}
\]

Dropping the nonpositive -h(x4) term in KL and using (11) gives

\[
d(x_4\Vert\mu)\le\sigma/\alpha+2\sigma+1
\le3\sigma/\alpha. \tag{12}
\]

For the second inequality, alpha<=1/2 and sigma>=log2 imply
2sigma(1/alpha-1)>=2log2>1, exactly the needed comparison.

Entropy on the central interval is at least h(alpha)>=alpha*sigma. Thus the increment for merging the cell 23 with cell 4 satisfies

\[
J(23,4)\le m_4d(x_4\Vert\mu)
\le\frac{3\sigma}{\alpha}m_4
\le\frac3{\alpha^2}H_4=3C H_4. \tag{13}
\]

The first inequality evaluates the merged report at mu, leaving zero divergence contribution from the old 23 cell. Similarly (9) gives

\[
d_{23}\le m_3\sigma\le H_3/\alpha\le C H_3, \tag{14}
\]

using alpha^-1=sqrt C<=C.

Consequently the compatible coarsening

\[
P=1\mid234\mid5
\]

has

\[
R(P)=H+d_{23}+J(23,4)
\le H+C H_3+3C H_4
\le(1+3C)H\le8KH. \tag{15}
\]

This last bound uses the maximum coefficient 3C, not the sum of two coefficients against the whole H. The central subcase preserves the exact chosen first pair 23.

Subcases A–C are exhaustive, with threshold equalities included in A or B. Together with the preceding cases they prove (1).

## 6. Interface to the unrestricted six-state three-level theorem

Suppose the original six-state source admits nested flat-five and flat-four optima S5 refining Q4. S5 consists of a globally cheapest original pair and four singleton atoms. On its five aggregate cells, Q4 is one pair merge. That merge is globally cheapest among all ten aggregate pairs: a cheaper pair would give an original at-most-four partition of risk below U4. It need not be the only cheapest merge; the lemma was proved for any fixed minimizing choice.

Apply (1) with H=U5 and this chosen first merge. It supplies a compatible P3 with risk at most 8K U5. The fine and middle ratios are exactly one, so this complete hierarchy has price at most

\[
\max\{1,8K U_5/U_3\}.
\]

Retaining a flat-three optimum and refining it twice supplies another complete hierarchy with price at most p=U3/U5. Therefore

\[
\tau_{345}\le\min\{p,\max(1,8K/p)\}\le\sqrt{8K}. \tag{16}
\]

If there are no nested flat-four/five optima, the local exchange theorem in pair_repair.md gives tau345<=sqrt K using the already accepted M6 complete-chain constructions. Thus the two cases exhaust all sources and yield

\[
\boxed{\tau_{345}\le\sqrt{8K}}
\]

uniformly in the prescribed six-state model. With the accepted M4 lower-bound interface, this supplies the matching order Theta(sqrt(L/log L)) for the unrestricted three-level envelope. It does not establish the best constant, and the M4 lower proof itself is not revisited here.

## 7. Verification disposition

No failing step was found. Particular checks were:

- the chosen cheapest pair is retained in every branch;
- a zero-cost tied pair is automatically a same-interval pair;
- the cross-interval residual classification follows from one outside cell per interval and adjacency;
- the widened-tail parameter inequalities hold on the full admissible mass-floor range;
- the KL lower bound in (10) and the entropy-to-mass conversions in (13)–(14) have the correct directions;
- every construction gives the same exact four-cell first partition and an exact compatible three-cell coarsening;
- the small-C argument uses a four-cell subset only to upper-bound the fixed global minimum, then applies M5 to the actual resulting four cells;
- the closure uses two alternative complete hierarchies, not different choices at their separate evaluated levels.

The new five-cell lemma and its proof strategy were supplied by the parent. This is an independent symbolic verification and complete proof transcription, not an external originality claim. Numerical/training runs: zero. Only greedy_check.md was written in this follow-up.
