# Information appendix: record of independent internal review

This note records the independent countercheck delivered by agent `phase7_information/countercheck` to the information author and root on 2026-10-07. Root saved this summary; it is not an external peer-review report or an additional independent review event.

Verdict: all six proposition groups in `research/information/theory.tex` pass with the qualifications below. The final integrated copy is `manuscript/information.tex`.

1. The general log-Bayes difference equals forward conditional mutual information minus reverse conditional mutual information. Refinement or the stipulated Markov condition removes the reverse term. An arbitrary retrained representation does not automatically satisfy it.
2. Squared conditional-mean projection and the nats Pinsker constants are correct. Binary Brier means the scalar squared loss, not the sum over two class coordinates. The displayed binary examples make the two constants asymptotically sharp. The original Tao Lemma 4.4 is an absolute-mean statement, while the sharp squared formulation is matched by Polyanskiy–Wu Corollary 7.11; the final citations preserve that difference.
3. The zero-output ReLU example has positive representation CMI with unchanged realized risk, for the specified 0<delta<1/2. Mutually recoverable duplication is a separate case with unchanged representation information.
4. The entropy, classification and regression counterexamples are correct. Positive information does not imply a strictly positive classification improvement at every positive information level; the example does not disprove all bounds at all possible larger levels. Real regression information may change the conditional distribution while leaving its mean unchanged.
5. The Bayes/approximation/fitting identity and further empirical optimization/estimation split are exact algebra. The estimation remainder has either sign. Data-dependent decoder families require an appropriate uniform concentration argument before probabilistic bounds are inferred.
6. Cumulative forward CMI has the stated finite total budget for nested representations or a full reverse degradation chain under one common training history. Alternation between full information and a constant invalidates this conclusion for arbitrary nonnested retraining. The fresh evaluation example must have the specified conditional law given the history.

The appendix is deliberately classical. The reviewer did not certify novelty or any optimizer convergence/generalization claim. The final source provides its own proofs rather than relying on this review record.
