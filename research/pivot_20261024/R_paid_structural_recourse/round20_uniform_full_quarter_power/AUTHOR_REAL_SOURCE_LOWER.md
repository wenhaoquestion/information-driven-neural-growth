# R20 author appendix: a nondecaying relative value curve with a cheap complete history

Author /root/r20_real_source_lower. This is an author derivation, not an independent formal review. The frozen general positive and negative full-history endpoints are not proved here.

## 1. Two simultaneous conclusions on one genuine uniform source family

For every integer m>=8 and every 0<epsilon<=1/2, the explicit original uniform source D_(m,epsilon) below satisfies
\[
 \frac{U_k-H_0}{H_0}\ge\frac1{32},
 \qquad 2\le k\le\lfloor m/4\rfloor.                    \tag{1}
\]
Nevertheless it has one complete original (1+epsilon)-qualified physical history with
\[
 M_{\rm full}
 \le (m-2)(m-1)^2\,2^{-2^{m+1}}
 <m^3\,2^{-2^{m+1}}.                                  \tag{2}
\]
All prefix, entry, transition and repeated E fees are included in (2); it starts at one permitted free P2 and stops at N-1.

Equation (1) disproves every source-uniform relative original-value envelope b(k)H0 with b(k) tending to zero, including C H0/k^2. Equation (2) shows why this severe scalar-curve obstruction is not a full-history mass lower bound. This very family has full fee tending to zero as m grows. For any epsilon_m down to zero, its normalized infimum epsilon_m^(1/4) mu(D_(m,epsilon_m),epsilon_m) tends to zero, not infinity.

The earlier actual development original DEVELOPMENT_SOURCE_01.md established (1) for a wider-cluster version. It remains unchanged. The present narrowed family preserves that result and supplies the new complete physical upper witness.

## 2. Explicit finite source and original benchmark

Set J=m+2 and, for j=3,...,J, define
\[
 x_j=2^{-2^j},\quad
 n_j=2^{\,2^j-j},\quad
 \eta=\epsilon/2^J,\quad
 z_{j,\ell}=x_j\left(1+\frac{\eta\ell}{n_j+1}\right),
 \quad 1\le\ell\le n_j.
 \tag{3}
\]
Let N=sum_j n_j and give each of these N original atoms exactly mass 1/N. Their order is decreasing j, followed by increasing ell within a cluster. Since m>=8 and epsilon<=1/2, 0<eta<1/16. Put beta=17/16; each cluster lies strictly inside [x_j,beta x_j]. Also x_(j+1)=x_j^2 and beta x_j<1, so beta x_(j+1)<x_j. The original posterior list is therefore strictly ordered and lies in (0,1/2).

No other atomic problem is being declared physically equivalent to this one. Counts in (3) specify the uniform source directly; every atom is present and indivisible in all actual operations.

Write F=-h, and for a finite set A of original atoms let
\[
 J(A)=\sum_{z\in A}F(z)-|A|F(\bar z).
\]
The actual original TOTAL risk is
\[
 R(P)=H_0+\frac1N\sum_{C\in P}J(C),\qquad
 H_0=\frac1N\sum_{j,\ell}h(z_{j,\ell}).
 \tag{4}
\]
For disjoint subsets A_r of one cell C,
\[
 J(C)\ge\sum_rJ(A_r).                                 \tag{5}
\]
Indeed J(C)=sum_C D_F(z,mean_C); on each A_r this sum is at least its minimum over the report, namely J(A_r), while unused points contribute nonnegative divergence.

For clarity, original unrestricted at-most-k optima admit exact continuous representatives. Fix the reports of any optimum. Their Bernoulli cross-entropy losses are affine in the ordered posterior, and their lower-envelope assignment can be selected interval-valued. Refitting cannot increase risk. If fewer than k nonempty cells remain for k<=N, some cell has two distinct posterior values; splitting it strictly decreases risk by strict concavity, contradicting original optimality. Thus the continuous exact representative has the same original U_k. This argument does not redefine the benchmark.

## 3. Entropy scale and whole adjacent-cluster merge cost

The elementary bound h(z)<=z(log(1/z)+1), together with z in [x_j,beta x_j], gives
\[
 \sum_{\ell=1}^{n_j}h(z_{j,\ell})
 \le\beta(\log2+2^{-j})<2.
\]
Conversely h is increasing on the whole posterior range and h(x)>=x log(1/x), so
\[
 \sum_{\ell=1}^{n_j}h(z_{j,\ell})
 \ge n_jx_j\log(1/x_j)=\log2.
\]
Consequently
\[
 \frac{m\log2}{N}\le H_0\le\frac{2m}{N}.               \tag{6}
\]

Consider adjacent clusters j and j+1, with larger mean a and smaller mean b, counts A=n_j and B=n_(j+1). Their between-means Jensen excess is
\[
 W_F(a,b)=A F(a)+B F(b)
 -(A+B)F\left(\frac{Aa+Bb}{A+B}\right).
\]
The full union excess is at least this quantity, because within-cluster excesses are nonnegative. For a>b, its a derivative is positive and its b derivative is negative. Hence the minimum over the mean boxes occurs at a=x_j, b=beta x_(j+1), still with a>b.

The failure-coordinate contribution to W_F is nonnegative. For the success-coordinate contribution, put
\[
 S=Aa+Bb=(1+\beta/2)2^{-j}<1/4.
\]
Since A+B>=B=2^(2^(j+1)-j-1),
\[
 S\log((A+B)/S)
 \ge S2^{j+1}\log2-S\log(2+\beta).
\]
The two coordinate terms are
\[
 Aa\log a=-\log2,\qquad
 Bb\log b=-\beta\log2+\beta2^{-(j+1)}\log\beta.
\]
It follows that
\[
 \begin{aligned}
 W_{\rm success}
 &\ge \log2-S\log(2+\beta)
       +\beta2^{-(j+1)}\log\beta\\
 &>(1-2S)\log2>\tfrac12\log2>\tfrac14.
 \end{aligned}                                      \tag{7}
\]
Here 2+beta=49/16<4, beta>1 and log2>1/2. Thus merging the two whole actual adjacent clusters has unnormalized Jensen excess greater than 1/4. This is a true same-source bound, not an assigned independent interval cost.

## 4. Proof of the relative-curve plateau

Fix any actual continuous k-cell partition. An adjacent-cluster edge is good if neither endpoint cluster contains an interior cut and their separating gap is not cut. A cut inside one cluster spoils at most its two incident cluster edges; a cut between clusters spoils one. Since there are k-1 cuts, the number of good edges is at least
\[
 E\ge m-1-2(k-1)=m-2k+1.                              \tag{8}
\]
Both entire clusters of each good edge lie in one actual cell.

An edge subset of a path has a matching with at least half its edges: choose the larger alternating edge-color class. Thus good edges have a matching of size at least E/2. The matched cluster pairs are disjoint. Apply (5) within each actual cell and (7) to each selected pair:
\[
 R-H_0\ge\frac{m-2k+1}{8N}.                           \tag{9}
\]
For 2<=k<=floor(m/4), this is at least m/(16N), which by (6) is at least H0/32. The exact continuous representative argument from Section 2 applies (9) to the original U_k. This proves (1) against the original unrestricted at-most benchmark.

Choosing k=floor(m/4) shows that no source-uniform b(k) tending to zero can bound (U_k-H0)/H0. In particular k^2(U_k-H0)/H0 tends to infinity along this family. No numerical instance, partition enumeration or parameter scan is involved.

## 5. A mathematical collapsed comparison with a uniform risk error

For the rest of the proof define a comparison list y by replacing every z_(j,ell) with x_j while retaining its original index and mass 1/N. Let R^0(P), U_k^0 and H0^0 be the risks, original at-most optima and singleton entropy of that comparison list.

This is only a mathematical comparison. The actual history always acts on z, never collapses atoms, never resets reports to another benchmark and never inherits a free boundary from y.

For every deterministic partition P, continuous or not,
\[
 0\le R(P)-R^0(P)\le\delta,
 \qquad
 \delta=\frac{\eta L}{N}\sum_{j=3}^J2^{-j}
 <\frac{\epsilon\log2}{4N},
 \tag{10}
\]
where L=2^J log2.

To prove this, every actual coordinate increases from its comparison coordinate by an amount in [0,eta x_j]. Every cell mean therefore increases and stays inside [x_J,beta x_3], a subset of (0,1/2). On that whole interval,
\[
 0<h'(u)=\log((1-u)/u)\le\log(1/x_J)=L.
\]
The mean value inequality bounds a cell's risk change by L/N times the sum of its coordinate increments. Summing over any partition gives the bound independent of P. Finally n_jx_j=2^(-j), sum_(j=3)^J2^(-j)<1/4, and eta L=epsilon log2.

Taking minima in the pointwise lower inequality gives
\[
 U_k\ge U_k^0.                                       \tag{11}
\]
By (6), delta<epsilon H0/(4m), in particular delta<=epsilon H0<=epsilon U_k. The same monotonicity also gives H0>=H0^0.

For each 2<=k<=m, the comparison optimum U_k^0 has an exact continuous representative whose cuts are only between whole clusters. To prove this, use the affine-report lower-envelope assignment again, assigning all identical copies x_j to a single minimizing report. A continuous whole-cluster representative with at most k cells results after refitting. If fewer than k cells remain, because there are m distinct cluster values and k<=m, a cell contains two distinct values and a split at an intervening cluster seam strictly improves risk. Hence an exact k-cell optimum on cluster seams exists.

Choose one such comparison partition Q_k for each k=2,...,m. Evaluate these same original-index cuts on the actual source z. Equations (10)-(11) give
\[
 R(Q_k)\le U_k^0+\delta\le U_k+\delta
 \le(1+\epsilon)U_k.                                \tag{12}
\]
Thus every chosen actual output is qualified by the original actual U_k. The comparison source is not used as the reporting denominator.

## 6. One real complete history and its total fee

Choose actual Q_2 as the single permitted free initial P2. For each stage k->k+1 with 2<=k<=m-1, route its k-1 existing ordered permanent tokens to the first k-1 cuts of Q_(k+1). Move left-going tokens in increasing rank and right-going tokens in decreasing rank, omit zero moves, then perform the stage's single S at the last target seam.

This ordered route is legal. During a left move, an unmoved left neighbor is already to the left of its own target or a moved left neighbor sits at its smaller target; the right neighbor remains beyond the token's old position. For right moves in decreasing rank, the symmetric argument applies, including any already left-moved neighbor. Every target remains strictly between the current neighboring tokens. The final seam lies in the rightmost remaining cell. Each nontrivial move is a true adjacent E restoring the same token.

The first cluster in atom order is the dominant j=J cluster of n_J atoms. Every old and target cut is at a cluster seam, hence has index at least n_J. Every E moves between such seams and crosses no atom of this first cluster. Let
\[
 \beta_{\rm rest}=\frac{N-n_J}{N}.
\]
Each old token therefore costs at most beta_rest at every stage; repeated moves are still counted. The actual total through Q_m is at most
\[
 M_{2\to m}
 \le\left(\sum_{k=2}^{m-1}(k-1)\right)\beta_{\rm rest}
 =\frac{(m-2)(m-1)}2\,\beta_{\rm rest}.                \tag{13}
\]

At capacity m, Q_m separates all m clusters. Its comparison risk is exactly H0^0, so (10) gives
\[
 R(Q_m)\le H0^0+\delta\le H0+\epsilon H0.
\]
Thereafter perform one S inside any nonsingleton actual cell per stage until N-1, and no E. Actual risk never increases and remains at most (1+epsilon)H0<=(1+epsilon)U_k. This is the continuation of the same real Q_m, with its inherited tokens; no state is replaced.

Counts n_j are increasing in j. Thus
\[
 \beta_{\rm rest}
 \le\frac{(m-1)n_{J-1}}{n_J}
 =(m-1)2^{1-2^{J-1}}
 =(m-1)2^{1-2^{m+1}}.
\]
Combining with (13), and noting the ending has no E cost, proves (2).

This includes the entire history: the first part contributes m-2 S actions, the ending contributes N-1-m, so full S=N-3. Initial Q2 qualifies by (12). The exact comparison partitions used to choose later outputs have not been assumed nested; their actual E costs are paid in (13). All prefix and transition costs are included, and every later token recrossing is included by the stage sum.

## 7. Buffer lifecycle, actual reports and logical conclusion

Every nontrivial E precedes S. At a new stage capacity K, the completed state has q=K-1 cells. The prescribed one-buffer lifecycle has resident counts q,q+1,q+1,q,q-1,q,q, followed eventually by S to K. Therefore W<=K within the unchanged W<=K+1 allowance.

For each E on A|B report the actual old R, actual merged risk R-r(A)-r(B)+r(A union B), and actual resplit risk R-r(A)-r(B)+r(A')+r(B'). Buffer creation serves the old state; merge routing, releases and report preparation serve the real merged state; resplit serves the new state. S serves its old state until refinement commits and its refined state afterward. All later stage entries and transients use the original actual new-stage U_K, and initial P2 uses the actual U2. No additional transient ceiling or J constraint is introduced. Transactions and buffers are complete at each output. J is finite.

For every m and epsilon, (2) is an upper bound on the unchanged original all-history infimum, so the family cannot establish the frozen negative endpoint. In fact, for any epsilon_m down to zero, epsilon_m^(1/4)mu is bounded above by m^3 2^(-2^(m+1)), which tends to zero.

The plateau (1) therefore obstructs an unweighted count of absolute-error chords based on a universal relative value curve, but does not obstruct a mass-sensitive physical construction. The frozen general full-history quarter-power question still needs a joint risk-and-actual-mass theorem or a genuinely different all-history lower mechanism. This appendix supplies neither endpoint.

## 8. Development provenance and resources

The five frozen R20 inputs were read in full. No prior scientific file, old formal report, global control file or M70 material was read or edited by this author. The inherited discussion suggested examining the original relative curve; all analytic ingredients actually used here are proved in the text.

DEVELOPMENT_SOURCE_01.md is the unchanged actual first development original, 6918 bytes, SHA256 bc459c67af399a6bec1082452cdbc105dbe762614a62a08dfcd32750cc5d5fd0. Root confirmed it was archived from its actual bytes. It contains the wider-cluster plateau proof before the cheap complete-history construction was derived.

Scientific numerical/source-instance/candidate evaluations, executed enumeration and parameter scans, simulation, training, external search, installation, payment and upload are all zero. The symbolic finite source and comparison partitions are not executed datasets or numerical optimizations. Source reads, original/comparison optimum choice and rejection, precision, route selection, refitting, risk reports, token records, logs/storage and routing are separate costs. No efficient implementation or neural-training advantage is claimed.

The live STOP path was absent before reading and immediately before this write. Only the current R20 directory is written. This is the actual first write of this appendix; it is to remain unchanged until root has archived these exact bytes.
