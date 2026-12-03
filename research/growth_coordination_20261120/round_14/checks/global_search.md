# What does restricting search to one edit cost?

Before round-fourteen deployment outcomes are scored, register an independent comparison. At an issue where the mutable-two model is permitted to nominate, keep exactly its four released blocks, original base logits, feature vectors and validity mask. Find the minimum summed loss among **all** states of up to two distinct pairs. Use the brief's rounded objective, state ordering and tie rule. Compare this global minimum to the best one-edit neighbor of the incumbent on the same history. Identify when reaching the global state requires two edits and how much lower its past loss is. For a concrete deployable control, serve the global past-window winner immediately at each scored issue, with no validation and no limit of one edit. Compare to the registered *immediate* local model on the same outcomes, and report the separate costs. This control uses only released labels; the rankings and their predictive value can disagree.

For a row with original logit h, binary target y, and candidate signs X,Y in {−1,+1}, let F(x,z) be the Bernoulli log loss at h+a x+b z. Its exact four-corner expansion on the sign square is

    F(X,Y) = c₀ + c₁X + c₂Y + c₁₂XY,
    (c₀,c₁,c₂,c₁₂) = ¼ Σₓ,𝓏 F(x,z) · (1,x,z,xz).

When a,b are fixed amplitudes, all pair-pair scores for a released window follow from column sums and the weighted sign-product matrix Xᵀ diag(c₁₂) X. Signed coefficients can equivalently be handled by flipping sign columns. Add empty and one-term states, exclude two entries on the same physical pair, and resolve ties with original IDs. In real arithmetic this recovers every raw row's log loss exactly. In floating point recheck contenders near the rounding threshold and report uncertainty if it changes an identified state. Losses of the actual issued forecast and the retrospective objective must remain separate. [Primary experiment](../BRIEF.md)
