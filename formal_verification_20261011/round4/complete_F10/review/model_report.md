# Orientation witness model bridge: component receipt

The new module strictly compiles with warnings treated as errors. It contains 18 public theorems and five definitions. One attempt succeeded in 16.206529125 command-wall seconds; no failed compile, dependency build, checker replay, or canonical edit occurred. The source is frozen at SHA-256 `5f1d278b360be5aa103be69d6db9b8959c42670c8e6024a0bf0ddab3967b2534`.

The module appends two zero-incoming newborn units to the exact accepted B3 `oldState` and uses its actual three-class `batch`. `initial_rawGradient` derives the complete raw CE gradient, including zero old, newborn-outgoing, and output-bias components. `actual_gradient_norm` is the square root of the sum of squares of the derived newborn incoming gradients. `source_floor_factor_one` proves inactivity of the source `min(1,5/max(norm,1e-300))` multiplier whenever the full norm is at most 5, including zero norm.

`after` calls the full ordinary local-age Adam `update`, with that exact clipping convention. The update is not an externally supplied gradient or a frozen-old procedure. `after_old_coordinate_states` proves the old parameter displacements vanish and their first/second moments remain zero, while `after_ages_and_clock` proves all local ages and the global clock advance to one. Newborn incoming parameters are `-eta * phi epsilon (g v j a)`, outgoing parameters retain `v`, and the output bias retains zero.

`complete_step_loss` identifies actual `evaluationCE` after the full update with `FrozenBirthLoss.loss inputs labels baseLogits (fun j a => -eta * phi epsilon (g v j a)) v`. Its hypotheses are beta1<1, beta2<1 and actual full-gradient norm<=5. It assumes no fixed-old update, smoothness, desired loss equality, or numerical result. The separate `positive_denominators` theorem proves every actual denominator strictly positive for epsilon>0; the source uses 1e-8, not a zero-epsilon optimizer.

There is no remaining gap in the assigned generic model component. Parent integration still must instantiate both orientations, source beta/epsilon/rate and sqrt5 norm, then combine the accepted O2 remainder and geometry bounds to close the full strict O3 inequality. This component does not by itself count as completion of O3. The JSON report records exact source spans, imported source hashes, all public source signatures and remaining integration obligations. Final compiler actual-type/axiom export is assigned to the parent aggregate; no such export is claimed here.

The compile slot is released. The unused runtime allocation remains with the parent.
