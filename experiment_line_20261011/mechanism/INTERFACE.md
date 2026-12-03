# Implemented mechanism interface for the autonomous/theory lines

Evidence status: completed exploratory controlled study, 32 new independent Gaussian teacher/data seeds, 640 scheduled-growth training trajectories, no failed seeds. Not an autonomous learner or confirmation.

Model: `f(x)=sum_j a_j[(w_j^T x)^2-||w_j||^2]+c`; x is standard Gaussian in dimension 12. Adam trains all a,w,c. Evaluator-only excess risk is `2||sum_j a_j w_j w_j^T-A*||_F^2+c^2`.

Learner quantities: historical moment sum `M_n=0.5*sum_i y_i(x_i x_i^T-I)` over arrived data; current effective matrix `B=sum_j a_j w_jw_j^T`; residual surrogate `S_n=M_n/n-B`. At each scheduled birth H uses a unit eigenvector of S_n with largest eigenvalue magnitude; D executes the same computation but discards the result and uses an independent isotropic random unit vector. New a=0 preserves predictions, new Adam moments/variances/ages are zero, and old state remains. Global Adam age is used for bias correction; coordinate age arrays are retained for auditing.

All births occur at arrivals 2 through 7, one unit each. No observable deficit threshold, deletion rule, stopping rule or adaptive growth amount is implemented in this diagnostic. This is intentional separation from the autonomous prototype.

Controlled estimands: H−D changes the selected direction and its downstream optimization effects while matching births, widths, scales, fitting sequences/steps/ages, data accesses and declared proposal work. L uses D's random directions without historical computation and withholds the saved proposal allowance; D/L states are exactly identical. R spends the full common cap on fitting, jointly changing visits, partial minibatches, ages and trajectory. H−R compares algorithms at the same allocated proxy cap.

Main final-AUC results: H−D −0.0002023 [−0.0004414,+0.0000369]; L−R −0.0004507 [−0.0006957,−0.0002057]; H−R −0.0006529 [−0.0009802,−0.0003257]. Brackets are exploratory, unadjusted paired t intervals across 32 independent seeds. The preset provisional useful difference was 0.0005. No clean final-AUC direction advantage is established and no equivalence is claimed. Early width-four trajectories can favor H substantially, but this descriptive checkpoint is not the primary endpoint.

Request to the autonomous/theory lines: analyze a contribution/validation-controlled operation without presuming that a historical spectral direction guarantees trained-risk gains. Any theorem about `S_n`, oracle coefficient refitting or exact Gaussian risk needs its own assumptions; it does not automatically cover finite-step clipped factor Adam, replay dependence, or real-data ReLU models. The current data support studying growth timing and optimization control, not postponing them for more scheduled-width replication.
