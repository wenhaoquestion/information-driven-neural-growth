# O3 draft-only proof design (not a completed claim)

Current owner: structural_proofs. Frozen O2 core modules and source-exact tanh sharpness repair take priority. No OrthogonalBirthWitness.lean exists and no O3 compiler batch has been launched.

Source: FORMALIZATION_DELTA_ORIENTATION.md O3 and BLOCK_ORIENTATION_ASSESSMENT.md sections4–5. Preserve exact initialized old one-unit model, three-class/three-example augmented batch, actual complete ordinary Adam step with clip5 and norm floor, epsilon1e-8 and eta3/1000. Do not substitute a frozen-old path until actual old updates are proved zero.

Reuse frozen BirthWitnessGeometry q1,q2,q0, inputs, labels, baseLogits, actual_moment, orthonormal and input_moment. Define old state with hidden index Unit, fresh0 incoming/output bias, fresh q0 outgoing, clock0. Its actual raw gradient is identically zero by q0_gradient and balanced class residuals. Append Fin2 newborns through OrthogonalBirthControl.birth with rows D=[q1,q2]. Define Q=[[1,-1],[1,1]]/sqrt2 and prove both orthogonality identities.

Use actual residual moments to derive newborn gradients rows [2,0,0] and [0,1,0]; the transposed source convention is explained in the mapping. Derive rotated rows [sqrt2,1/sqrt2,0] and [-sqrt2,1/sqrt2,0]. Orthonormal frame, equal outgoing subspace/scale/width, equal initial functions, complete norm sqrt5, clip multiplier1 and old first updates zero must all be actual state consequences.

Prove exact block scores F_tau(G)=4/(2+tau)+1/(1+tau) and F_tau(GQ)=4/(sqrt2+tau)+1/(1/sqrt2+tau), strict comparison for every tau>=0 (all displayed denominators positive, including tau0). At epsilon1e-8 use coefficient_lower on the four nonzero rotated coordinates and score upper bound on the two original nonzero coordinates; derive gap>=3sqrt2-3-4epsilon>1.24. Unit magnitude bound for phi gives squared update norms<=2 and<=4.

Use actual coordinateStep on fresh moments to identify the complete updated incoming arrays, unchanged outgoing/bias and unchanged zero old contribution. Bridge evaluationCE of the complete updated state to FrozenBirthLoss for the two newborns. Apply audited O2 remainder with A_X=16, s1 and H_block<26. Combine both remainders and the coefficient gap to obtain CE_after(I)-CE_after(Q)>1.24eta-78eta², then exact rational eta=.003 yields >.003018.

Source SVD selection, inherited output norm proposal scale1 and valid state provenance require reuse or extension of root's actual B3 spectral/source-scale theorems, not an assumed selection. No saved-data or later-training claim follows.
