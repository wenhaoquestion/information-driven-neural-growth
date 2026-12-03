# Independent skeptical review A: quartet hierarchy claims

Date: 2026-09-13. Read the strengthened Shannon core in `research/agent_b.md` and all of `research/stochastic_audit.md`. Independently checked the asymptotic expansions, finite enumeration, stochastic simulation argument, and the proposed source-mass upper bound. This is a mathematical review, not a proof of novelty or journal suitability.

## Outcome

No material mathematical counterexample or false step was found in the strengthened deterministic and stochastic quartet claims under their stated information model. The proposed upper bound `14(2+log(1/gamma))` is valid and admits an immediate improvement to

\[
10\bigl(2+\log(1/\gamma)\bigr).
\]

Here gamma is the least source-state probability, the source has four states, and the target alphabet is any finite size. No posterior floor is needed; conditional label probabilities may be zero. The proof below explicitly checks those boundary cases.

The primary substantive caveats are: hard alphabet budgets, Markov refinement through the finer representation, comparison using separately optimal flat encoders at each capacity, and multiplicative rather than fixed-scale absolute risk. The stochastic upper bound is asymptotic, not an exact finite-parameter optimizer. The general convex-generator extension is an excess-risk statement, unlike the strengthened Shannon core.

## 1. Source-mass upper bound: checked and strengthened

Let source probabilities be w_i>0, i=1,...,4, with sum one and gamma=min_i w_i. Write p_i for the conditional target distribution and u_i=(sqrt(p_i(y)))_y. For a source partition P, let

\[
D(P)=\sum_{C\in P}\sum_{i\in C}w_i D_{\rm KL}(p_i\Vert q_C),
\qquad q_C=\frac{\sum_{i\in C}w_i p_i}{W_C},\quad W_C=\sum_{i\in C}w_i,
\]
\[
V(P)=\sum_{C\in P}\sum_{i\in C}w_i\|u_i-\bar u_C\|_2^2,
\qquad \bar u_C=\frac{\sum_{i\in C}w_i u_i}{W_C}.
\]

### 1.1 Uniform comparison of KL and Euclidean costs

For all i in C and all target coordinates with q_C(y)>0,

\[
\frac{p_i(y)}{q_C(y)}\le\frac{W_C}{w_i}\le\frac1\gamma.
\]

A target coordinate with q_C(y)=0 has p_i(y)=0 for every i in C and contributes zero, so no posterior positivity assumption is hidden here.

Set M=1/gamma and C_gamma=2+log M. For t in [0,M],

\[
(\sqrt t-1)^2\le t\log t-t+1
\le C_\gamma(\sqrt t-1)^2.
\tag{1}
\]

For the lower bound, subtract the left side, substitute z=sqrt(t), and obtain `2z(z log z-z+1)>=0`, including z=0 by continuity. For the upper bound put g(z)=2z^2 log z-z^2+1. It satisfies g(1)=g'(1)=0 and g''(z)=4+4log z. If 1<=z<=sqrt(M), then g''<=4+2log M, giving the upper bound by the integral Taylor formula. If 0<z<=1, integrate backwards from 1: `g(z)=integral_z^1 (s-z)g''(s) ds <=2(1-z)^2`. The z=0 endpoint follows by continuity; the logarithmic singularity of g'' is integrable.

Applying (1) coordinatewise gives, for each source point,

\[
\|u_i-\sqrt{q_C}\|^2\le D_{\rm KL}(p_i\Vert q_C)
\le C_\gamma\|u_i-\sqrt{q_C}\|^2.
\]

The Euclidean variance decomposition gives

\[
\sum_{i\in C}w_i\|u_i-\sqrt{q_C}\|^2
=V_C+W_C\|\bar u_C-\sqrt{q_C}\|^2\ge V_C.
\]

By coordinatewise Jensen, sqrt(q_C)>=bar(u_C)>=0. Since ||u_i||^2=1 and ||sqrt(q_C)||^2=1,

\[
\sum_{i\in C}w_i\|u_i-\sqrt{q_C}\|^2
=2W_C[1-\langle\sqrt{q_C},\bar u_C\rangle]
\le2W_C[1-\|\bar u_C\|^2]=2V_C.
\]

Summing therefore proves

\[
V(P)\le D(P)\le2C_\gamma V(P).
\tag{2}
\]

### 1.2 A weighted four-point Euclidean hierarchy with factor five

For two distinct source indices define

\[
s_{ij}=\frac{w_iw_j}{w_i+w_j}\|u_i-u_j\|^2,
\qquad s_* = \min_{i<j}s_{ij}.
\]

Choose a minimizing pair (i,j); merging it produces an optimal three-cell Euclidean partition, of cost V_3^*=s_*.

**Useful strengthening.** Every m-point weighted cluster has cost at least (m-1)s_*. Indeed,

\[
V_C=\frac1{W_C}\sum_{a<b\in C}w_aw_b\|u_a-u_b\|^2
\ge\frac{s_*}{W_C}\sum_{a<b\in C}(w_a+w_b)
=(m-1)s_*.
\]

Therefore every two-cell partition of four points has cost at least 2s_*, so V_2^*>=2s_*. This is the source of the improved constant.

Take an optimal two-cell Euclidean partition. If it already puts i,j together, use it. Otherwise relabel so w_i<=w_j and move i into j's cluster. Evaluating the modified assignment at the old cluster centers, rather than its new optimal centers, gives an upper bound. If c_j denotes the old center of j's cluster,

\[
V(\text{modified})
\le V_2^*+w_i\|u_i-c_j\|^2
\le V_2^*+2w_i\|u_i-u_j\|^2+2w_i\|u_j-c_j\|^2
\le3V_2^*+4s_*
\le5V_2^*.
\tag{3}
\]

The penultimate inequality uses w_i<=w_j, so the last residual term is at most 2V_2^*, and `w_i||u_i-u_j||^2=((w_i+w_j)/w_j)s_*<=2s_*`. Discarding i's old nonnegative residual cost is legitimate.

If moving i empties its original cluster, the assignment has one cluster. Split off either of the two source indices other than i,j as a singleton. This restores exactly two clusters, keeps i,j together, and cannot increase Euclidean SSE. Thus the resulting two-cell partition coarsens the chosen three-cell partition. Add singleton and one-cell endpoints to obtain a complete hierarchy.

The argument also covers s_*=0 and V_2^*=0: it is a collection of inequalities, not divisions by possibly zero quantities.

### 1.3 Transfer to total log loss

Using the hierarchy above and (2),

\[
D(H_2)\le2C_\gamma V(H_2)\le10C_\gamma V_2^*
\le10C_\gamma D_2^*,
\]
\[
D(H_3)\le2C_\gamma V_3^*\le2C_\gamma D_3^*.
\]

The first and fourth levels are exact. Adding the common nonnegative baseline H(Y|X) preserves every factor >=1: `B+D(H_k)<=A(B+D_k^*)`. Consequently a deterministic hierarchy, hence also an admissible stochastic hierarchy, satisfies

\[
H(Y\mid H_k(X))\le10\bigl(2+\log(1/\gamma)\bigr)R_k^*
\quad\text{for every capacity }k=1,2,3,4.
\]

Writing this as an inequality rather than a ratio avoids 0/0 when some optimal risks vanish. The flat stochastic and deterministic benchmarks coincide, as independently checked below.

**Interpretation:** in a fixed four-state source model, arbitrarily small posterior probabilities alone cannot force an unbounded hierarchy factor while gamma stays bounded below. The lower family has gamma=e^{-L}; the proved lower order sqrt(log(1/gamma)) and this upper order log(1/gamma) leave a real gap. No sharp dependence on gamma has been proved.

## 2. Strengthened deterministic quartet: explicit checks

The lower family uses w=e^{-L}, e=w^2, d=sqrt(log(2)/L), c=(1-2w)/2 and posterior probabilities (e,d,1-d,1-e). For sufficiently large L all source and conditional target probabilities are strictly positive and d<1/2.

I independently recomputed the delicate near-pair expansion. Its mass is c+w=1/2 exactly and its positive-label mass is ce+wd. Its posterior is `2wd+(1-2w)w^2`. Replacing this by 2wd produces an entropy error O(w^2 L). The small-x entropy expansion then gives

\[
a=wd[L-\log(2d)+1]-wh(d)+O(w^2L)
=wd[L-\log2]+O(wd^2+w^2L)\sim wdL.
\]

Both the `d log(1/d)` and linear d terms cancel; missing this cancellation would corrupt a lower-order term but does not occur in the draft.

The same calculation gives b~wL. The rare pair has r=2w(log2-h(d))~2w log2. A triple with one anchor and both rare states has mass c+2w and positive-label mass ce+w, yielding t~wL. The anchor pair q tends to log2, and the anchor-containing triple u satisfies `q<=u<=q+w log2`, so u tends to log2.

The irreducible baseline is `H0=2c h(w^2)+2w h(d)=o(w)`. This is essential: the earlier parameterization in the research record did not justify unbounded total-risk ratios. The revised one does, since H0 is negligible even relative to the smallest nontrivial distortion r.

The exact partition lists were checked against all set-partition types: three-cell costs are a,a,b,b,r,q; two-cell costs are 2a,2b,q+r,t,t,u,u. For all sufficiently large L the unique flat optima have costs 2a and r. The near-first and rare-first hierarchy cases exhaust the Pareto possibilities, giving exact eventual factor `min(A,T)` with `A=(H0+a)/(H0+r)` and `T=(H0+t)/(H0+2a)`. Both are asymptotic to sqrt(L)/(2sqrt(log2)).

## 3. Stochastic refinement: independent attempts to break the proof

### 3.1 Flat stochastic benchmark

The random table representation of an arbitrary channel is exact. Revealing its independently sampled table can reduce conditional entropy. Each revealed realization is a deterministic encoder with no more output states than the original channel. Averaging cannot beat the smallest deterministic risk. This proves flat stochastic encoders do not lower the hard-cardinality optimum. It does not claim the revealed table satisfies the original alphabet bound; its role is only to create a lower bound.

### 3.2 Coupled tables for a refinement channel

For channels Q(z3|x) and V(z2|z3), independent row tables R_x and S_z indeed satisfy
`P(R_x=z3,S_z3=z2)=Q(z3|x)V(z2|z3)`.
Thus the construction reproduces the joint distribution, not merely its marginals. Conditional on both tables, the two encoders are nested deterministic functions. The independence from (X,Y) needed for the conditional-risk identity is present.

I checked the potentially delicate completion step for at-most 3 and 2 outputs. Refine the fine partition to three blocks while retaining refinement of the original coarse partition. Two of the resulting blocks must share a coarse cell; merging them yields an exact two-block partition refining the original coarse partition. Its two capacities have risks no larger than before completion. This holds even if one or both original encoders are constant. There is no need for the completion to preserve the original fine labels, only their underlying partition order.

The coordinatewise Pareto domination by either (1,A) or (T,1) then gives the lower bound `(AT-1)/(A+T-2)`. The averaging is applied before taking the maximum; the stronger expectation of a pathwise maximum is a different criterion and is correctly distinguished in the draft.

### 3.3 Matching feasible stochastic upper construction

The explicit construction randomizes only the rare state V: with probability p it joins U and otherwise it joins the high anchor. The coarse map merges the low-anchor output with the rare-pair output. This uses exactly three fine and two coarse outputs and requires no decoder-visible seed.

For each fixed p in (0,1), I checked the positive- and negative-label masses. They give fine risk asymptotic to `(1-p)wdL` and coarse risk asymptotic to `pwL`. Relative to their respective flat optima the ratios are `(1-p)M` and `pM`, where M=sqrt(L)/(2sqrt(log2)). The O(w) entropy of the mixed rare output is negligible because dL tends to infinity. Setting p=1/2 matches the lower bound asymptotically.

This establishes the coefficient `1/(4sqrt(log2))` for the stochastic minimax price. The statement must remain asymptotic: the construction need not attain the exact finite-L randomized-public-hierarchy value.

## 4. Remaining review conditions

1. Define the encoder model explicitly as `Y-X-Z3-Z2`. Allowing the coarse encoder fresh access to X would remove the proved restriction and invalidate the lower bound.
2. State hard output-state budgets, not Shannon-rate budgets; the flat deterministic reduction is specific to the former optimization.
3. The theorem is about total logarithmic risk, but all involved absolute risks tend to zero. Retain this quantitative limitation without weakening the valid multiplicative theorem.
4. The general proper-score extension should be labeled excess-risk only unless its baseline is separately controlled. Its arbitrary-generator proof requires choosing w sufficiently small; fixed w=e^2 is not justified from differentiability alone.
5. The source-mass upper bound should be stated for finite target alphabets (or with an explicitly defined measure-theoretic logarithmic scoring model). It is independent of their size. Countably infinite-label Shannon entropies may be infinite, so total-risk ratios require extra qualifications there.
6. Robustness is pointwise in L: strict gaps persist in an open neighborhood, but its radius may shrink rapidly. Compact-channel continuity argument in the stochastic draft is correct.
7. Four states are minimal because with <=3 source states there is only one nontrivial hard-cardinality level. This remains true for stochastic refinement since a deterministic optimal hierarchy is admissible.
8. None of these checks certifies novelty. Metric/Bregman hierarchical approximation literature must remain part of the separate novelty audit.

## 5. Independent computational challenge

Executed `.venv/bin/python research/main_review_checks.py`. The saved script uses seed 191733 and enumerates all 15 partitions for each of 2,000 random four-source instances, with target sizes 2 through 8, log-uniform source masses and posterior entries, and explicit zero posterior entries in one third of cases. Two further instances test identical posteriors and a deterministic constant target. All assertions passed for `V<=D<=2C_gamma V`, `2s_*<=V_2^*`, and the factor-five hierarchy bound. The largest observed forced-minimum-pair Euclidean factor was 1.11264184; the largest observed fraction of the KL upper bound was 0.43363040. These finite samples are not claimed to approximate worst-case constants. The configuration and worst observed witness are saved in `research/main_review_checks.json`.
