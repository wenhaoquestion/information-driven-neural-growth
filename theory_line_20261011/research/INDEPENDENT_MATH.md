# A sharp block-exchange obstruction to compression

Independent mathematical exploration, 2026-10-11. Status: complete elementary proofs below; numerical checks are separate evidence. No external originality claim. This is a finite-dictionary least-squares theorem about revision after a wide exact fit, not a theorem that a learner started from zero must reach that fit.

## 1. What the existing work rules out as a contribution

The Phase 5 claim/evidence ledger and novelty matrix already identify spectral births with corrective fitting as overlapping GECO, rank-one residual search, and threshold/model-selection arguments. Phase 6 gives no convergence theorem for factor Adam. I therefore examined a distinct question: does positive leave-one-unit-out contribution, even after exact refitting, certify that a fitted representation is globally compact? Can a monotone growth/deletion rule escape if it also permits small simultaneous exchanges?

The simple counterexample with old orthogonal atoms and one aggregate replacement is insufficient: a one-for-one swap preserves risk and creates removable old units. The construction below eliminates this escape for any prescribed bounded number of births, while all dictionaries visible to those moves have uniformly bounded condition numbers.

## 2. Model, exact observation interface, and resources

Work in a real Hilbert space. There is a fixed finite dictionary of unit-norm functions, and squared population risk is the squared Hilbert norm. For support S,

    R(S) = min_c ||y - sum_{a in S} c_a a||^2,
    J_lambda(S) = R(S) + lambda |S|.

The learner may query the exact, fully refitted risk of every admissible support. Thus its information is stronger than sample-based gradient or validation information. Coefficients may be signed and arbitrarily large. Width is the number of retained dictionary atoms; dictionary search and refit work are not claimed to be cheap. Growth appends a previously absent atom; deletion removes an atom. A block move may add at most b new atoms and delete arbitrarily many old atoms, followed by exact global coefficient refitting. The fixed-dictionary restriction is essential: unrestricted learned features could include y itself.

## 3. Construction

Fix integers m > n >= 2. Let e_1,...,e_m be orthonormal and v = (1/sqrt(m)) sum_i e_i. In an orthogonal (n-1)-dimensional space choose simplex vectors z_1,...,z_n with

    <z_j,z_k> = delta_jk - 1/n,       sum_j z_j = 0.

For example, take z_j = h_j - (1/n)sum_k h_k in an auxiliary copy of R^n. Define

    g_j = v/sqrt(n) + z_j,          y = sum_i e_i = sqrt(m) v.

The old family O={e_i} and new family G={g_j} are each orthonormal, and

    <e_i,g_j> = 1/sqrt(mn),
    y = sqrt(m/n) sum_j g_j.

Hence both the m-atom old representation and n-atom new representation fit exactly. Pairwise dictionary coherence is 1/sqrt(mn), arbitrarily small as m grows with n fixed. These are orthonormal families, not two complete orthonormal bases of the same ambient space.

## 4. Exact risk after every mixed-support refit

Let a=m-q old atoms remain and p new atoms be present, where 0<=q<=m and 0<=p<=n. Symmetry makes the refitted risk depend only on (q,p). For p<n,

    L(q,p) := R(S) = q*m*(n-p) / [m*(n-p) + p*q].             (1)

For p=n it is zero. In particular, L(0,p)=0 for every p, L(q,0)=q, and L(m,p)=m(1-p/n).

Proof. Project out the span of the retained old atoms. The remaining target is y_D=sum_{i deleted} e_i, of squared norm q. Each residualized new atom is

    h_j = (1/sqrt(mn)) y_D + z_j.

For p selected new atoms their Gram matrix and target correlations are

    H_p = I_p + [q/(mn)-1/n] 1_p 1_p^T,
    d = q/sqrt(mn) 1_p.

Its all-ones eigenvalue is (n-p)/n + pq/(mn)>0 for p<n. Orthogonal projection removes squared norm

    d^T H_p^{-1} d = p*q^2 / [m*(n-p)+pq].

Subtracting this from q proves (1). If p=n, all new atoms are available and represent y exactly. This proof includes all edge cases except the harmless all-old/all-new redundant singular design, whose risk is directly zero.

Normalized-target convention. For y=v, divide every displayed risk L by m and divide lambda by m when translating a penalty statement. In parent notation with a retained old and p retained new atoms, normalized risk is

    r(a,p) = (m-a)*(n-p)/(mn-ap),

away from a=m,p=n, where the directly defined risk is zero.

## 5. Sharp block-exchange stability theorem

Fix 1<=b<n and define

    theta_b = m*(n-b) / [n*(m-b)].                           (2)

For every 0<lambda<theta_b, the old support O is a strict local minimizer of J_lambda against every nonempty move that adds p<=b new atoms and deletes any q old atoms, with exact refitting. Yet G has zero risk and strictly smaller width, and

    J_lambda(O)/J_lambda(G) = m/n.

The ratio is unbounded as m grows. The threshold is sharp: at lambda=theta_b the move deleting all m old atoms and adding b new atoms ties O; for lambda>theta_b this move improves J_lambda.

Proof. The objective difference is

    Delta(q,p) = L(q,p) + lambda(p-q).                       (3)

If q<=p, it is positive for every nonempty move: for q=p>0, L>0 because p<n; for q<p, the penalty term is positive; for q=0<p, it equals lambda p. If q>p, the desired inequality is equivalent to lambda<L(q,p)/(q-p). For p=0 the ratio is one. For p>0 set A=m(n-p)>0. The logarithmic derivative with respect to real q>p of

    q*A / [(A+pq)(q-p)]

is

    1/q - p/(A+pq) - 1/(q-p)
      = -p/[q(q-p)] - p/(A+pq) < 0.

Thus its minimum over integer q<=m is attained at q=m. At that endpoint the ratio is m(n-p)/[n(m-p)], which strictly decreases with p because m>n. Its minimum over p<=b is exactly (2). At p=b,q=m equality and reversal give sharpness. No assumption about the quality of a proposal heuristic enters the result.

An explicit uniform positive gap is

    delta = min{lambda, 1-lambda,
                m*(1-b/n) - lambda*(m-b)}.                 (4)

It is the minimum of (3) over all nonempty admissible moves. To see this, for each fixed p>0, Delta is concave as a function of q, so its minimum over q in [0,m] occurs at q=0 or q=m. Minimize the former over p=1,...,b and the latter over the same set. For p=0, the minimum over q>=1 is 1-lambda. This yields (4).

## 6. Good conditioning of every admissible proposal design

For any a old atoms and p new atoms, the Gram matrix is

    [ I_a             c 1_a 1_p^T ]
    [ c 1_p 1_a^T     I_p        ],          c=1/sqrt(mn).

For a,p>0 its two nontrivial eigenvalues are 1 +/- sqrt(ap/(mn)); all other eigenvalues are one. Therefore every support with at most b new atoms, including the union of all old atoms and the whole proposed new block, has

    lambda_min >= 1-sqrt(b/n),
    kappa <= [1+sqrt(b/n)]/[1-sqrt(b/n)].                    (5)

Take n=2b and any fixed lambda<1/2. Then all admissible designs have condition number at most 3+2sqrt(2), theta_b>1/2, and the bad-to-compact width ratio m/(2b) is arbitrarily large. This refutes an explanation based only on ill-conditioned *allowed* refits. It does not give uniform conditioning of the dictionary union needed for the complete global replacement: O union G is necessarily dependent, since it has two exact representations of y.

## 7. Exact-fit paths require temporary redundant width

A support has zero risk if and only if it contains all of O or all of G. Indeed, (1) is positive whenever q>0 and p<n. Consider any path from O to G in which a step adds or deletes one dictionary atom and every intermediate refitted predictor retains zero risk. Before the first old atom is deleted, all n new atoms must already have been added. Hence the path reaches width m+n. Conversely, adding all n new atoms and then deleting all old atoms achieves this width and keeps risk zero. The sharp peak width is therefore m+n, or an overhead of n temporary atoms.

This statement permits weakly nonincreasing risk, not just strictly improving gates. It concerns atomic support moves. A simultaneous m-for-n replacement or a learned-feature deformation can bypass the intermediate supports. A resource-aware algorithm must account for which of these operations it actually implements.

## 8. Robustness and finite fitting

The strict gap is not a zero-measure tie. Let the target be y+e with ||e||<=eta, with dictionary unchanged. For any support S in the theorem,

    |[R_{y+e}(S)-R_{y+e}(O)] - [R_y(S)-R_y(O)]|
        <= 2 eta sqrt(R_y(S)) + eta^2
        <= 2 eta sqrt(m) + eta^2.                          (6)

Proof. Write Q_S=I-P_S. Expand ||Q_S(y+e)||^2 and use Q_O y=0. The cross term is bounded by 2eta||Q_S y||; the difference of the two squared error terms lies in [-eta^2,eta^2]. Thus if the right side of (6) is smaller than delta from (4), every allowed block move still strictly worsens J_lambda. Meanwhile the compact support G has perturbed risk at most eta^2, and J(O)-J(G)>=lambda(m-n)-eta^2. This is deterministic target perturbation, not a sample-complexity result.

For approximate risk queries with a uniform absolute error epsilon on O and all allowed successors, every empirical difference has error at most 2epsilon. Thus delta>2epsilon preserves every rejection. This is a deterministic implication only; no adaptive-data uniform bound is asserted.

Exact refitting supplies a lower bound on the risk achievable by any finite coefficient-fitting routine on the same successor support. Therefore limited post-action fitting cannot create a beneficial admissible move from the exact old fit. Conversely, if the current predictor is not at its support optimum, an observed apparent growth gain may include ordinary optimization progress; the theorem does not claim otherwise.

## 9. Interpretation and testable consequence

Every old atom has refitted deletion cost one. Every pure growth proposal has zero task-risk gain. Nevertheless a representation n/m as wide has identical risk. A protocol that defines useful capacity solely through one-unit deletion cost and residual-driven births cannot infer global compactness from these local observations. The missing object is coordinated substitutability, not a more accurate gradient estimate.

An executable experiment can instantiate this dictionary as fixed features and compare: (i) monotone one-unit growth/deletion, (ii) block exchanges of p births and arbitrary old deletions, and (iii) an exact-fit path with temporary width allowance. The transition occurs exactly at theta_b for the penalty rule, while a zero-risk atomic path requires peak width m+n. This is a stress test of a structural-action protocol, not evidence that the existing quadratic factor-Adam network obeys this dictionary model.

Starting from zero with the complete dictionary is an important limitation: each new g_j has squared target correlation m/n, exceeding the old atom correlation one. A competent global forward selector can therefore discover G immediately. The obstruction applies to revising an existing overwide representation (for example after new candidates become available), and does not establish failure from every small initialization or an inherent statistical/computational hardness result.

## 10. Closest literature checked and remaining priority risk

The dictionary construction is related to classical sparse-representation dependence and uncertainty principles. Elad and Bruckstein, *A Generalized Uncertainty Principle and Sparse Representation in Pairs of Bases* (IEEE TIT 2002), concerns coherence and uniqueness/recovery in unions of bases; the full primary PDF is available at https://freddy.cs.technion.ac.il/wp-content/uploads/2017/12/a-generalized-uncertainty-principle.pdf . Our families share one direction and saturate the product relation m*n=1/mu^2. This is not a new uncertainty principle, and the exact projection calculation should not be advertised as one.

Zhang, *Adaptive Forward-Backward Greedy Algorithm for Sparse Learning with Linear Models* (NIPS 2008), studies an adaptive forward/backward sparse learner and gives recovery guarantees under sparse-eigenvalue assumptions: https://papers.nips.cc/paper/2008/file/7380ad8a673226ae47fce7bff88e9c33-Paper.pdf . This already defeats a generic novelty claim for combining growth with pruning. Our result concerns the local revision landscape at a specified support; it is not a contradiction of a from-zero recovery theorem.

Fujii, *Approximation Guarantees of Local Search Algorithms via Localizability of Set Functions* (ICML 2020), is especially relevant to the novelty check: https://proceedings.mlr.press/v119/fujii20a/fujii20a.pdf . It derives local-search approximation results from restricted curvature. A fully load-bearing comparison still requires matching its support-union curvature assumptions and reward objective to the penalized residual-risk objective here. Good conditioning of allowed supports alone does not provide conditioning on O union G. No claim of novelty or contradiction is justified solely by (5).

Liu, Fujimaki, and Ye, *Forward-Backward Greedy Algorithms for General Convex Smooth Functions over A Cardinality Constraint* (ICML 2014), https://proceedings.mlr.press/v32/liub14.pdf , and Bahmani, Raj, and Boufounos, *Greedy Sparsity-Constrained Optimization* (JMLR 2013), https://www.jmlr.org/papers/v14/bahmani13a.html , are additional primary-source comparison targets. Their titles/abstracts were checked in this independent pass; detailed equivalence is not asserted.

The potentially useful research deliverable is the sharp closed-form exchange threshold and temporary-width/risk tradeoff for this explicit model, plus a protocol-level diagnostic. Independent novelty screening is still required before treating these as an original publishable theorem.

## 11. Executed checks

Run ` .venv/bin/python theory_line_20261011/research/check_exchange_obstruction.py ` from the project root. The script writes `exchange_obstruction_checks.json` beside itself. The executed run checked 942 mixed-support least-squares and Gram instances, 12 sharp thresholds using rational arithmetic, and 36 exact minimum-gap identities. Maximum floating-point discrepancies were 7.11e-15 for risk and 1.06e-15 for the smallest Gram eigenvalue; every check passed. Cases were (m,n)=(5,2),(8,4),(12,6),(31,4), with random selected subsets and a fixed seed. This is independent implementation evidence for the formulas, not proof or trained-network validation.

The existing environment reported arm64, 8 CPU cores, Python 3.12.14 and NumPy 2.3.5. The read-only `sysctl` memory query was blocked by the sandbox, and PyTorch was absent. The checks used small CPU arrays only and changed no environment or dependencies.
