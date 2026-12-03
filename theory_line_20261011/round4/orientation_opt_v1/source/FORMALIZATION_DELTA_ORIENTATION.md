# R04 mathematical-source delta: fixed-subspace block orientation

This is a versioned addition to the frozen six-claim interface, not an edit of it. It records the three mathematical statements actually derived in the coordinator-requested bounded assessment. Their status is **paper-proved, independently mathematically reviewed, kernel formalization pending**. It does not claim novelty, numerical usefulness or completion of any broader learner/code source family.

Canonical source: `research/BLOCK_ORIENTATION_ASSESSMENT.md`, SHA-256 `bca8598d4277c1a8db5bb063111a7509de8cd1707376f475716e300def1f9d73`. Independent root review: `review/BLOCK_ORIENTATION_MATH_REVIEW.md`. Direct overlap and source citations: `research/BLOCK_ORIENTATION_PRIOR_ART.md`, SHA-256 `bb9762cf5460ab02132b127aeb718adefdf0c86875a21ac785d2e55d9cb6bbe4`.

The original `FORMALIZATION_INTERFACE.md` remains unchanged at SHA-256 `c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773`. Its complete tanh/mean-CE definitions, actual append convention, coordinate-local Adam states, finite-positive-epsilon domain and code correspondence remain prerequisites. The new block checks use that same frozen `round3/reference/code/controller.py`, SHA-256 `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe`. No formal registry, Lean source or paper file is written by this delta.

## R04-O1: equal initial clipping and old state; full derivative comparison

Source sections 1–3. On a nonempty finite batch define M=[X,1]^T(softmax(Z_old)−Y)/N. Append k zero-input tanh units with outgoing rows sD^T, where s>0 and D has k orthonormal columns in R^C. Fresh new m, second moments and ages are zero. A second branch uses sQ^T D^T for an orthogonal k-by-k Q, the same inherited valid old state, positive epsilon and clipping threshold, and the same nonnegative scalar rate. The old state allows arbitrary finite first moments, nonnegative second moments and nonnegative integer coordinate-local ages. Beta values are in [0,1).

Write G=sMD and alpha for the complete-gradient clipping multiplier, including the source norm floor. Conclusions: initial functions agree; newborn incoming gradients are G and GQ and outgoing gradients vanish; both complete norms and alpha agree; every old parameter, first/second moment and age after the first step agrees for every rate. If tau=epsilon/alpha, Phi_tau(A)=A/(abs(A)+tau), and F_tau(A)=sum A_ij^2/(abs(A_ij)+tau), the complete-step loss paths obey

    L_Q'(0) = -<g_old, B_old> - F_tau(GQ),
    (L_I - L_Q)'(0) = F_tau(GQ) - F_tau(G),

where B_old is the common normalized inherited Adam update. The exact old-coordinate cancellation is part of the claim, not a frozen-old assumption. The finite-update old state equality does not assert equal full losses at finite rates or equal subsequent trajectories.

Dependencies: actual network gradients and append bridge from R04-B1; orthogonal Frobenius invariance including the trained hidden-bias row; the full clipping formula; inherited-state Adam recursion/bias corrections; fresh-coordinate update; chain rule. Assuming desired clipping equality or old-update equality instead of deriving it closes only a conditional component.

## R04-O2: orthonormal-output block Hessian and Taylor remainder

Source section 5, equations (12)–(14). For the fixed-old-logit, fixed-output block loss with extra logits sD tanh(U^T x_aug), with the same orthonormal D and finite nonempty batch, set A_X=mean||x_aug||². The global Hessian operator norm in vectorized U is at most

    H_block = A_X [s²/2 + 4 sqrt(2) s/(3 sqrt(3))].

For the fresh-step path U=-eta Phi_tau(GQ), its absolute Taylor remainder about U=0 is at most H_block eta² ||Phi_tau(GQ)||_F² / 2. Epsilon and alpha are positive; eta≥0. This remainder freezes old logits and output directions. It is not a bound for arbitrary inherited moving old networks in O1.

Dependencies: explicit CE/tanh block Hessian; softmax covariance norm≤1/2; orthonormal output norm s; each output-column range≤sqrt(2)s; sup|tanh''|=4/(3sqrt(3)); finite averaging and integral Taylor remainder. The constants are derived, not supplied as an assumed smoothness certificate.

## R04-O3: same-subspace finite-step CE witness

Source sections 4–5. Reuse the exact R04-B3 three-class batch, inputs and old initialized network. Let D=[q1,q2], s=1, and Q=2^(-1/2)[[1,-1],[1,1]]. Then G has rows (2,0),(0,1),(0,0), and both full gradient norms equal sqrt(5). All old updates vanish in this specific valid initialization. The two orientations have equal outgoing subspace/scale/width but

    F_tau(GQ) = 4/(sqrt(2)+tau) + 1/(1/sqrt(2)+tau)
             > 4/(2+tau) + 1/(1+tau) = F_tau(G)

for every finite tau≥0, with zero interpreted as the continuous score limit. At actual epsilon1e-8, clip5 and eta .003, the complete ordinary-Adam step satisfies

    CE_after(SVD basis) - CE_after(rotated basis) > .003018.

Dependencies: actual residual realization/old-gradient-zero proof in B3; O1; O2 with A_X=16, s=1 and H_block<26; update squared norms≤2 and≤4; coefficient gap>1.24. The final strict bound is 1.24(.003)−78(.003)². This is a two-unit admissible initialized example, not occurrence in saved data, a four/five/eight-unit performance result or a future-refit guarantee.

## Inventory and evidence boundary

Request exactly these three local IDs as a versioned source delta, subject to the formal owner's semantic grouping policy; retain the section/statement mappings even if several internal lemmas are needed. They extend the same already in-scope actual gradient/Adam/grow families and should not silently disappear from the full-mathematics inventory merely because they were called an assessment. Conversely, their registration does not close broader code semantics or the overall assurance gate.

Direct fresh-state finite-epsilon rotation dependence has primary precedent in Singh (2026), Proposition4.4/AppendixB.5. General rotation dependence and vectorwise remedies precede it; the zero-epsilon block objective is classical maximum-projection L1-PCA. No orientation optimizer or convergence theorem is introduced. Tanh lacks the global bilinear gauge; only the stated insertion/first-step relations are established.

The separately frozen64-record implementation protocol is supplementary empirical algebra evidence on exposed states. It can reveal a model-to-code mismatch but cannot replace these proofs, establish novelty, justify a performance arm or promote a kernel status. Any measured results and code hashes belong in a separate evidence manifest; no numerical result is a hypothesis of O1–O3.
