# A finite-step deletion obstruction for explicitly initialized Adam states

Status: explicit theorem, complete elementary bounds, and actual-code diagnostic. The theorem's domain is explicitly initialized full Adam states, with the same tanh, cross-entropy, clipping, and local-age Adam update used by the experimental learner. Reachability of these full states from actual network training is not proved. This is not a population guarantee, a claim that trained checkpoints have this form, or an external originality claim.

## Executable question

At a given optimizer state, delete one hidden unit and fit all surviving coordinates for K=42 common minibatches; compare its gate cross-entropy to the unmodified model fitted for those same minibatches. Can the sign, or the experimental deletion tolerance of .002, be determined from current parameters, predictions, immediate ablation losses, and current gradients, while omitting Adam's first moments?

The answer is no for a uniformly exact, non-abstaining sign or eligibility decision on the initialized state space below. The actual learner retains these moments, so the example identifies a specific omission in that restricted observation interface. It does not prove an information impossibility for the full learner or rule out useful safe screens that abstain or return bounds containing both outcomes.

## Model and states

Use the actual implementation's one-hidden-layer tanh network with one input, five hidden units and two classes. There are P=22 scalar parameters. All input rows are x=0. Four hidden units have zero incoming, bias and outgoing parameters and remain inert. The prospective deleted unit has hidden bias b=0 and outgoing weights (a,-a), with a=1/2. Output biases are (z,-z), initially z=0. All incoming weights are zero. The logits on every example are (d,-d), where

    d = a tanh(b) + z.

Each of the K=42 shared fit minibatches contains 128 rows: 64 labels zero and 64 labels one. The gate data has label zero (one row is sufficient; duplicated rows change nothing). Adam has learning rate .003, beta1=.9, beta2=.999, epsilon=1e-8, global gradient clip 5, and coordinate ages A=1000 before the first update. Deletion physically removes the unit and its optimizer entries, preserving all survivors, as in `adaptive.remove`.

Let M=1-.9^1000, B=1-.999^1000. In state s, where s is either +1 or -1, the deleted hidden bias has first moment s M and second moment B. Every other coordinate has first moment zero and common second moment

    V = .999*(1-.999^999) + .001*r^2,
    r = -9 u_999,
    u_999 = -.1*(1-(-.9)^999)/1.9.

Numerically B=.632304575229..., V=.631528951960..., and |r|<1. Both states have identical parameters, ages and second moments, and differ only in the sign of the prospective deleted bias's first moment.

These moment values satisfy an abstract Adam-input feasibility check. Starting from zero moments, feed the deleted coordinate the constant gradient s for 1000 steps. For all other coordinates, choose a sign r_i in {+1,-1}, feed r_i*(-1)^t for t=1,...,999, then feed -9 times that coordinate's first moment at step 999. Choose opposite r_i signs on the two coordinates of each outgoing-weight row and on the two output biases, so their gradient pairs sum to zero at every past step. This makes every other final first moment exactly zero and gives V above, independent of r_i. Every gradient coordinate has magnitude at most one, and the full gradient norm is at most sqrt(22)<5. The stored moments are therefore attainable by the Adam recurrence from a globally norm-bounded *input* stream that also respects the output zero-sum invariant.

The exhibited stream is an abstract optimizer input, not a gradient history of this fixed zero-input softmax-CE training problem: for example, it supplies nonzero incoming-weight gradients although x=0 forces those gradients to vanish. Satisfying the clipping and output zero-sum constraints does not establish the other neural-gradient constraints. Full state reachability from actual network training, even on another dataset, is not proved. This qualification is part of the theorem's scope.

## Theorem for explicitly initialized Adam states

Initialize the two full optimizer states exactly as above. The state domain is specified directly; the statement is not restricted to states reachable from neural-network training, and no such reachability is claimed. Let Delta_s be gate CE after deleting the unit and fitting 42 common batches, minus gate CE after continuing the full model for the same 42 batches. For these initialized states,

    Delta_{-1} > .0115,
    Delta_{+1} < -.0117.

Before fitting, the two models have identical logits, every immediate ablation loss change is zero, and every current fit gradient is zero. Current gradients on any other fixed dataset are also identical between the two states because the parameters coincide. Nevertheless, deletion is ineligible under the experiment's Delta<=.002 gate in state -1 and eligible in state +1. The four padding units permit the width change from five to four, consistent with the experimental minimum width. There is no clipping during either 42-step branch.

### Proof

The deletion branch has logits zero, balanced fit labels, zero first moments in every surviving coordinate, and zero gradients. It remains exactly stationary for all 42 steps. Its gate loss is log 2.

In the continuation branch, antisymmetry of the two outgoing weights and biases is preserved by gradients and coordinatewise Adam. All other hidden units remain zero. Write g_b,g_a,g_z for the gradients in b, the first outgoing coordinate, and the first output bias. Direct differentiation of balanced two-class CE gives

    g_z = (1/2) tanh(d),
    g_a = tanh(b) g_z,
    g_b = a tanh(d) [1-tanh(b)^2].                         (1)

The gradients in the second outgoing coordinate and second output bias are -g_a and -g_z. The fit loss is log 2 + log cosh(d). Reflection of the initial first moment s changes (b,z) to (-b,-z), preserves a, and changes d to -d throughout. It suffices to bound either sign; we will also show that sign(b_t)=-s.

We establish by induction the box, for 0<=t<=42,

    |b_t|<.03,        |a_t-.5|<.00004,        |z_t|<.0011. (2)

Within this box, |d|<.0161012. From (1),

    |g_z|<.008051,    |g_a|<.000242,    |g_b|<.008052=:G.

Consequently the global gradient norm is less than .015, so clipping is inactive. For every active coordinate the initial second moment is above .631. Over 42 steps it stays at least .999^42*.631, while 1-.999^(1000+t)<.648. Therefore the bias-corrected denominator sqrt(v_t/(1-.999^(1000+t)))+epsilon exceeds .965. Also 1-.9^(1000+t)>.999999, so each coordinate displacement is at most .00311 times its absolute first moment.

For b, |m_{b,t}|<=.9^t M+G(1-.9^t). Since sum_{t=1}^{42}.9^t<9, its total displacement is less than

    .00311*(9+42*.008052) < .02905 < .03.

The initially zero other first moments are bounded by the corresponding maximal gradients. Their total displacements are therefore at most

    |z_t| < 42*.00311*.008051 < .001052 < .0011,
    |a_t-.5| < 42*.00311*.000242 < .00003162 < .00004.

These strict bounds close the induction, including the first-exit argument. They justify every gradient and denominator bound used above.

Now s m_{b,t}>=.9^t M-G(1-.9^t). The right side is positive through step 42, because .9^42>.01197 and M>1-1e-40, whereas G=.008052. Thus b moves only in direction -s. The bias-corrected b denominator is less than 1.01: v_{b,t}<.633 and 1-.999^(1000+t)>.632 suffice. Since division by 1-.9^(1000+t) increases a positive moment, the accumulated displacement satisfies

    |b_42| >= (.003/1.01) *
      [M*9*(1-.9^42) - G*(42-9*(1-.9^42))] > .0256.       (3)

Here .9^42<.012 gives the stated numeric lower bound. Using a_42>.49996, |z_42|<.001052, and tanh(x)>=x-x^3/3 for x>=0,

    |d_42| > .49996*tanh(.0256)-.001052 > .0117,

and d_42 has the same sign as b_42, namely -s. The gate difference against the stationary deletion branch is exactly

    Delta_s = d_42 - log cosh(d_42).                      (4)

For s=-1, d_42>.0117, while |d_42|<.016102. The inequality log cosh(x)<=x^2/2 gives Delta_{-1}>.0117-.016102^2/2>.0115. For s=+1, d_42<-.0117 and log cosh(d_42)>=0 gives Delta_{+1}<-.0117. This proves the theorem.

## Observable-interface consequence

Let O consist of current model parameters, coordinate ages, second moments, the fit/gate datasets, all present predictions, all immediate deletion losses, and arbitrary current gradients or derivatives computed from the present parameters. O is identical in the two states. Any deterministic predictor measurable only from O returns the same output for both and therefore cannot correctly decide both signs or both .002 gate outcomes. Under an equal prior over the two states, any randomized sign classifier based only on O has error at least 1/2. Any single numerical prediction has worst-case absolute error exceeding (.0115+.0117)/2=.0116.

The classification statement concerns mandatory sign or eligibility answers. A sound O-only procedure can abstain on this pair, or return an interval wide enough to contain both outcomes; neither is contradicted by the theorem. In particular, this is not an impossibility theorem for all useful safe screening rules.

The excluded input is very specific: the stored first moment of the prospective deleted unit's hidden bias. The actual experiment stores it. Resetting or ignoring it is a substantive modification to the comparison protocol. In the control that resets this first moment to zero, both finite-fit branches remain stationary and Delta=0 exactly.

Even the entire optimizer state of every *surviving* coordinate is identical in the two examples. Inspecting only survivor moments does not resolve the ambiguity; the disappearing unit's moment affects the continuation comparator.

The fit and gate label frequencies deliberately differ. This makes the gate loss sensitive to the direction of momentum-induced motion while keeping the current fit gradient exactly zero. The theorem is about the deterministic empirical selection interface. It does not turn this synthetic gate distribution into a representative population or suggest changing the experiment's data split. A supplementary numerical check with the same all-zero labels for fit and gate and confidently correct initial logits also shows opposite signs; that numerical extension is not needed for the theorem.

## Cheap executable diagnostic

The accompanying script compares three quantities for each state:

1. Immediate ablation Delta_0, which is exactly zero.
2. An optimizer-only drift proxy: run the same Adam recurrence for 42 steps with future gradients replaced by zero, on the continuation and deletion states, then evaluate their gate losses. This retains first/second moments, ages, epsilon and nonlinear tanh movement, but discards gradient feedback. It is an inexpensive diagnostic, not a certified bound.
3. The actual 42-step all-parameter Adam difference on common fit batches, using a preserved copy of the experiment's source.

The proxy costs O(KP) arithmetic and two gate forward passes, with zero fit-data accesses. The actual comparison costs 84 fit updates, 10,752 fit-example visits with batch128, plus gate forwards. Neither is a general speedup result: this tiny constructed case only diagnoses one omitted information channel. The central theorem suggests including optimizer state or an explicit moment-reset convention when designing a predictor of the finite continuation effect. A safe screen can instead retain uncertainty and abstain. Adoption of the proxy as a production screen would require independent error and cost evaluation on saved development checkpoints.

## Primary-source comparison and novelty boundary

Kingma and Ba's [Adam paper, Algorithm 1](https://arxiv.org/pdf/1412.6980) explicitly makes future updates depend on stored first and second moments and bias correction. The fact that equal parameters need not imply equal future Adam trajectories is inherited, not new. The contribution here is an explicit 42-step, all-parameter tanh deletion-versus-common-continuation witness, with bounded-gradient-compatible states and quantitative reversal of the actual .002 empirical gate. No priority certification has been performed for this exact construction.

[Movement Pruning](https://arxiv.org/pdf/2005.07683) is a nearby conceptual precedent for using training dynamics in pruning rather than static parameter size. It does not justify calling dynamics-aware pruning new; a theorem-level equivalence with this state-pair obstruction has not been established in this pass. No OBS, FoBa, GECO, or fixed-feature projection result is being renamed here.

## Reproduction

From the project root run:

    .venv/bin/python theory_line_20261011/round2/research/check_adam_state_obstruction.py

Outputs remain inside this directory. `adaptive_reference.py` is a preserved copy of the experimental implementation; the diagnostic records source hashes and asserts that the external source still matches this copy at execution time. Existing research, data, and experiment outputs are not changed.

Executed output: the actual gaps are +.0126275905251 and -.0127890880658. The optimizer-only proxy gives +.0133452171204 and -.0135257235531, with errors +.0007176265953 and -.0007366354873. Resetting the deleted first moment gives zero exactly. The supplementary same-fit/same-gate check gives +1.2038206e-6 and -1.2361817e-6. Every executed assertion passed; the diagnostic recorded 42 updates per branch, 10,752 total fit-example visits for each paired comparison, and zero clipped future updates. The reference source SHA256 is `f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849`.
