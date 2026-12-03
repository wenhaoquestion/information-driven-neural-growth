# R20 amortization development original 01

Author /root/r20_full_amortization. Actual early development record, retained without later rewriting. Pure analytic; no scientific numerical instance, scan, simulation or external operation was executed.

## Starting objective and conditional module

The full frozen question has no entropy floor and no unpaid prefix. A companion author is proving an uncapped fixed-current batch with actual mass at most 1/2 and every completed intermediate output under the original optimum endpoint chord. I do not independently certify that module here.

I first asked whether every source could satisfy a universal relative envelope
\[
 U_k-H_0\le C H_0/(k-1)^2.
\]
The endpoint-scale calculation below obstructs that approach. A second companion reports a stronger double-exponential plateau, to be proved in its own source appendix; thus even a universal vanishing relative envelope is not safe. Neither observation is a lower bound on all actual histories.

## Geometric-scale calculation developed before the stronger plateau report

At symbolic levels j=1,...,K let x_j=16^{-j} and multiplicity n_j=16^j, with total N=sum_j n_j. This is a temporary repeated-level comparison source, not yet the strict original family. Each n_j x_j equals one.

For one cell consisting of L consecutive whole levels p,...,q, the success-coordinate Jensen excess satisfies
\[
 J_{\rm success}
 =L\log\Bigl(\sum_{j=p}^q16^j\Bigr)-L\log L
  -(\log16)\sum_{j=p}^qj
 \ge \frac{\log16}{2}L(L-1)-L\log L.
\]
Using L<=2^{L-1} gives
\[
 J_{\rm success}\ge(\log2)L(L-1).
\]
For at most k whole-level cells, Cauchy gives a total at least
\[
 (\log2)(K^2/k-K).
\]
The full Bernoulli excess is no smaller, since its failure-coordinate Jensen part is nonnegative. Intrinsic entropy obeys
\[
 NH_0\le \sum_{j=1}^K(j\log16+1).
\]
This suggests normalized excess of order 1/k when K>=2k.

The remaining original-source details considered were: a repeated-level optimizer can be chosen to keep each level whole by minimizing a concave objective over its allocations; then perturb the actual uniform atoms within each level to
\[
 x_{j,r}=16^{-j}\left(1+\frac{r}{N^2(n_j+1)}\right),
 \qquad 1\le r\le n_j.
\]
These are strict distinct posteriors, ordered by reversing the level index. All reports stay in [16^{-K},1/8]. The derivative of h is bounded in absolute value by K log16 there, so every partition's risk and H0 change by at most (K log16)/(16N^2). A minimum over finitely many partitions inherits the same bound. This preserves a constant fraction of the preceding lower excess for K>=2k.

I did not need to promote this weaker construction to a final new claim after the companion supplied a stronger true-source plateau. It remains an actual derivation record, not an executed enumeration, and it gives no positive recourse lower bound.

## A complete source-dependent bound from the absolute Fisher envelope

The accepted actual-cell inequality from R17 THEORY Section 2 is
\[
 G(C)\le m(C)(\theta_{\max C}-\theta_{\min C})^2,
 \qquad \theta_i=\arcsin\sqrt{x_i}.
\]
It is also directly reproved in the final appendix. Partitioning [0,pi/2] into k equal intervals, ignoring empty bins and refining if necessary to exactly k original cells, gives
\[
 f_k:=U_k-H_0\le A/k^2,\qquad A=\pi^2/4.
\]
This is a comparison partition only; no free physical cut is installed.

Let delta=epsilon H0, alpha=delta^{-1/4}, and suppose the uncapped physical chord batch is available. The finite convex-chord argument yields, for even a,
\[
 d_a=f_a-f_{a+1}\le8A/a^3,\qquad
 m_{[a,\min(2a,N-1)]}\le1+\frac{2\sqrt A}{a\sqrt\delta}.
\]
Set
\[
 B=\sqrt A\,\alpha^2,\qquad
 T=2\left\lceil\frac{\sqrt5\,A^{1/4}}2\alpha\right\rceil.
\]
Pay every exact stage from the free exact P2 to min(T,N-1), costing at most (T-2)/2 when all are used. Then execute admissible dyadic chord batches until N-1 or an exact anchor at least B; after the latter, use only S. All endpoints are inherited in the same history.

With at most B/T bands and reciprocal-start sum at most 2/T, the complete fee is bounded by
\[
 M_{\rm full}
 \le\frac{T-2}{2}+\frac{5\sqrt A}{2T}\alpha^2
 <\sqrt5\,A^{1/4}\alpha
 =\sqrt{\frac{5\pi}{2}}(\epsilon H_0)^{-1/4}
 <3(\epsilon H_0)^{-1/4}.
\]
This pays the whole prefix; early termination only reduces the charge. It is still not the required universal C epsilon^{-1/4}, because H0 can vanish with the source. It supplies a complete bound on every fixed entropy-floor class once the uncapped batch is included, and identifies the remaining mass-versus-entropy issue.

## Read boundary at this development write

Read all five R20 frozen files. Read the bounded mathematical excerpt R17 THEORY.md Sections 2 through the beginning of Section 3 (via targeted text search and lines 18–110), for the actual-cell Fisher bound and entropy coefficient context. No M70 or global controls were accessed. Live STOP was absent before reading and before this write. Only this development file is written by this author so far.
