# Centered outgoing norms do not determine immediate deletion ordering

Task R04-T-CENTERED-UTILITY01, RESUME07. Exact-real supplied-state result; source-only. This note adds an activation-information obstruction to the existing DG4 translation invariant. It does not propose changing any frozen experimental arm or threshold.

## CU1. Exact instantaneous CE identity

Let z be a finite C-dimensional logit vector, y its true class, and p=softmax(z). For a hidden unit with scalar activation a and outgoing row v, define its class-centered row v̄=v−mean(v)·1 and its centered contribution u=a v̄. Physically deleting this unit gives logits z−a v. Since z−a v and z−u differ by a class-common constant, their softmax probabilities and cross-entropies agree in exact real arithmetic. With CE(z,y)=log(Σ_c exp(z_c))−z_y,

    Δ(z,y,u) := CE(z−u,y)−CE(z,y)
              = u_y + log(Σ_c p_c exp(−u_c)).                 (CU1)

Proof: subtract the two log-sum-exp expressions and factor Σ_c exp(z_c) out of the numerator. Its value is positive and finite mathematically, so logarithm rules apply. This is an identity for one example, before any fitting, survivor reselection, or other parameter update. The dataset immediate effect is the arithmetic mean of these identities on the same fixed nonempty evaluation set.

The right side depends on the current predictive probabilities p, the label y, and the full signed class-centered contribution u. A row norm alone omits activation magnitude/sign and direction relative to p and y. The states below even fix the complete outgoing rows, p and y; only two hidden activations change. Optimizer memory does not enter CU1.

## CU2. Eight active units, same predictions and norms, opposite ordering

Use d=5 inputs, h=8 hidden units, and C=6 classes, indexed from zero. Put q=(1,−1,0,0,0,0), incoming matrix W=0, and output bias c=0. For both states set outgoing rows

    V_0=q, V_1=2q, V_j=3q for j=2,…,7.

Every row has class mean zero. Set each hidden bias b_j=atanh(a_j), using the following positive activations:

| Stable ID | State A activation | State B activation | Outgoing row | Squared centered row norm |
|---|---:|---:|---|---:|
| 0 | 1/2 | 1/4 | q | 2 |
| 1 | 1/8 | 1/4 | 2q | 8 |
| 2,…,7, each | 1/24 | 1/24 | 3q | 18 |

All a_j lie strictly between 0 and 1; therefore every bias is finite and tanh(b_j)=a_j exactly. Since W=0, these activations hold for **every finite input**, not only a selected evaluation row. Every unit has a nonzero class-centered logit contribution: these are (q/2,q/4,q/8,…,q/8) in A and (q/4,q/2,q/8,…,q/8) in B. The six additional units each contribute q/8 and jointly q·3/4; none is dead padding.

Complete the full supplied states as follows. The parameter group has shapes W:(5,8), b:(8,), V:(8,6), c:(6,). For **each** of these four arrays, first moments M, second moments Q, and coordinate ages are zero arrays of its shape. Q denotes the source state group named `v`, distinct from the parameter outgoing matrix `p/v`. Set global step=0, stable ids=(0,…,7), born=(0,…,0), next_id=8. Interpret floating arrays as real arrays for the theorem and metadata as the source's integer values. All entries are finite, Q≥0, ages≤step, IDs distinct, and next_id>max(ids). At supplied event clock 8, every unit has event−born=8≥2 and is probation eligible. Deleting one unit leaves width 7, above minimum 4 and below maximum 48. No admitted controller event, budget feasibility, initialized-seed output, or trained checkpoint at epoch 40 is asserted: step=0 and event=8 are a supplied mathematical interface, not a claimed training history.

The complete logits of either state at every finite input are

    z_A=z_B=(1/2+1/4+6/8)q=(3/2)q.

Thus the full predictive distributions, predicted labels (uniquely class 0), and evaluation CE coincide on any common labeled evaluation set. The per-ID centered norms, full V, IDs, eligibility and all optimizer fields also coincide across states. “Same norms” means the entire per-ID vector is identical between states; ID0 and ID1 themselves have different norms. ID0 is the unique minimum centered-norm unit in both states.

To obtain a strict immediate CE-order reversal, choose a nonempty finite mathematical evaluation set with all labels y=0 (for example two copies of x=0,y=0; this is not a loaded dataset). Define

    f(s)=CE(sq,0)=log(1+exp(−2s)+4exp(−s)).
    f′(s)=(−2exp(−2s)−4exp(−s))/(1+exp(−2s)+4exp(−s))<0.

The per-example and mean immediate effects are consequently

| State | I_0 = CE after deleting ID0 − full CE | I_1 = CE after deleting ID1 − full CE | Strict order |
|---|---|---|---|
| A | f(1)−f(3/2) | f(5/4)−f(3/2) | I_0>I_1>0 |
| B | f(5/4)−f(3/2) | f(1)−f(3/2) | I_1>I_0>0 |

Strictness follows from 1<5/4<3/2 and f′<0. All six other deletion effects equal f(11/8)−f(3/2)>0; each is smaller than either of the displayed effects. This is a reversal of the pairwise order of IDs 0 and 1, not a reversal of the globally least harmful unit. This completes the counterexample, including active padding avoidance and complete metadata. The proof uses no decimal approximation and no executed network.

## CU3. What this rules out

Let O consist of the full-model predictive distributions on the common evaluation set (even all inputs), its labels, per-ID centered row norms (even the complete outgoing matrix V), IDs, eligibility, and the optimizer/clock metadata above. O(A)=O(B) but the true strict pair order for IDs 0 and 1 reverses. Every deterministic rule using only O returns the same answer in both states and cannot give the correct strict order for both. A tie or abstention is allowed but does not recover either strict ordering. The claim is about universally correct mandatory strict-order recovery on this supplied-state domain; it does not exclude useful statistical heuristics, valid bounds, or abstaining rules. It does not apply to an interface that additionally observes the hidden activations or full incoming parameters.

In particular, centering removes the raw-norm gauge dependence proved in DG1–DG4, but does not make the centered-norm ordering a universally correct immediate-harm ordering: the same unique minimum-norm ID0 is more harmful than ID1 in A and less harmful in B. There is no claim about recovered effects after Adam steps. A and B are not connected by the DG1 class-common translation; their hidden biases differ, and their future training trajectories need not coincide.

## CU4. A limited deterministic use for the norm

Since min_c u_c≤u_c≤max_c u_c and p is a probability vector,

    exp(−max u) ≤ Σ_c p_c exp(−u_c) ≤ exp(−min u).

Taking logarithms and using CU1 yields

    u_y−max u ≤ Δ ≤ u_y−min u,
    |Δ| ≤ range(u) ≤ √2 ||u||₂ = √2 |a| ||v̄||₂.       (CU4)

For the range inequality, if r and s attain maximum and minimum, u_r−u_s=⟨u,e_r−e_s⟩≤√2||u||₂ by Cauchy–Schwarz (range zero is immediate). For a tanh unit |a|<1 for finite preactivation, so |Δ|≤√2||v̄||₂ is also valid. Averaging on a fixed dataset gives

    |mean Δ_i| ≤ mean |Δ_i| ≤ √2 ||v̄||₂ mean |a_i| ≤ √2 ||v̄||₂.

This is an absolute-magnitude envelope, not a sign or order guarantee. The exact identity remains unchanged if u is replaced by u+k·1, because the added u_y term cancels the exponential factor; using centered u simply exposes the invariant component. The identity is algebra, not an efficient estimator claim, cached-tolerance proof, or recovered-utility formula.

## Scope and handoff

All claims are elementary exact-real arguments on explicitly supplied states. Source float64 validation, atanh representation, bitwise equality, strict rounding-aware order, seed reachability, empirical frequency, generalization, recovery ordering, and controller superiority remain unproved. A scalar stdlib sanity check may illustrate the identities but cannot establish those excluded claims. No training, model, NumPy, official data, heldout access, Lean proof, or numerical adapter execution is authorized by this package. Existing experimental arms, thresholds and acceptance gates remain unchanged. See SOURCE_INTERFACE.md, DEDUP.md, and NEXT_DIAGNOSTIC.md for source assumptions, bounded local comparison, and a proposal requiring separate adoption.
