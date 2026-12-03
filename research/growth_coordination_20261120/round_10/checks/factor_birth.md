# Opening a rank-one factor without changing a forecast

A new rank-one interaction factor can preserve every current forecast and have a nonzero gradient. For a full signed cube of width \(J\ge2\), its initial vector must have **exactly one nonzero coordinate** to satisfy both conditions. Seeding coordinate \(k\) opens \(J-1\) first-order directions, one for each pair containing \(k\). A seed magnitude \(1/\sqrt{J-1}\) gives the same squared per-example logit-gradient norm as opening one explicit pair at zero. These statements concern an additional factor with the parent held fixed at the opening boundary. [Registered fixed factor](../prototype/FACTOR.md) · [Exact small-cube checks](factor_birth.py)

## Initializers and tangent directions

For signed inputs \(z\), the added logit is \(Q_v(z)=\sum_{i<j}v_iv_jz_i z_j\). Averaging \(Q_v(z)z_i z_j\) over the uniform cube extracts \(v_i v_j\) by orthogonality. Hence \(Q_v\) vanishes everywhere exactly when all those products vanish, equivalently when at most one coordinate is nonzero. The all-zero vector has zero gradient on every input. At \(v=c e_k\), \(c\ne0\), the directional derivative for perturbation \(h\) is

\[
D Q_{ce_k}[h](z)=c\sum_{j\ne k} h_j z_k z_j.
\]

The anchor coordinate itself has zero derivative. The other pair characters are independent as functions on the full cube, so the tangent has dimension \(J-1\). For an example \(z\), the squared Euclidean norm of the logit gradient is \((J-1)c^2\). An explicit coefficient multiplying \(z_i z_j\) has squared derivative one. Both signs of \(c=\pm 1/\sqrt{J-1}\) match it. The same match holds for the likelihood gradient after multiplying both by their common issued residual \(y-p\). Equal aggregate norm distributes the update across the incident pairs. A prespecified incident coefficient receives \(1/(J-1)\) of the plain-gradient update magnitude of a dedicated explicit coefficient on an example, at the same scalar learning rate.

## What the first label creates

Train once on signs \(x\), using an unregularized simultaneous gradient step of scalar size \(d=\eta(y-p)\). Then \(v'_k=c\) and \(v'_j=d c x_k x_j\) for \(j\ne k\). The exact new pair coefficients are

\[
\beta'_{kj}=d c^2 x_kx_j,\qquad
\beta'_{ij}=d^2 c^2 x_i x_j\quad(i,j\ne k,\ i<j).
\]

Thus even the first update induces pairs disjoint from the anchor at second order. The latter coefficients depend on squared residual magnitude and the training inputs. Their sign is independent of the sign of the residual. At the very same input the factor-logit change is \(d + (J-2)d^2/2\) with the norm-matched seed. Only its first-order part equals the one-pair update. On other inputs the first-order response depends on their signed agreement across the \(J-1\) incident pairs.

For a concrete population witness take an initially fair parent \(p=1/2\), independent fair signs, and \(P(y=1\mid x)=1/2+m x_a x_b\), \(0<|m|<1/2\). For \(j\ne k\), the expected likelihood derivative at birth is \(c m E[x_ax_bx_kx_j]\). A target containing the seed yields derivative \(cm\) on its other coordinate. A disjoint target yields zero on every coordinate. A plain per-example step still creates its coefficient \(d^2c^2 x_ax_b\), but here \((y-1/2)^2=1/4\) and its unconditional mean is zero. A noiseless population gradient initialized exactly there has no likelihood direction for that disjoint target. Later stochastic steps, an evolving parent or a different input distribution can change the result. A uniformly chosen anchor touches a given target with probability \(2/J\).

The executable check enumerates all 32 inputs of a five-sign cube. With \(c=1/2\), \(d=1/10\), the first update has star-edge magnitude \(1/40\), nonstar-edge magnitude \(1/400\), and same-input logit change \(23/200\). At \(m=1/4\) the incident target has expected derivative \(1/8\) on one coordinate and the disjoint target has zero on all five. The checker also verifies the updated polynomial on every one of the 1,024 training-input/query pairs. [Runnable check](factor_birth.py)

## Coordinate AdaGrad and scope

The fixed Round 10 comparator starts with random nonzero coordinates. A one-coordinate opening is a separate design. With the registered factor update, fresh accumulators of one, ridge \(\lambda=10^{-4}\), and step rate \(\eta_f=0.1\), the first likelihood gradient on the anchor is zero while its ridge gradient is \(-\lambda c\). For the norm-matched seed and binary outcomes all initial gradients lie within the ±2 clip. With \(r=y-p\), define

\[
c'=c-\eta_f\lambda c/\sqrt{1+\lambda^2 c^2},\qquad
b=\eta_f r c/\sqrt{1+r^2c^2}.
\]

The exact first updated factors for this optimizer are \(v'_k=c'\) and \(v'_j=b x_k x_j\). Incident coefficients are consequently \(c'b x_k x_j\), and nonincident ones are \(b^2 x_i x_j\). Squared-gradient norm matching concerns the unpreconditioned likelihood derivative. Ridge adds an initial penalty of \(\lambda c^2/2\), and coordinate-wise accumulators alter the step length. The check independently evaluates the first regularized update for both outcomes at every cube input. [Optimizer contract](../prototype/FACTOR.md) · [Implementation](../prototype/factor_head.py)

An anchor selected before the next label could open several plausible incident interactions while preserving the parent prediction on that first forecast. Its next update trains all coordinates and immediately couples their pair coefficients. Anchor selection and its cost, the value of those induced terms, and any predictive advantage require a separate held-forward test. Restrictions within a real route can also create feature identities, so the converse about all zero-function initializers applies specifically to the full cube. [Representation limits of a single factor](../theory/RANK_ONE.md)
