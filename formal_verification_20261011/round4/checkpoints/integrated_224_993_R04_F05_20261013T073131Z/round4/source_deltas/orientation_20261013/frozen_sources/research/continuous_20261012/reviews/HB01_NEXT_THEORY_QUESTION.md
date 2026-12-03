# Follow-up candidate: basis orientation inside a fixed birth subspace

Coordinator note, 2026-10-13 UTC. This is a small mathematical follow-up to the audited Round4 mechanism work, not a new experimental arm or an accepted originality claim. Complete the pending experimental clearance review first. The theory owner should check overlap with existing work and pursue this only if it adds useful information beyond the single-unit example.

## Elementary calculation

Suppose a two-unit zero-input birth uses two orthonormal outgoing directions collected in V. Let the newborn incoming-gradient matrix, including the bias row, be G = M V. Replacing V by V Q for a 2-by-2 orthogonal matrix Q preserves outgoing column norms, their span, rank and Gram matrix, and changes the gradient matrix to G Q. Its Frobenius norm is unchanged. At insertion the new activations and outgoing gradients are zero; old-coordinate gradients are unchanged. Hence the ordinary global clipping multiplier is also unchanged.

With fresh Adam states and ages, common learning rate eta and positive effective epsilon delta = epsilon/alpha, the newborn part of the first-order loss-decrease coefficient is

    F_delta(G) = sum_(a,j) G_(a,j)^2 / (abs(G_(a,j)) + delta).

For G = diag(2,1), use the 45-degree rotation Q with entries of absolute value 1/sqrt(2). Then

    F_delta(G)   = 4/(2+delta) + 1/(1+delta),
    F_delta(GQ)  = 4/(sqrt(2)+delta) + 1/(1/sqrt(2)+delta).

Each denominator in the second expression is strictly smaller, so F_delta(GQ) > F_delta(G) for every delta >= 0. At delta=0 these coefficients are 3 and 3*sqrt(2). This is a direct scalar calculation, not a numerical optimization result. Extra zero rows make no difference.

Thus a Frobenius/SVD subspace objective does not fix the Adam first-step behavior even after holding the subspace, outgoing orthonormality, initial function, initial clipping multiplier and allocated width fixed. It isolates basis orientation inside an existing multi-unit proposal instead of choosing a different one-dimensional subspace.

## Questions to resolve before promotion

1. Map a valid softmax/tanh initialized example to the displayed G, checking all old-coordinate updates and state conventions. Reuse the Round4 three-class construction if valid rather than introducing an unrelated model.
2. Establish exactly which invariances persist beyond insertion and which fail. Equal first-step clipping does not imply equal future clipping, functions or trajectories.
3. Determine whether the extension to a four/five/eight-unit birth is substantive or just padding an existing two-dimensional counterexample. Keep the distinction explicit.
4. If a small diagnostic is justified, predeclare it on already exposed training states, charge its work, and preserve reversals. A larger local coefficient is already known not to guarantee finite-step or gate improvement.
5. Check prior art before any novelty claim. Do not add an orientation-tuned arm to the frozen Landsat pilot or tune it using that pilot's held-out outcome.

The current result gate remains unmet. This note supplies a concrete next hypothesis, not an instruction to keep generating unconnected lemmas.
