# R19 author appendix: true-source separation and fixed-boundary refinement

Author: /root/r19_source_obstructions. This is a collaborating author derivation, not a formal review. Scope: three analytic lemmas and an explicit true-source non-reduction example. These results do not settle either frozen R19 endpoint.

## 1. Definitions and elementary original-source facts

Write F(x)=-h(x)=x ln x+(1-x)ln(1-x). For a finite list S of n posterior values define its unnormalized Jensen excess

\[
 J(S)=\sum_{x\in S}F(x)-nF(\bar x).
\]

For uniform source mass 1/N, a partition's original TOTAL risk is exactly

\[
 R(P)=H_0+\frac1N\sum_{C\in P}J(C).
\]

The quantities in this appendix all come from the same original posterior list. No interval costs are assigned independently.

For a differentiable strictly convex F and its Bregman divergence

\[
 D_F(x,z)=F(x)-F(z)-F'(z)(x-z)\ge0,
\]

the exact identity

\[
 \sum_{x\in S}D_F(x,z)=J(S)+nD_F(\bar x,z)
\]

shows that J(S) is the minimum of the left side over z. Consequently, for every nonempty subset T of S,

\[
 J(S)\ge J(T).                                      \tag{1}
\]

This is subset monotonicity of Jensen excess, not a free structural operation.

If \(\mu\le F''\le L\) on an interval containing S, Taylor's formula about the mean, followed by summation of the cancelling linear terms, gives

\[
 \frac{\mu}{2}\sum_{x\in S}(x-\bar x)^2
 \le J(S)
 \le \frac{L}{2}\sum_{x\in S}(x-\bar x)^2.           \tag{2}
\]

For binary entropy, \(F''(x)=1/[x(1-x)]\ge4\) throughout (0,1), while \(F''(x)\le64/7\) on [1/8,7/8].

For completeness, the original optimum U_k has a continuous exact-k representative for each 1<=k<=N. Given any globally optimal deterministic at-most-k partition, fix its Bernoulli reports. The loss of assigning posterior x to report z is the affine function

\[
 \ell_z(x)=-x\ln z-(1-x)\ln(1-z).
\]

When reports are sorted by z, these slopes are ordered. An assignment minimizing the lower envelope can be chosen interval-valued in the ordered source. Empty report classes are discarded, and refitting the reports cannot increase the original risk. Thus a continuous at-most-k optimum exists. If it used fewer than k nonempty cells, then, since k<=N and source posteriors are distinct, some nonsingleton cell could be split with a strict entropy-risk decrease. This contradicts global optimality. The result is therefore exact-k. This argument retains the original unrestricted noncontinuous at-most-k benchmark throughout.

## 2. A true-source Jensen overlap inequality

For a<=b<=c, abbreviate

\[
 J_2(a,b)=F(a)+F(b)-2F((a+b)/2),\qquad
 J_3(a,b,c)=F(a)+F(b)+F(c)-3F((a+b+c)/3).
\]

For every convex F,

\[
 J_3(a,b,c)\ge J_2(a,b)+J_2(b,c).                   \tag{3}
\]

Proof. Set u=(a+b)/2, v=(b+c)/2 and m=(a+b+c)/3. Both b and m belong to [u,v], and

\[
 b+3m=2u+2v.
\]

The affine chord joining (u,F(u)) and (v,F(v)) dominates F on that interval. Adding its bound at b and three copies of its bound at m yields

\[
 F(b)+3F(m)\le2F(u)+2F(v).
\]

Rearrangement is (3). Degenerate coincident endpoints follow directly; the frozen source uses strict inequalities anyway.

A consequence specific to the local cardinality problem is that, with

\[
 p=\min\{J_2(a,b),J_2(b,c)\},\qquad t=J_3(a,b,c),
\]

one has

\[
 t-p\ge p>0.                                      \tag{4}
\]

Thus the exact local refinement cost sequence for this fixed triple is (t,p,0). Its two successive risk reductions are nonincreasing. The middle value p is achieved by splitting the triple to its best adjacent pair and singleton, and the final value 0 by splitting that pair. These are two actual S operations and require no E.

Equation (3) is a genuine same-source restriction. It does not express a triple's cost as a sum of two edge weights, nor establish any global interval-exchange property between unrelated optimal tilings.

## 3. A stronger fixed-boundary subclass has an exact zero-E tail

Assume, in addition to the frozen R19 hypotheses, that there is one exact k0 partition P* into cells of size at most three such that every U_k for k0<=k<=N-1 has an exact representative refining P*. This is an additional fixed-boundary hypothesis; it is not deduced from R19.

Then there is one actual exact tail from P* with

\[
 M_{\rm tail}=0.
\]

Proof. A singleton has no available refinement. A pair offers one strictly positive risk reduction J_2/N. A triple offers the two nonincreasing reductions (t-p)/N and p/N from (4). Within each triple fix one best-pair choice, resolving ties once. List all these reductions in decreasing order, and break equal-value ties so that a triple's first reduction precedes its second. For every prefix length s of that list, these precedence rules make its first s actions an actual refinement of P*, with exactly k0+s cells.

The sum of the first s reductions is at least that of every other feasible choice of s within-cell reductions, since it is the sum of the s largest entries of the full finite list. For any refinement of P*, its local costs at each chosen local cell count are at least the local values listed above. Hence the constructed refinement is optimal among all refinements at that global count. By the additional fixed-boundary premise, that restricted optimum equals the original U_(k0+s). Every actual completed output is therefore exact.

Each selected action is one S inside a current cell. Original permanent boundaries are never moved or replaced, so E-mass is zero. The actual tail stops after s=N-1-k0, leaving N-1 cells; the mathematical final refinement to N singleton cells is not performed.

This construction can be embedded in a complete original history. For k0=2 the chosen P* itself is the one free initial P2, and the prefix cost is exactly zero. For k0>=3 choose exact continuous prefix representatives and route the k-1 existing boundaries at stage k->k+1 into the first k-1 target gaps in order, followed by S at the last target gap. Moving left-going tokens in increasing order and right-going tokens in decreasing order keeps each destination strictly between the current neighboring tokens. Each nontrivial move is one real adjacent E and moves less than unit total source mass. Thus the actual prefix, including entry into P*, has

\[
 M_{\rm prefix}<\sum_{k=2}^{k_0-1}(k-1)
 =\frac{(k_0-2)(k_0-1)}2,\qquad k_0\ge3.            \tag{5}
\]

No inequality with a strictly negative or strictly zero right-hand side is claimed for the empty prefix. Prefix and tail share the same real state and token identities.

Every E is completed before that stage's S. With q=K-1 complete cells, the resident-count sequence during E is q,q+1,q+1,q,q-1,q,q, followed eventually by S to K. Thus W<=K<=K+1. Risk reports are the actual old risk, the actual merged risk R-r(A)-r(B)+r(A union B), and actual resplit risk. All later stage states use the original new-stage U_K; only initial P2 uses U2. The transient merged state need not satisfy an extra quality ceiling. The S-only tail reports its real old and refined risks. There are exactly N-3 S actions over the complete history.

This conditional result is useful for separating a genuine tiling-exchange problem from pure allocation among already fixed triples. It is not a solution of unrestricted R19.

## 4. Explicit true-source obstruction to the pair-suffix reduction

Let N=6 and choose any symbolic parameter 0<t<=1/32. Define the six original posteriors

\[
 (x_1,\ldots,x_6)=
 (1/4-t,\ 1/4,\ 1/4+t,\ 3/4-t,\ 3/4,\ 3/4+t),
 \qquad m_i=1/6.                                  \tag{6}
\]

They are strictly increasing and interior. Here k0=ceil(6/3)=2. This source satisfies every frozen representative premise for k=2,3,4,5, but fails the R18 pair-representative premise at capacity 3.

To prove this, the two natural triple cells have means 1/4 and 3/4. All six values lie in [1/8,7/8]. For either triple, the sum of squared deviations from its mean is 2t^2. Equation (2) therefore gives the original two-triple partition's total excess at most

\[
 \frac16\left(\frac{64}{7}t^2+\frac{64}{7}t^2\right)
 =\frac{64}{21}t^2
 \le\frac1{336}.                                  \tag{7}
\]

For each capacity k=2,...,5, refining those two triples supplies a feasible exact-k continuous partition with no larger excess.

Any continuous cell crossing the central gap 3|4 contains x3 and x4. By (1), and then the global lower curvature bound in (2), its unnormalized Jensen excess is at least

\[
 J_2(x_3,x_4)\ge(x_4-x_3)^2
 =(1/2-2t)^2\ge(7/16)^2=\frac{49}{256}.
\]

The partition's total excess is consequently at least

\[
 \frac{49}{1536}>\frac1{336}.                     \tag{8}
\]

The strict comparison is the exact rational inequality 1536<49*336; no numerical approximation is used.

At each k=2,...,5 an original continuous exact optimum exists by Section 1. Equations (7)-(8) force every such optimum to retain the central boundary. Each side has only three atoms, so every optimum cell has at most three atoms. Thus (6) satisfies all stages of the original R19 premise, against the original unrestricted U_k, and not merely a restricted tiling benchmark.

At k=3, an exact continuous partition into singleton/pair cells of six atoms must consist of three pairs. Its only possible tiling is

\[
 \{1,2\}\mid\{3,4\}\mid\{5,6\}.
\]

It crosses 3|4 and therefore has excess at least (8), whereas the original U3 has excess at most (7). It cannot be exact. This proves that R19 does not imply the R18 pair-representative assumption even in the finite boundary case N=6.

The same argument shows every optimum in this example refines the fixed two-triple partition. Section 3 therefore gives an exact zero-E complete history from the free P2. In particular the example is not a positive lower-bound mechanism, and certainly not a frozen negative endpoint: its tail infimum is zero. Its role is precisely to close the tempting unsupported reduction to the accepted pairing theorem.

## 5. Exact remaining gap and resources

The current results establish:

1. A same-source convex Jensen overlap inequality and local triple refinement convexity.
2. An exact zero-E tail under an explicitly stronger fixed-boundary refinement premise.
3. A true finite ordered equal-mass source satisfying every R19 representative condition while failing the high-capacity pair premise.

They do not show that arbitrary optimal <=3-cell tilings admit compatible global exchanges, an O(1)-mass chord batch, a quarter-power schedule, or a lower bound over all qualified starts and larger approximate outputs. Changing base boundaries remains the missing global mechanism. Restricting a lower-bound argument to exact starts, <=3-cell outputs, or a particular tiling route would not address the frozen infimum.

All derivations here are symbolic. Scientific instance/risk evaluations, enumeration, parameter scans, simulation, training, external search, installation, payment and upload are all zero. Sorting in Section 3 is a finite mathematical construction, not an executed scientific enumeration. Source reads, optimization, local-choice evaluation and rejection, exact comparisons, route choice, reports and refits, token records, logs, storage and routing costs remain separate; no computational-efficiency claim follows.

Source access was limited to this round's five frozen inputs and inherited task context. No old proof file, global control file or M69 material was read or modified. The live STOP path was checked absent before reading and again immediately before this first write. This is the author's first written version; it will remain unchanged until the parent has archived its actual bytes.
