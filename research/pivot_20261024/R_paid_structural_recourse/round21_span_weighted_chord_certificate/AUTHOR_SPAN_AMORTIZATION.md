# R21 author appendix: stable exact cluster optima and a cheap span certificate

Author /root/r21_span_amortization. This is an author derivation, not an independent formal review. The universal R21 upper bound and the all-certificate lower alternative remain unproved.

## 1. Partial result on the plateau family

For every integer m>=8 and 0<epsilon<=1/2, there is an explicit finite original uniform source D_(m,epsilon), with strictly increasing interior binary posteriors, such that both
\[
 \frac{U_k-H_0}{H_0}\ge\frac1{32},
 \qquad 2\le k\le\lfloor m/4\rfloor,                 \tag{1}
\]
and
\[
 \inf_{\text{full R21 certificates}}\Lambda
 \le(m-2)(m-1)\,2^{-2^{m+1}}.                        \tag{2}
\]
The second statement uses the frozen exact-anchor certificate class, with its actual chain-span proxy. It is stronger than merely exhibiting a cheap physical history whose intermediate outputs are approximately optimal. In fact, every exact continuous optimum of D_(m,epsilon) at every capacity 2,...,m has only cluster-seam cuts. Therefore any permitted exact initial P2 can be used in a certificate with unit anchors 2,3,...,m; all allowed maximum-overlap exact targets, greatest-current-gain ties and cheaper-route ties along those anchors satisfy the upper bound.

The endpoint at m obeys the exact threshold U_m<=(1+epsilon)H0, so the permitted pure-S ending completes the same history through N-1. Every repeated span is counted in (2). No free cut, state replacement or different-path budget is used.

Consequently, for every choice epsilon_m down to zero,
\[
 \epsilon_m^{1/4}
 \inf_{\text{full R21 certificates}}\Lambda(D_{m,\epsilon_m})
 \longrightarrow0.                                 \tag{3}
\]
This family still defeats a source-uniform decaying relative-value envelope, but it cannot provide the frozen all-certificate negative endpoint. This is a family-specific result, not a universal C epsilon^(-1/4) bound.

## 2. Explicit original source

All logarithms are natural. Put J=m+2, and for j=3,...,J define
\[
 x_j=2^{-2^j},\qquad n_j=2^{2^j-j},\qquad
 N=\sum_{j=3}^J n_j,\qquad
 \Delta=x_{J-1}-x_J,\qquad \gamma=\frac{\Delta^2}{N^4}.
 \tag{4}
\]
Choose the explicit positive perturbation
\[
 \eta=\min\left\{\frac{\epsilon}{2^J},
                   \frac{\Delta^2}{N^3 2^J}\right\},
 \qquad
 z_{j,\ell}=x_j\left(1+\frac{\eta\ell}{n_j+1}\right),
 \quad 1\le\ell\le n_j.                             \tag{5}
\]
These N atoms, each of original mass 1/N, are ordered by decreasing j and then increasing ell. The source is defined directly by these counts; it is not obtained by declaring any weighted source physically equivalent to a replicated one.

Set beta=17/16. Since eta<1/16, each cluster lies in [x_j,beta x_j]. Moreover x_(j+1)=x_j^2 and beta x_j<1, so beta x_(j+1)<x_j. All original coordinates are distinct, strictly ordered and in (0,1/2). Also n_j>=32, hence N>=32m and m<N-1.

The original risk and benchmark are
\[
 R(P)=\frac1N\sum_{C\in P}|C|h(\bar z_C),\qquad
 H_0=\frac1N\sum_i h(z_i),\qquad
 U_k=\min_{P:\,|P|\le k}R(P),                       \tag{6}
\]
where the minimum in U_k is over all deterministic partitions, not only continuous ones.

For comparison only, retain the same original atom indices and masses and replace each z_(j,ell) by y_(j,ell)=x_j. Denote the corresponding quantities by R0, H0^0 and U0_k. This repeated-coordinate list is an analytic comparison, never an actual state on the physical route. No operation collapses its copies or inherits a boundary for free.

Because x-x^2 is increasing on (0,1/2), the adjacent differences x_j-x_(j+1) decrease with j. Thus Delta in (4) is the minimum separation between any two distinct comparison levels.

## 3. A quantitative gap for every comparison non-seam partition

We first prove a general elementary fact. Consider any sorted comparison list of N equally weighted atoms taking m distinct interior values, whose minimum distinct-value gap is Delta. For 2<=k<=m, every continuous partition P with exactly k nonempty cells and an interior cut inside a repeated-level cluster satisfies
\[
 R^0(P)\ge U_k^0+\frac{2\Delta^2}{N^4}.             \tag{7}
\]

Choose one such interior cut. Even if the same cluster is split across more than two cells, choose just the two cells adjacent to this cut. They can be written as A0 followed by t copies of a common value x, and n-t copies of x followed by B0, where t is an integer with 1<=t<=n-1. All values in A0 are <x and all values in B0 are >x. Hold the external cuts of this two-cell union fixed and vary the real allocation t in [0,n]. Endpoints that empty a cell are allowed as competitors after that cell is deleted, because U0_k is an at-most-k optimum.

Let F(t) be the sum of the two cells' unnormalized entropy risks. If A0 contains a>=1 atoms with coordinate sum S, its term is
\[
 f_A(t)=(a+t)h\left(\frac{S+tx}{a+t}\right),
 \qquad
 f_A''(t)=h''\left(\frac{S+tx}{a+t}\right)
              \frac{(ax-S)^2}{(a+t)^3}.             \tag{8}
\]
Since h''(u)=-1/[u(1-u)]<=-4, ax-S>=Delta and a+t<=N, this is at most -4Delta^2/N^3. The same bound holds for the B0 term if B0 is nonempty, after replacing its varying count by n-t. A pure-x cell contributes a linear function of its count; at count zero its risk is defined by the continuous value zero. All other second-derivative contributions are nonpositive.

If A0 or B0 is nonempty, set lambda=4Delta^2/N^3. Strong concavity on [0,n] gives
\[
 \begin{aligned}
 F(t)&\ge\frac{n-t}{n}F(0)+\frac{t}{n}F(n)
                  +\frac\lambda2t(n-t)\\
     &\ge\min\{F(0),F(n)\}+\frac{2\Delta^2}{N^3},
 \end{aligned}                                      \tag{9}
\]
where t(n-t)>=1 uses the actual integer allocation. An endpoint partition is a valid original-index competitor with at most k cells. Divide (9) by N to obtain (7).

If A0 and B0 are both empty, the adjacent cells are pure copies of x. Merge them at zero risk. There are now k-1<m cells, so at least one cell contains two distinct comparison levels. Split that cell at a seam between distinct levels. If the two parts have counts a,b>=1 and means u<v, then v-u>=Delta. Strong concavity of h gives the unnormalized decrease
\[
 (a+b)h\left(\frac{au+bv}{a+b}\right)-ah(u)-bh(v)
 \ge\frac{2ab}{a+b}(v-u)^2\ge\Delta^2.              \tag{10}
\]
The new partition has at most k cells. Its normalized improvement is at least Delta^2/N>=2Delta^2/N^4, since N>=2. This also proves (7).

The proof covers every interior cluster cut, every number of cells sharing a cluster and every exact-count k in the specified range. It does not select one favorable optimum or assume uniqueness. It is an analytic proof for arbitrary symbolic partitions, not an executed enumeration.

## 4. All actual exact optima through m remain on seams

First recall why comparison and actual unrestricted optima have continuous representatives. For fixed cell reports, Bernoulli cross-entropy is affine in the posterior. Its minimizing-report lower envelope can be assigned as ordered intervals. Assigning each posterior to a minimizing report and then refitting the reports cannot increase risk. For repeated comparison levels, all identical copies can be assigned to the same minimizing report, so the representative uses only cluster seams. If it has fewer than k cells when k<=m, a cell contains distinct levels and a seam split strictly decreases risk, contradicting optimality. Thus U0_k has an exact k-cell seam representative. For the actual strict list, the same argument gives an exact continuous representative for every k<=N. None of this changes the unrestricted original benchmark in (6).

For every deterministic partition P, its actual cell means increase from the comparison means and lie in [x_J,beta x_3], a subset of (0,1/2). Throughout this range,
\[
 0<h'(u)\le L=\log(1/x_J)=2^J\log2.
\]
Since each coordinate increases by at most eta x_j, the mean-value bound, summed over all cells, gives the partition-independent estimate
\[
 0\le R(P)-R^0(P)\le\delta,
 \qquad
 \delta=\frac{\eta L}{N}\sum_{j=3}^J n_jx_j
       =\frac{\eta L}{N}\sum_{j=3}^J2^{-j}
       <\min\left\{\frac{\epsilon\log2}{4N},
                    \frac{\gamma\log2}{4}\right\}.
 \tag{11}
\]
This holds also for noncontinuous partitions. Taking minima in its lower half, and evaluating a comparison optimum in its upper half, yields
\[
 U_k^0\le U_k\le U_k^0+\delta.                      \tag{12}
\]
For clarity, the entropy estimates on the actual source are
\[
 \frac{m\log2}{N}\le H_0\le\frac{2m}{N}.            \tag{13}
\]
Indeed each cluster contributes at least n_jx_j log(1/x_j)=log2 because h is increasing in this range. The upper bound h(z)<=z(log(1/z)+1) gives each cluster contribution at most beta(log2+2^(-j))<2. In particular (11) implies delta<epsilon H0 and delta<gamma/4.

Suppose an actual exact continuous k-cell optimum P, for 2<=k<=m, has an interior cluster cut. Equations (7), (11) and (12) imply
\[
 R(P)\ge R^0(P)\ge U_k^0+2\gamma
       >U_k^0+\delta\ge U_k,
\]
a contradiction. We have proved
\[
 \boxed{\text{Every exact continuous original optimum at every }2\le k\le m
        \text{ has only cluster-seam cuts.}}         \tag{14}
\]
This is the part needed for the R21 exact-anchor certificate. A near-optimal seam representative would not suffice.

## 5. The relative-value plateau is retained

The R20 plateau estimate required only the boxes [x_j,beta x_j], which remain valid under the smaller explicit eta in (5). A short verification is included to identify the same-source quantities.

Let F=-h and for a finite set A of actual atoms write
\[
 J(A)=\sum_{z\in A}F(z)-|A|F(\bar z).
\]
For disjoint subsets A_r of one cell C, the Bregman identity gives J(C)>=sum_r J(A_r): restrict the divergence sum for C to A_r and minimize its report at the mean of A_r. Also R(P)-H0=N^(-1)sum_C J(C).

For adjacent whole clusters j and j+1 of counts A=n_j and B=n_(j+1), their between-means Jensen excess is increasing in the larger mean and decreasing in the smaller mean. Its minimum over the boxes therefore occurs at a=x_j and b=beta x_(j+1). The failure-coordinate contribution to this Jensen excess is nonnegative. Put S=Aa+Bb=(1+beta/2)2^(-j)<1/4. The success-coordinate contribution obeys
\[
 \begin{aligned}
 Aa\log a+Bb\log b+S\log((A+B)/S)
 &\ge\log2-S\log(2+\beta)
                +\beta2^{-(j+1)}\log\beta\\
 &>(1-2S)\log2>\tfrac14.
 \end{aligned}                                      \tag{15}
\]
Here A+B>=B, log(2+beta)<2log2 and log2>1/2. Within-cluster Jensen terms are nonnegative, so the actual whole union has J>1/4.

In a continuous k-cell partition, call an adjacent-cluster edge good if neither endpoint cluster has an interior cut and their separating gap is uncut. A single cut spoils at most two edges, leaving at least m-2k+1 good edges. Alternating colors of the cluster path yield a matching containing at least half the good edges. Its pairs are disjoint and each lies entirely in one actual cell. Thus (15) and the subset inequality give
\[
 R(P)-H_0\ge\frac{m-2k+1}{8N}.                     \tag{16}
\]
For 2<=k<=floor(m/4) this is at least m/(16N), and (13) makes it at least H0/32. Apply the continuous-representative argument to the original unrestricted U_k to obtain (1). No comparison risk is used as the denominator in this statement.

## 6. One full exact-anchor certificate and its actual span sum

Start with any permitted free exact continuous P2. It has seam cuts by (14). Take anchors
\[
 2,3,\ldots,m.                                      \tag{17}
\]
At each batch a->a+1, retain the actual inherited exact P_a and choose an exact continuous target Q maximizing common cuts with it, as required. Every such Q has seam cuts by (14). Use the accepted R20 batch construction: split its changed cutword at every QQ, retain singleton-Q zero-span chains, run the greatest CURRENT marginal-gain chain order, and for each chain use its actual cheaper legal direction with the permanent-token E route followed by exactly one S. All permitted ties are allowed. We invoke the accepted batch lemma, not a replacement operation or a new proof of that lemma.

The multiplicative chord condition is automatic for each unit anchor interval: its only integer capacities are the exact endpoints, where the chord equals the corresponding original U. There is no extra uniform additive epsilon H0 chord requirement.

The first cluster in atom order is j=J and contains n_J atoms. Every seam cut has an original cut index at least n_J. Therefore every actual R20 chain span [q0,qr] in every batch lies in [n_J,N]. The chain spans in one batch have disjoint interiors, including the harmless zero spans of singleton-Q chains. Put beta_rest=(N-n_J)/N. The actual frozen proxy of this very batch satisfies
\[
 \Lambda_{a\to a+1}
   =\frac1{2N}\sum_{\text{its actual chains}}(q_r-q_0)
   \le\frac{N-n_J}{2N}=\frac{\beta_{\rm rest}}2.
 \tag{18}
\]
There are m-2 such batches. Repeated visits to the same atom-index interval in different batches are paid again in their respective terms, so
\[
 \Lambda_{2\to m}\le\frac{m-2}{2}\beta_{\rm rest}.
 \tag{19}
\]
The counts n_j increase with j, and
\[
 \beta_{\rm rest}
 \le\frac{(m-1)n_{J-1}}{n_J}
 =(m-1)2^{1-2^{J-1}}
 =(m-1)2^{1-2^{m+1}}.                               \tag{20}
\]
Combining (19)-(20) gives the upper bound in (2). This is a direct bound on the sum of actual certificate spans. It is not deduced by reversing the accepted one-way inequality M<=Lambda.

At capacity m, a seam partition with m nonempty cells must cut every cluster seam. Its comparison risk is H0^0, so by (11), H0^0<=H0 and delta<epsilon H0,
\[
 U_m\le H_0^0+\delta\le(1+\epsilon)H_0.             \tag{21}
\]
Only after this exact endpoint is reached do we append one actual S in a nonsingleton cell per stage to N-1. This pure-S ending has no E spans, never increases risk, and remains (1+epsilon)-qualified because original U_k>=H0. It continues the attained P_m with its actual tokens. Total S is
\[
 (m-2)+(N-1-m)=N-3.
\]
Thus (19) is already the full Lambda, and (2)-(3) follow.

The unchanged physical obligations are inherited from the accepted R20 batch at each step. Every nontrivial E is a true adjacent merge/resplit restoring its permanent ordered token before S. At the new stage capacity K, its current q=K-1 cells follow the resident-count lifecycle q,q+1,q+1,q,q-1,q,q, so W<=K within the allowed K+1 ceiling. Reports are the actual old, merged and resplit risks; S serves its old state until commit and its new state afterward. Later entry and transient reports use the original new-stage U_K, and initial P2 uses original U2. There is no extra transient ceiling or J bound. The pure-S tail has no E or transaction left open. Every original mass crossing, including repeated crossings, is part of the actual route and is bounded by its same-certificate Lambda via the accepted lemma.

## 7. What this says about span amortization

The scalar plateau (1) is compatible with exact-anchor span cost tending to zero because every endpoint's entire changing region lies outside the first dominant cluster. Unit anchors are sufficient; no delicate long-chord choice is needed here. The quantitative gap (7) is what makes that spatial confinement valid for all exact choices, rather than merely for convenient approximate partitions.

This argument does not supply entropy control of local exact-anchor spans for an arbitrary uniform source. In particular, it gives no source-uniform tradeoff between the number of required chords and the mass of their actual changed regions. The frozen universal C epsilon^(-1/4) assertion and the divergent all-certificate-family alternative both remain open in this appendix. The failed inference being excluded is only that a persistent relative value plateau, by itself, forces large R21 certificate span.

## 8. Actual development, prior reads and resources

The five frozen R21 files QUESTION.md, OPERATION_PROTOCOL.md, QUALITY_ADDENDUM.md, DISPATCH.json and DISPATCH_MESSAGE.md were read in full. The only prior scientific file actually read by this author was ../round20_uniform_full_quarter_power/AUTHOR_REAL_SOURCE_LOWER.md, completed in bounded parts after an initially truncated read. No prior formal report, other author appendix, global research control or M71 material was read or edited. Parent messages supplied the accepted R20 batch status and the finite-gap seam-stability suggestion; the explicit gap and all ingredients used here are proved above except for the accepted batch lemma.

DEVELOPMENT_SPAN_01.md is this author's actual early development original: 8149 bytes, SHA256 564658b8efcb9c2734f34074c090c3b75b9f9341e84da728397f8873910b04b4. Its byte count and digest were sent to root immediately after writing; it has not been revised. It records the explicit gap route before this standalone appendix was written.

Scientific numerical/source-instance/candidate evaluations, executed enumeration, parameter scans, simulation, training, external search, installation, payment and upload are all zero. Symbolic comparisons over arbitrary partitions do not constitute an executed partition search. Exact optimum choice is existential. Source reading, report selection/refitting, high precision, token records, logs/storage and routing remain separate costs; no efficient implementation or neural-training benefit is claimed.

The live STOP path was absent at intake and immediately before each write. Only the two authorized current-round author files were written. This is the actual first write of this appendix; root is to preserve its exact bytes before any later correction.
