# R04-T-CENTERED-UTILITY01 result

Centering the outgoing row removes its class-common translation component, but its norm still does not determine immediate deletion-harm ordering. PROOF_NOTE.md supplies two exact-real six-class, width-eight states with identical predictions at every finite input, identical outgoing rows and per-ID centered norms, identical IDs/eligibility and zero optimizer state. All eight units have nonzero centered logit contributions. Swapping the contributions of IDs0 and1 reverses their strict immediate CE order while preserving total logits.

The witness uses squared centered norms (2,8,18,18,18,18,18,18) in both states and logits (3/2)(1,−1,0,0,0,0). For all-label0 evaluation rows, state A has I0>I1>0 and state B has I1>I0>0. This is a pairwise-order reversal; IDs2–7 are the least harmful in both states.

For one example the exact instantaneous identity is

    Δ = u_y + log(Σ_c p_c exp(−u_c)),
    u = activation × centered outgoing row.

Its deterministic envelope is |Δ|≤range(u)≤√2|activation|·||centered row||₂. This bounds magnitude without determining sign or ordering. Hidden activation information is missing even when full predictions and outgoing rows are supplied. Recovery after training remains a separate question.

The local comparison distinguishes this construction from DG4's invariant and the earlier Adam-memory recovery obstruction. No external novelty claim is made. SOURCE_INTERFACE.md binds actual source semantics; NEXT_DIAGNOSTIC.md proposes a separately authorized all-unit development comparison without adopting a selector or changing frozen thresholds.

Validation consists of the exact symbolic proof, two independent content reviews, selected source-function comparisons, and one stdlib scalar illustration (96 formula/bound cases). The illustration returns the pair (0.2942669582593731, 0.137274276285123) in A and its reversal in B; these are scalar evaluations of the displayed expressions, not model outputs or a float64-source equivalence proof. Both independent audits record PASS for the scoped proof. Final review bindings and frozen hashes are in reviews/ and MANIFEST_v1.json.

No learner, NumPy, model, training, official dataset, heldout payload, or compiler was run. No seeded-checkpoint reachability, float equality, recovered ordering, empirical advantage, formal credit, or global research-gate completion is established. Historical budgets and evidence are preserved; RESOURCE_LEDGER.json records this task's separate conservative charge.
