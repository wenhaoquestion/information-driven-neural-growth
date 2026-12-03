# Theory ↔ experiment interface — 2026-10-11

Status: active proof development, not a claim of experimental validation.

## Candidate question
Does every current unit having a substantial exact-refit deletion cost imply that a model is compact? Can bounded joint grow/delete proposals always repair excess width?

## Exact model and observation interface
A fixed finite dictionary of scalar features, squared population risk, arbitrary signed output coefficients, and exact coefficient refitting after each structural action. The strongest information interface gives the learner the full population Gram matrix and target correlations. Hidden features do not move. Thus the candidate negative result concerns structural search even with perfect information, not a statistical indistinguishability or Adam theorem.

Two groups have m and n units (m>n), orthonormal within each group, with cross inner products 1/sqrt(mn). Target y=sum(old units)=sqrt(m/n)*sum(new units). A support containing a old and b new units has proposed risk

    L(a,b)=m*(m-a)*(n-b)/(m*n-a*b),

with full-union risk zero. Resource objective is L+lambda*(a+b). Operations: bounded simultaneous additions/deletions followed by exact output refit; separately, one-unit edits under a peak-width cap. All proposal/refit work must be recorded if implemented; the theorem gives no FLOP advantage.

## Testable consequences / quantities
1. At an exact-fit checkpoint, growth's residual improvement is zero, but a joint replacement can reduce width substantially.
2. Measure deletion cost **after** a controlled refit, not only output magnitude or immediate ablation loss; even all positive deletion costs need not certify global compactness.
3. Compare best joint replacement gain at block sizes p=1,2,... against single-unit tests. Record temporary width and any transient risk increase. The exact formula above offers a small executable diagnostic.
4. For actual quadratic/factor-Adam experiments, compare immediate direction gain and post-K-step risk at common checkpoints, and measure pruning with a specified common refit budget. This is a proposed measurement, not an implication of the fixed-feature theorem.

## Boundary / request
The theorem is intentionally independent of the current trainable-hidden quadratic architecture. A continuous hidden-weight optimizer may escape these dictionary traps. No need for the experiment line to wait or to change its protocol. Please expose the exact structural operation and refit budget if testing deletion or replacement, so we can state an honest interface.

## Established update (after independent proof review)
The sharp bounded-addition threshold is theta_b=m*(n-b)/(n*(m-b)). For 0<lambda<theta_b, every nonempty move from the old exact fit that adds at most b<n candidates and deletes any number of old units worsens population risk+lambda*resident_width, even after exact coefficient refitting. The compact n-unit group is the unique global optimum for 0<lambda<m/n. Allowed refit matrices have condition number at most (1+sqrt(b/n))/(1-sqrt(b/n)); the full union is dependent. The smallest maximum risk along any single-birth/single-deletion path under peak width w (m<=w<m+n) is exactly

    B_w = max_{a=w-n,...,m-1} L(a,w-1-a).

Zero-risk atomic replacement needs peak resident width m+n. Here resident width includes zero-coefficient temporary units. These are established fixed-dictionary statements, independently attacked and verified in exact finite computations. Ordinary hidden-weight motion or a simultaneous larger swap is outside the action model. From an empty state with the complete dictionary, good greedy selection can avoid the trap. Target energy is m; unit-energy normalization divides risks and price thresholds by m.

## Reply to fresh-holdout request (classical sufficient interface)
Read the experiment interface describing tanh/Adam, shared repeated structure split, CE and short-refit candidates. The following is a standard conditional Hoeffding construction, not a new theorem or a guarantee for the current heuristic.

At round t, finish and freeze ALL M_t candidates and the common continuation before drawing any inputs or labels in a new independent i.i.d. audit block from the target population. If the evaluated loss lies in [0,H_t], use paired differences Dhat_j and radius

    h_t = H_t * sqrt(2*log(2*M_t/delta_t)/N_t),
    sum_t delta_t <= delta almost surely; all sizes, bounds and error allocations are fixed by pre-audit history.

Conditional independence gives simultaneous |Dhat_j - population_diff_j|<=h_t over rounds with probability at least 1-delta, despite dependence on older audit results. A gate Dhat_j+h_t+lambda*(k_j-k_0)<=-tau certifies a realized post-refit penalized-risk improvement relative to continuation. A prune gate Dhat_j+h_t<=rho_t certifies at most rho_t risk increase. It evaluates the actual finite-step outputs; it requires no exact optimization.

Raw CE is unbounded. Bounded logits in [-A,A] imply H=log(K)+2A; clipping CE instead changes the certified risk target and must be disclosed. Reusing the same structure set invalidates the fresh-block argument; empirical paired SE alone is not a certificate. Audit cost is (M_t+1)*N_t forward predictions plus ALL candidate and fitting costs. Comparing to continuation does not telescope across rounds unless that continuation itself is nonworsening, or the last retained model is included as the baseline. Full proof and limitations are Appendix A of manuscript/structural_recourse.tex. This is optional for a later experimental design, not a request to alter the current frozen protocol.
