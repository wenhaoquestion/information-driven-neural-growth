# R13 author note: an attempted logarithmic upper bound leads to a finite counterexample

P09-R13-ACCURACY-MASS-TRADEOFF. Participating author, not formal independent reviewer. The assigned direction was a logarithmic upper bound. The result below instead disproves that bound on an explicit family of uniform positive masses, which is a subclass of the frozen arbitrary-positive-mass domain.

## 1. Explicit source, accuracy, and conclusion

For every integer T>=3, set

\[
 N=200T^2,\qquad \delta=\frac1{100T^2},\qquad
 \varepsilon=\delta^4=\frac1{10^8T^8},\qquad m_i=\frac1N,
\]
\[
 x_i=\frac12+\frac\delta N\left(i-\frac{N+1}{2}\right)
 \quad(1\le i\le N).
 \tag{1}
\]

These are finite rational data with strictly ordered interior posteriors, N>=5, positive normalized masses, and 0<epsilon<=1/2. All logarithms are natural. Let U_k retain exactly its frozen meaning: the original unrestricted at-most-k TOTAL risk optimum. The accuracy epsilon in (1) is the output tolerance, whereas delta is the posterior spread parameter.

**Claim.** Every actual complete legal history sigma in the frozen class F_(1+epsilon) for (1) satisfies

\[
 \boxed{M(\sigma)\ge\frac{T-2}{10}.}
 \tag{2}
\]

The class is nonempty; Section 6 records an accepted actual exact-output witness. Consequently

\[
 \frac{\inf_{\sigma\in F_{1+\varepsilon}}M(\sigma)}
      {\ln(2/\varepsilon)}
 \ge
 \frac{T-2}{10[\ln(2\cdot10^8)+8\ln T]}
 \longrightarrow\infty.
 \tag{3}
\]

Thus no absolute C in the frozen logarithmic upper-bound question exists. This is not a lower bound for a selected algorithm or one exact history: the proof bounds every qualifying output at each capacity 2,...,T and then every legal connection between such outputs.

## 2. Finite Shannon formula for every interval output

The finite remainder estimate already used in R11 is recalled with its justification. For |t|<=1/20, define

\[
 \rho(t)=\ln2-2t^2-h(1/2+t).
\]

Because the function is even and its second derivative is 16t^2/(1-4t^2),

\[
 \rho(t)=\int_0^{|t|}(|t|-s)\frac{16s^2}{1-4s^2}\,ds,
 \qquad 0\le\rho(t)\le\frac{400}{297}t^4\le2t^4.
 \tag{4}
\]

For a continuous k-cell partition P, let n_1,...,n_k be its positive integer cell lengths and u_j=n_j/N. Its cell masses are exactly u_j and sum to one. All atom and cell posterior deviations from 1/2 have absolute value at most delta/2<1/20. Writing a_i=i-(N+1)/2 and c_A for its mean on an interval A, the finite identities

\[
 \sum_{i=1}^N a_i^2=\frac{N(N^2-1)}{12},\qquad
 \sum_{i\in A}(a_i-c_A)^2=\frac{n_A(n_A^2-1)}{12}
\]

give the exact TOTAL risk expression

\[
 \boxed{
 R(P)=\ln2-\frac{\delta^2}{6}
       +\frac{\delta^2}{6}\sum_{j=1}^k u_j^3-E(P),
 \qquad 0\le E(P)\le\frac{\delta^4}{8}.}
 \tag{5}
\]

Indeed E(P)=sum_A (n_A/N) rho(delta c_A/N), and (4) gives its displayed uniform bound. Formula (5) is an identity plus a bounded remainder at the finite parameters (1), not a limiting surrogate objective. The common baseline is retained in actual risks and in U_k.

## 3. Every qualifying output is close to its equal-width grid

Fix any 2<=k<=T and any continuous k-cell output P satisfying R(P)<=(1+epsilon)U_k. Consider merely as an offline comparator a balanced k-cell interval partition B: its lengths are floor(N/k) or ceil(N/k). Write its masses as 1/k+v_j. Then sum v_j=0 and |v_j|<=1/N. Since k<=N,

\[
 \sum_j(1/k+v_j)^3
 =\frac1{k^2}+\frac3k\sum_jv_j^2+\sum_jv_j^3
 \le\frac1{k^2}+\frac3{N^2}+\frac{k}{N^3}
 \le\frac1{k^2}+\frac4{N^2}.
 \tag{6}
\]

This comparator is feasible for the original U_k even though that optimum also allows noncontinuous cells. Since U_k<=R(B) and U_k<=ln2,

\[
 R(P)\le R(B)+\varepsilon\ln2.
\]

Using (5), E(B)>=0, E(P)<=delta^4/8, and ln2<1 gives

\[
 \begin{aligned}
 \Delta_k(P)&:=\sum_j u_j^3-\frac1{k^2}\\
 &\le\frac4{N^2}+\frac{6\varepsilon}{\delta^2}
                  +\frac34\delta^2
 <8\delta^2.
 \end{aligned}
 \tag{7}
\]

Here 4/N^2=delta^2 and epsilon=delta^4. No interval-optimum theorem, uniqueness assumption, or selected tie-breaking is required for this upper comparison with U_k.

Let c_j=sum_(i<=j)u_i be the actual mass-coordinate location of cut j, and a_j=j/k its ideal equal-width location. Put b_i=u_i-1/k. The exact cubic identity and positivity give

\[
 \Delta_k(P)=\sum_i (u_i-1/k)^2(u_i+2/k)
 \ge\frac2k\sum_i b_i^2.
 \tag{8}
\]

For each j, Cauchy--Schwarz yields

\[
 |c_j-a_j|=\left|\sum_{i\le j}b_i\right|
 \le\sum_i|b_i|
 \le\sqrt{k\sum_i b_i^2}
 \le k\sqrt{\Delta_k(P)/2}.
\]

Summing over the k-1 cuts, then using (7) and k<=T, proves the uniform stability bound

\[
 \boxed{
 A_k(P):=\sum_{j=1}^{k-1}|c_j-j/k|
 \le k^2\sqrt{\Delta_k(P)/2}
 <2k^2\delta\le\frac1{50}.}
 \tag{9}
\]

The ideal grids in (9) need not be original cut sites. They are comparison coordinates only; no physical rounding, insertion, or free boundary movement is asserted. This estimate applies to every allowed initial P2 and every allowed output at all the stated capacities, including geometries that are not exact optimizers.

## 4. Consecutive ideal grids force a fixed amount of transport

For ideal k-cell cuts a_j=j/k, 1<=j<=k-1, the nearest ideal (k+1)-cell cuts are j/(k+1) and (j+1)/(k+1). Their minimum distance is

\[
 \min_{1\le l\le k}\left|\frac jk-\frac l{k+1}\right|
 =\frac{\min(j,k-j)}{k(k+1)}.
\]

Hence, for every injection f from the k-1 old cut indices into the k new cut indices,

\[
 \sum_{j=1}^{k-1}\left|\frac jk-\frac{f(j)}{k+1}\right|
 \ge\frac1{k(k+1)}\sum_{j=1}^{k-1}\min(j,k-j)
 =\frac{\lfloor k^2/4\rfloor}{k(k+1)}
 \ge\frac16.
 \tag{10}
\]

The finite sum follows by the two parities of k. The final inequality follows from k(k-2)>=0 for even k and (k-3)(k+1)>=0 for odd k>=3 after multiplying by 12. Thus it holds for every integer k>=2, including k=2.

Let P,Q be any two qualifying actual outputs of capacities k,k+1, with 2<=k<T. Write their ordered actual cut coordinates as c_j and d_l. For any injective endpoint assignment f, the triangle inequality gives

\[
 \begin{aligned}
 \sum_j |c_j-d_{f(j)}|
 &\ge\sum_j\left|\frac jk-\frac{f(j)}{k+1}\right|
       -\sum_j|c_j-j/k|
       -\sum_j|d_{f(j)}-f(j)/(k+1)|\\
 &\ge\frac16-A_k(P)-A_{k+1}(Q)\\
 &>\frac16-\frac1{25}=\frac{19}{150}>\frac1{10}.
 \end{aligned}
 \tag{11}
\]

Injectivity is essential in the second line: the selected target-error terms are a subset of the total target errors, with no repeated term. No bound on a single target error is multiplied by the number of old tokens.

## 5. All permanent-token histories pay this cost

Fix an arbitrary actual complete legal sigma in F_(1+epsilon), and inspect the chronological part from its committed capacity-k output through its committed capacity-(k+1) output, for any 2<=k<T. Each of the k-1 tokens present at the first output must survive to a distinct target cut at the second output. Thus the actual permanent identities give an injective assignment f of exactly the kind in (11).

On this source an E moving a token from cut index b to d pays |b-d|/N, exactly the absolute difference of its mass coordinates. All its E fees during this part of the history sum to at least the absolute difference between its initial and final coordinates, by total variation. Arbitrary repetitions, returns, early preparation, S/E ordering, temporary merged serving states, and additional moves of newly born tokens cannot reduce that sum. An E is charged to its unique moved token, so summing these bounds over the distinct old tokens does not double-count an E fee.

Therefore this chronological part of sigma pays more than 1/10 by (11). The T-2 parts for k=2,...,T-1 are disjoint; all output transactions are closed by the frozen protocol. All remaining E costs are nonnegative. Summing proves (2). Every eligible free P2 is covered by (9), so there is no favorable initial placement exception. No favorable choice of output sequence is excluded. The proof uses no J restriction and imposes no additional transient-risk or residency constraint; it therefore applies throughout the full specified W<=K+1 class.

## 6. Nonemptiness, full physical scope, and reporting

The accepted exact-output interval existence and fixed-current R6 transport theorem show that the class here is nonempty. Choose one actual exact original interval P2 for free. At each capacity k->k+1, R6 selects an exact target from that fixed current output with an ordered injection of cost at most (1-2/N)/2. A minimum injection has its sole unmatched target outside all old-token movement spans. Move old tokens by actual E in the accepted right-movers-right-to-left, then left-movers-left-to-right order, and perform the one S at the unmatched target. Repeat through N-1. Each chosen target becomes the next actual state, every permanent token survives, and the construction has exactly N-3 splits. It has finite cost, satisfies all outputs exactly, and W<=K. Thus it is an actual member of F_(1+epsilon), not merely a formal infimum or a sequence of incompatible endpoints.

The lower bound did not restrict adversarial histories to this witness. As prescribed, every actual E has reports R(P), R(P^-)=R(P)-r(A)-r(B)+r(A union B), and R(P')=R(P)-r(A)-r(B)+r(A')+r(B'). Buffer creation serves P; true merged routing, old-cell releases and report preparation serve P^-; re-split commits P'. S serves its previous state until the refinement commits. At stage K all these states and the inherited stage-entry state use the original U_K, while initial P2 uses U2. The witness uses the standard one-buffer resident sequence and closes each transaction. The lower proof allows every other legal schedule satisfying the same rules.

The source in (1) preserves the positive internal atom entropy H0 and the original TOTAL denominator throughout. No compressed or surrogate U_k is used. Its ideal grids and balanced partitions are offline comparison objects only.

## 7. Development, novelty, and resource scope

The initial proposed upper-bound direction was to improve R12's fixed safe-tail/anchor construction by hierarchical accuracy refinement. No valid such logarithmic proof was obtained. The concrete obstruction found instead is quantitative stability of every approximate output near a consecutive ideal grid, with a tolerance that remains positive and scales only polynomially in T. An initial informal estimate understated how cheap low-frequency boundary errors can be; the rigorous argument deliberately uses the weaker total-error estimate k^2 sqrt(Delta/2) in (9). No claim relies on the stronger informal estimate.

The analytic Shannon remainder and elementary interval moment identities are R11 dependencies, and the permanence/variation principle is the previously accepted corridor method. What is new for this question is (7)--(11): no exact-output rigidity or tiny finite strict-gap inheritance is used. In particular N=200T^2 rather than a factorial divisibility construction, every capacity from 2 to T is constrained, and log(1/epsilon)=O(log T) while the unavoidable mass is Omega(T). R12's accepted factor-two result and its arbitrary-mass scope clarification are unaffected. No general J bound is claimed.

Read dependencies: R13 QUESTION.md, OPERATION_PROTOCOL.md, QUALITY_ADDENDUM.md, DISPATCH.json and DISPATCH_MESSAGE.md; R12 COORDINATOR_ACCEPTANCE.md and THEORY.md; R6 THEORY.md; R11 THEORY.md. The live research/continuous_20261012/STOP.json was checked before work and before this write and was absent. No prior delivery or frozen input was edited.

Scientific numerical evaluations, enumeration, scans, sampling, training, external searching, installations, payments, and uploads are zero. Only file reads and this author-note write were performed. Source access, precision, prefix statistics, exact optimum and injection selection for the nonempty witness, rejected candidates, physical routing writes, reports, token records, logs, and storage remain separate costs; the counterexample is an existence-level mathematical conclusion, not an executable optimizer or a statement about neural-network gains. This is an author development note and does not count as the one permitted formal independent review.
