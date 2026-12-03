# R20 development original 01: a true-source plateau obstructs a relative curve envelope

Author /root/r20_real_source_lower. This is an early actual development original, not a formal review or a full recourse endpoint. It is kept unchanged after first write.

## Claim and exact scope

There is no absolute function b(k) tending to zero such that
\[
 U_k-H_0\le b(k)H_0
\]
for every original finite uniform strictly ordered interior binary source and every eligible k. In particular the candidate universal envelope C H0/k^2 is false. This is an obstruction to that curve-based upper method, not a lower bound on actual E mass or on the frozen all-history infimum.

For every integer m>=8 the source below has
\[
 U_k-H_0\ge H_0/32,\qquad 2\le k\le\lfloor m/4\rfloor.
 \tag{1}
\]
Thus k=floor(m/4) grows without the relative excess tending to zero.

## Explicit finite source

For j=3,...,m+2 set
\[
 x_j=2^{-2^j},\qquad n_j=2^{\,2^j-j},\qquad
 z_{j,\ell}=x_j\left(1+\frac{\ell}{16(n_j+1)}\right),
 \quad 1\le\ell\le n_j.
 \tag{2}
\]
Let N=sum_j n_j and give every original atom mass 1/N. The ordered list uses decreasing j and then increasing ell. Set beta=17/16. Each cluster lies strictly inside [x_j,beta x_j], has distinct entries, and beta x_(j+1)<x_j because x_(j+1)=x_j^2 and beta x_j<1. Thus all N points are strictly ordered and interior. This is a directly specified uniform source, not an unweighted replication claimed equivalent to a different atomic model.

Write F=-h and, for a finite atom multiset A, its unnormalized Jensen excess
\[
 J(A)=\sum_{z\in A}F(z)-|A|F(\bar z).
\]
Actual TOTAL risk is H0+N^(-1)sum_cells J(cell). For pairwise disjoint subsets A_r of a cell C,
\[
 J(C)\ge\sum_rJ(A_r).
 \tag{3}
\]
Indeed J(C)=sum_C D_F(z,mean_C), and the sum on each A_r is at least its minimum over report values, which is J(A_r). The unused points contribute nonnegative divergence.

## Entropy bound

The elementary inequality h(z)<=z(log(1/z)+1) gives, on cluster j,
\[
 \sum_{\ell=1}^{n_j}h(z_{j,\ell})
 \le n_j\beta x_j(2^j\log2+1)
 =\beta(\log2+2^{-j})<2.
\]
Here log2<1 and 2^(-j)<=1/8 suffice. Consequently
\[
 0<H_0\le2m/N.
 \tag{4}
\]

## Every whole adjacent-cluster merge costs a constant

Let the adjacent clusters have larger location x_j and smaller location x_(j+1). Denote their actual means by a,b and their counts by A=n_j,B=n_(j+1). Between-means Jensen excess
\[
 W_F(a,b)=A F(a)+B F(b)-(A+B)F((Aa+Bb)/(A+B))
\]
is a lower bound for the Jensen excess of their union. Its partial derivative with respect to a is A(F'(a)-F'(mean))>0, and its partial derivative with respect to b is B(F'(b)-F'(mean))<0. Therefore its minimum over the permitted mean boxes occurs at
\[
 a=x_j,\qquad b=\beta x_{j+1}.
\]
This keeps a>b.

The failure-coordinate contribution of F(z)=z log z+(1-z)log(1-z) to W_F is nonnegative. It suffices to bound the success-coordinate contribution. Let
\[
 S=Aa+Bb=(1+\beta/2)2^{-j}.
\]
Then S<1/4 for j>=3. Since A+B>=B and B=2^(2^(j+1)-j-1),
\[
 S\log((A+B)/S)
 \ge S\,2^{j+1}\log2-S\log(2+\beta).
\]
Also
\[
 Aa\log a=-\log2,\qquad
 Bb\log b=-\beta\log2+\beta2^{-(j+1)}\log\beta.
\]
Combining these exact identities yields
\[
 \begin{split}
 W_{\rm success}
 &\ge \log2-S\log(2+\beta)
       +\beta2^{-(j+1)}\log\beta\\
 &> (1-2S)\log2>\tfrac12\log2>\tfrac14.
 \end{split}
 \tag{5}
\]
We used 2+beta=49/16<4, beta>1 and log2>1/2 (for example by integrating 1/t>1/2 on [1,2]). Hence the actual unnormalized Jensen excess of every whole adjacent cluster pair is greater than 1/4.

## Lower bound against every continuous k-cell partition

Take any continuous k-cell partition of the full original atom list. There are k-1 cuts. An intercluster adjacency is called good when neither incident cluster contains an interior cut and their separating gap is not cut. A cut inside a cluster spoils at most its two incident adjacencies; a cut at an intercluster gap spoils one. Thus at least
\[
 E\ge(m-1)-2(k-1)=m-2k+1
\]
adjacent-cluster edges are good.

Every good edge has its two entire clusters in one actual partition cell. The good edges form an edge subset of a path, hence have a matching of size at least E/2 (choose the larger of the alternating edge-color classes). The corresponding cluster pairs are disjoint. Apply (3) inside each actual cell and (5) on each selected pair. Every continuous k-cell partition has
\[
 R-H_0\ge\frac{m-2k+1}{8N}.
 \tag{6}
\]
For k<=m/4 this is at least m/(16N), which is at least H0/32 by (4).

The original unrestricted at-most-k U_k has an exact continuous representative. To see this without changing the benchmark, fix Bernoulli reports of an original optimum. Their cross-entropy losses are affine functions of the ordered posterior, and the lower-envelope assignment can be chosen interval-valued. Refit without increasing risk. If fewer than k cells remain, strict concavity and distinct posteriors allow a strict improving split until the exact count, contradicting optimality. Thus (6) applies to original U_k and proves (1). An arbitrary noncontinuous candidate cannot evade the inequality by changing the benchmark.

## Why this does not prove the R20 negative endpoint

Equation (1) is about the scalar original risk curve, not how far permanent tokens must move. The cluster counts are enormously unbalanced even though every original atom has equal mass: N is dominated by the smallest-posterior cluster. Rearrangements among the other clusters can have tiny original mass. A constant per-batch worst-case charge of 1/2 may therefore be grossly loose on this family. Nothing above proves a positive mass cost per necessary approximation epoch or forces repeated crossings of the dominant cluster.

The original full-history class is nonempty: choose exact continuous representatives at every capacity and use the ordinary ordered-token E route and one S per stage. This only proves finite feasibility and does not provide a divergent lower bound. The required all-P2/all-approximate-history normalized M lower bound remains absent.

## Provenance and resources

The five R20 frozen inputs were read in full. No prior scientific file, old review, global control or M70 material was read or edited by this author. The derivation uses only the original source definition and elementary analytic identities given here. The live STOP path was absent before reading and immediately before writing.

All scientific numerical/source/candidate evaluations, enumerations, scans, simulations, training and external search/install/payment/upload are zero. The finite source is a symbolic formula; no instance was generated or evaluated. Source reads, exact optimization and candidate rejection, precision, reports, route choices, logs/storage/routing remain separate costs.

This is the actual first-written development file. It must be archived from these bytes before any future change; it will otherwise remain unchanged.
