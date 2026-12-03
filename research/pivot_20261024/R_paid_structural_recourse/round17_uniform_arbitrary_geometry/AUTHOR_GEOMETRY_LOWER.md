# R17 participating author: atomic rigidity, its entropy budget, and a conditional physical suffix

Status: strict partial author contribution, not an independent formal review. The requested super-quarter-power all-history negative endpoint is **not proved**. No explicit source family with divergent normalized infimum is claimed. The results below are (i) a universal finite-source bound on adjacent merge costs and (ii) a conditional, actual quarter-power suffix construction for a specific atomic matching mechanism. They do not cover the whole history of an arbitrary source.

The live `research/continuous_20261012/STOP.json` was absent at the initial check and immediately before this first write. The root confirmed that absence is not a pause. Only this file is written by this author. Scientific numerical source evaluation, candidate evaluation, enumeration, scanning, simulation, training, external research, installation, paid work, and uploads are all zero. All calculations below are symbolic.

## 1. A universal finite entropy budget for large adjacent pair costs

Let the source be any original R17 source, with N equal masses and strictly increasing interior posteriors. Write

\[
\theta_i=\arcsin\sqrt{x_i},\qquad
w_i=\frac{2h((x_i+x_{i+1})/2)-h(x_i)-h(x_{i+1})}{N}
\quad(1\le i<N).
\tag{1}
\]

Thus w_i is exactly the increase above H0 from replacing the two singleton cells at i and i+1 by their pair. It is an original TOTAL-risk difference, not a compressed or continuous-source objective.

**Lemma 1.** If t distinct adjacent edges have w_i at least w, where t is an integer at least 2, then

\[
\boxed{\quad w\le \frac{8\pi^2 H_0}{t^3}.\quad}
\tag{2}
\]

Equivalently, the t-th largest adjacent pair cost obeys this bound. No bound of this form for t=1 is asserted.

Proof. For 0<a<b<1 put m=(a+b)/2, a=sin²α and b=sin²β. The Bernoulli identity and the elementary bound KL≤χ² give

\[
\begin{aligned}
J(a,b)&:=2h(m)-h(a)-h(b)\\
&=D(\operatorname{Bern}(a)\Vert\operatorname{Bern}(m))
 +D(\operatorname{Bern}(b)\Vert\operatorname{Bern}(m))\\
&\le\frac{(a-b)^2}{2m(1-m)}\\
&=\frac{2\sin^2(\alpha+\beta)\sin^2(\beta-\alpha)}
 {1-\cos^2(\alpha+\beta)\cos^2(\beta-\alpha)}
\le2(\beta-\alpha)^2.
\end{aligned}
\tag{3}
\]

The denominator in the penultimate expression is at least sin²(α+β). The KL inequality follows directly from log u≤u−1.

Every selected edge therefore has Fisher-angle gap at least

\[
\eta=\sqrt{Nw/2}.
\]

Order the selected edges by their left indices i₁<⋯<i_t. Select the t+1 actual atoms with indices i₁, i₁+1, i₂+1, …, i_t+1. They are distinct. Their angles y₀<⋯<y_t have each consecutive separation at least η, even when the selected edges are not consecutive. Hence

\[
y_j\ge j\eta,\qquad \pi/2-y_j\ge(t-j)\eta.
\tag{4}
\]

Put d(y)=min{y,π/2−y}. Concavity of entropy and the sine chord bound imply

\[
h(\sin^2y)\ge\min\{\sin^2y,\cos^2y\}
\ge\frac4{\pi^2}d(y)^2.
\tag{5}
\]

For every integer t≥2,

\[
\sum_{j=0}^{t}\min(j,t-j)^2\ge t^3/16.
\tag{6}
\]

For t=2r the sum is (2r³+r)/3; for t=2r+1 it is r(r+1)(2r+1)/3, which proves (6). Summing (5) over the selected actual atoms, using (4), and retaining their original weights gives

\[
H_0\ge\frac{\eta^2t^3}{4\pi^2N}
=\frac{wt^3}{8\pi^2}.
\]

This proves (2). It makes no assumption about a posterior endpoint distance, H0 floor, smoothness, divisibility, or an allowed-history choice.

The lemma controls a genuine atomic obstacle that a matching-based counterexample must overcome: many simultaneously large adjacent pairing costs consume the original entropy budget. It does not itself bound movement, nor does it identify optimal partitions at any capacity.

## 2. Exact weighted-path matching and a nested alternative

The following algebraic lemma is separated from its application to Shannon sources.

Take a path with 2L+2 vertices, so its 2L+1 edges can be indexed −L,…,L. Let the nonnegative edge weights be v_i=v_−i. Assume

\[
\Delta_j:=v_j-v_{j-1}\ge0,
\qquad \Delta_{j+1}\ge\Delta_j
\quad(1\le j<L).
\tag{7}
\]

A q-matching is a set of q edge indices whose consecutive differences are at least 2. For 1≤q≤L define

\[
A_q=\{-q+1,-q+3,\ldots,q-1\}.
\tag{8}
\]

**Lemma 2.** A_q is a minimum-weight q-matching. There is also one nested family B₁⊂⋯⊂B_L obtained by taking the q edges nearest zero among the even edges, breaking the distance tie in favor of the positive edge. Explicitly,

\[
\begin{aligned}
B_{2r+1}&=\{-2r,-2r+2,\ldots,2r\}=A_{2r+1},\\
B_{2r}&=\{-2r+2,-2r+4,\ldots,2r\}.
\end{aligned}
\tag{9}
\]

All these indices lie in [−L,L] because q≤L. For even q the excess of B_q over A_q is

\[
D_q=\sum_{j=1}^{q/2}(\Delta_{2j}-\Delta_{2j-1}),
\qquad 0\le D_q\le\Delta_q.
\tag{10}
\]

For odd q it is zero.

Proof of optimality. Interpolate the weights linearly to an even convex function f on [−L,L]. For any q-matching e₁<⋯<e_q put a_j=2j−q−1 and z_j=e_j−a_j. The separation condition gives z₁≤⋯≤z_q. Choose subgradients g_j of f at a_j symmetrically, with g_{q+1−j}=−g_j; if a_j=0 choose g_j=0. Convexity gives

\[
\sum_jf(e_j)-\sum_jf(a_j)\ge\sum_jg_jz_j.
\]

Each symmetric pair on the right is g_{q+1−j}(z_{q+1−j}−z_j)≥0. This proves optimality. The candidate points are interior to [−L,L], so no endpoint subgradient issue occurs. Formula (9) directly proves nesting. Subtraction of the two costs for q=2r gives

\[
v_0+2\sum_{j=1}^{r-1}v_{2j}+v_{2r}
-2\sum_{j=1}^{r}v_{2j-1}
=\sum_{j=1}^{r}(\Delta_{2j}-\Delta_{2j-1}).
\]

Its nonnegativity follows from (7). These disjoint increments of the monotone sequence Δ sum to at most Δ_q−Δ₁≤Δ_q, proving (10).

In particular, for the abstract weights v_i=b+ci² with b,c≥0, the exact central matching changes edge parity at every q, whereas B_q has excess exactly qc for even q and zero for odd q. The fixed-parity alternatives are nested across all q. No claim that arbitrary independently prescribed weights b+ci² are exact Shannon pair costs is made.

## 3. Conditional actual suffix theorem in the original protocol

Here all premises concern one original, finite Shannon source. Let N=2L+2, L≥2. Identify the edge between original atoms j and j+1 with index i=j−(L+1). Let v_i be its exact pair cost (1). Assume both of the following.

1. These actual costs satisfy symmetry and discrete convexity (7).
2. For every q=1,…,L, the **original unrestricted at-most-(N−q) optimum** U_(N−q) is attained by a contiguous partition consisting only of singleton cells and adjacent pair cells.

The second premise is substantive. It is not inferred from a surrogate matching problem, from large capacity alone, or from a restriction imposed on the original allowed class. A partition of that form with N−q cells has exactly q pairs. Thus under this premise, Lemma 2 yields the identity

\[
U_{N-q}=H_0+\sum_{i\in A_q}v_i.
\tag{11}
\]

Let P(A_q), P(B_q) denote the actual singleton/pair partitions. Their original risk difference is exactly D_q, with the odd-q convention above.

**Theorem 3.** Under these two premises and 0<ε≤1/2, there is one actual qualifying suffix containing every output capacity

\[
k=N-L,N-L+1,\ldots,N-1
\]

whose first output is exact and whose total actual moved mass is

\[
\boxed{\quad M_{\mathrm{suffix}}<5\varepsilon^{-1/4}.\quad}
\tag{12}
\]

It has exactly one S at each suffix stage, permanent ordered token identities, actual E merges and resplits, and W≤K. There is no bound here on the movement needed before the first suffix output.

### 3.1 Original-entropy control of the matching slope

For a given q put d=L−q+1. If d≥4, let r=floor(d/2). The nondecreasing increments imply

\[
\Delta_q\le\frac{v_{q+r}-v_q}{r}\le\frac{v_{q+r}}r.
\tag{13}
\]

The edges q+r,…,L are t=d−r distinct actual edges, each with cost at least v_(q+r). Here t≥d/2≥2 and r≥d/4. Apply Lemma 1 to obtain

\[
\Delta_q\le\frac{8\pi^2H_0}{t^3r}
\le\frac{256\pi^2H_0}{d^4}.
\tag{14}
\]

Choose

\[
T=\left\lceil4\sqrt\pi\,\varepsilon^{-1/4}\right\rceil.
\tag{15}
\]

Then T≥4. Whenever d≥T, (10) and (14) give

\[
R(P(B_q))-U_{N-q}=D_q\le\varepsilon H_0
\le\varepsilon U_{N-q}.
\tag{16}
\]

The exact finite H0 and the original TOTAL optimum occur in this comparison. No substitute benchmark is used.

### 3.2 One compatible sequence of outputs

If T>L, choose P(A_q) at all q=L,L−1,…,1. There are L−1<T suffix stages.

If T≤L, put q₀=L+1−T. Choose P(A_q) for q=L,…,q₀+1 and choose P(B_q) for q=q₀,…,1. Every exact output qualifies by (11); every B output qualifies by (16). This is a single specified sequence. Its B portion is nested because B_(q−1)⊂B_q. In the partition interpretation, deleting one selected pair edge means adding a cut inside that pair. It is exactly one S, all old cuts are retained, and its moved mass is zero.

### 3.3 Actual cost of an exact stage and the handoff

Consider P(A_q)→P(A_(q−1)). Within the edge interval [−q+1,q−1], the old actual boundaries are

\[
-q+2,-q+4,\ldots,q-2
\]

and the target actual boundaries are

\[
-q+1,-q+3,\ldots,q-1.
\]

Keep every exterior boundary fixed. Move each old interior token one edge to its left, processing from left to right, and insert the final unmatched target boundary at q−1 by S. Each target is strictly between its current neighbor tokens. Every move is an allowed E on adjacent cells, keeps the same token, crosses exactly one original atom, and costs 1/N. Hence this actual stage costs

\[
\frac{q-1}{N}<\frac12.
\tag{17}
\]

The old and new boundary lists refer to physical cuts; the selected matching edges are the absent cuts, not tokens that could be deleted for free.

At the unique handoff, if the target q₀ is odd, B_(q₀)=A_(q₀), so (17) applies. If q₀ is even, q₀+1 is odd and A_(q₀+1)=B_(q₀+1); nesting makes this handoff a pure S. Thus every paid stage in the sequence costs less than 1/2, and there are at most T−1 such stage positions. Consequently

\[
M_{\mathrm{suffix}}<T/2
\le2\sqrt\pi\,\varepsilon^{-1/4}+1/2
<5\varepsilon^{-1/4}.
\]

All E actions precede the unique S of their stage. With k complete cells and K=k+1, their one-buffer maximum is k+1=K; the final S also leaves K complete cells. At each actual E, the required reports are the original R(P), R(P⁻)=R(P)−r(A)−r(B)+r(A∪B), and R(P′). Buffer creation serves P, the merge and releases serve P⁻, and resplit commit serves P′. The stage entry and every service state use original U_K; the first suffix entry does not reset any denominator of the surrounding history. No extra transient bound or restriction on J has been introduced. Every transaction closes before an output.

This proves (12) for one actual suffix, including repeat-cost accounting. If the suffix is appended to a qualifying prefix, the first suffix partition must be reached with real paid actions. No such entry cost is silently included as free, and no whole-history upper bound is claimed here.

## 4. What this establishes and what remains missing

Lemma 1 is unconditional for every R17 source. Lemma 2 is an abstract finite matching theorem. Theorem 3 is a physical suffix theorem under two explicit original-source premises. It explains a concrete reason that globally alternating exact pair configurations need not yield a stronger all-approximate-history lower bound: most of that alternating sequence can be replaced by compatible nested outputs once their original entropy-normalized slope is below ε.

No explicit Shannon source satisfying both premises has been constructed or evaluated in this contribution. In particular, (7) is not assumed to follow merely from a symmetric posterior list, and the singleton/pair premise is not assumed to hold merely because k≥N/2. The theorem does not prohibit a negative construction using nonconvex costs, larger cells, multiple interacting regions, or difficult earlier capacities. It does not extend the pair-only condition to all optimal or all approximate outputs.

The required negative endpoint remains unproved: there is no family D_n, no associated ε_n↓0, and no lower bound covering every qualified free P2, every near-optimal output sequence, and every complete history that makes ε_n^(1/4)μ(D_n,ε_n) diverge. The results above cannot be substituted for such a family. Nor does the conditional suffix prove the universal positive endpoint.

## 5. Preserved development and rejected inferences

1. **Abrupt cardinality changes in a path matching.** The initial candidate was to make every change in pair count switch the preferred matching parity across a macroscopic interval. Exact central matchings of convex symmetric edge weights do have this behavior. The inference from exact parity switching to all-approximate-history movement was rejected: Lemma 2 provides one nested alternative sequence, and Theorem 3 pays for the short difficult part using the actual entropy budget. No exact-output trajectory is promoted to an all-output lower bound.

2. **A third-power objective gap did not establish a third-power movement threshold.** An adjacent pair cost can be of size N⁻³ on a macroscopic group of atoms, but the fixed-parity alternative is controlled by its increment Δ, not by the full pair cost. For quadratic abstract weights b+ci², the excess is qc. When weights remain of order N⁻³ over Θ(N) indices with a smooth convex profile, this is the fourth-power scale. The finite argument (13)–(16) avoids relying on that heuristic scale assertion.

3. **Alternating biases and rigid-window assumptions were not certified.** It was tempting to prescribe large parity biases at successive window sizes so that exact choices repeatedly flip with a larger margin. Such prescriptions must still be realized by a single ordered posterior list and must rule out local matching defects or a slightly wider active window. No such original-source proof was found. This idea is retained only as an abandoned candidate, not as a valid lower bound or a no-go theorem for nonconvex weights.

4. **Direct sums and endpoint bands were not counted independently.** Splitting the source into many local bands does not license giving each band the full global error budget, charging each its full mass, or treating block boundaries as free. The accepted R16 conditional allocation formula and continuous Fisher-density inequality already obstruct that bare calculation. No new multiscale source survived the required allocation and compatibility checks here.

5. **An independently rediscovered interpolation bound was not counted as new.** This author noticed that removing the sole gap separating x<1/2 from x≥1/2 permits interpolation of mass 1/N over the remaining Fisher gaps with interpolated entropy at most H0. Applying the accepted continuous inequality would bound N^(−3/5)Σ(Δθ)^(2/5) by 2(π/2)^(2/5)H0^(1/5). The root reported that the finite-transfer author already develops this same exact bound and handles its exceptional gap. This author therefore does not supply a duplicate proof or claim a new theorem from that rediscovery.

6. **R16 local birth smoothing remains binding counterpressure.** The accepted local surgery shows that an unsmoothed birth cost of order k⁻³ cannot by itself force a constant mass payment throughout the quarter-to-third-power capacity range. No new calculation here reverses that fact. No static potential, terminal count, action count, selected bad initial state, or selected exact path replaces actual cumulative M in any claimed result.

## 6. Exact content-read inventory, costs, and first-write boundary

The following eight files were read in full:

- `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/QUESTION.md`
- `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/OPERATION_PROTOCOL.md`
- `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/QUALITY_ADDENDUM.md`
- `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/DISPATCH.json`
- `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/DISPATCH_MESSAGE.md`
- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/COORDINATOR_ACCEPTANCE.md`
- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/AUTHOR_MULTISCALE_DYNAMICS.md`
- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/AUTHOR_STRONGER_LOWER.md`

Filename-only listings were made of the R17 directory and the R16 quarter-power directory. An initial attempted read of `round16_fisher_flat_schedule/COORDINATOR_ACCEPTANCE.md` failed because that path does not exist; its correct path was obtained from the frozen dispatch message. The live STOP reads returned ENOENT. No other mathematical source file or current-round coauthor manuscript was read. Root communications supplied collaboration observations and overlap information, not independent-review evidence.

All scientific numerical, source/candidate evaluation, enumeration, scan, simulation, training, external-search, installation, paid, and upload counts are zero. File access, analytic derivation, drafting, and digest calculation are separate administrative operations. The proposed existence arguments do not make source access, prefix statistics, optimum selection, candidate comparisons/rejections, precision, routes, refitting, risk reports, token records, routing writes, logs, or storage free. No efficient implementation, neural algorithm, or total-cost bound is asserted.

This is the first stable write. The author will report its actual SHA-256 and make no edit until the root has archived these actual bytes. Any later edit must preserve this development, including failed routes and exact scope boundaries.
