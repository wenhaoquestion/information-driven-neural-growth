# R04-C3 full initialized-model counterexample

Frozen strict build and actual type/standard-axiom audit passed for 35 declarations. Full-source closure remains subject to independent review and unified fresh replay.

The state is explicit: augmented input(1,1), incoming weight1 and hidden bias0, one Unit-indexed hidden neuron, two Fin2 classes, outgoing(.1,-.1), shared output bias0, and fresh zero first/second moments and coordinate-local ages. The batch has size1 and label0. The expanded initial state is the full state embedding with replication2, so all-input initial function preservation follows from the actual embedding theorem.

The actual mean-CE rawGradient is evaluated from NeuralGradients and DuplicationGradients. The proof derives the exact source residual and gradient formulas, positivity of each magnitude, every-coordinate nonzeroness, and exact ordinary squared norm formulas. These imply both norms<5 and actual ordinary clipping inactivity. Fresh local-age coordinateStep is reduced through both bias corrections to q/(abs(q)+epsilon); every epsilon0 updated denominator is proved positive before using sign updates.

originalAfter and duplicateAfter both call the SAME ordinary update map with scalar epsilon0, scalar rate eta and ordinary Euclidean clip5. They do not call the modified conjugate duplicateUpdate. Derived post-step incoming/outgoing/bias parameter values imply the exact source class0 gap eta*tanh(1+2eta)>0 and opposite class1 gap. The actual two-class softmax and log-sum-exp CE then give strict class0 probability increase and strict one-example evaluation CE decrease. These are exact real-arithmetic inequalities for every eta>0 and both beta values in(0,1).

finite_epsilon_incoming_obstruction separately derives the two source fresh scalar formulas and proves their inequality for nonzero g, positive eta/epsilon and r>1. This uses no assertion that all optimizers fail. Epsilon/r restoration is already proved by the imported frozen full incoming-coordinate conjugacy theorem.

No assumed gradient, endpoint parameter, clipped-gradient size or endpoint-logit conclusion appears as a premise of the initialized-model main theorem. No floating-point, frequency-of-occurrence or general performance conclusion is claimed.
