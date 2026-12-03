# Outgoing translation changes norm deletion while preserving fixed-unit recovery effects

Task R04-T-DELETE-GAUGE-01. Mathematical status: source-grounded real-arithmetic proof and explicit valid-state witness, subject to independent critical review recorded separately. No numerical experiment, formal-kernel proof, literature novelty claim, controller change or execution permission is supplied.

**Result.** Adding an arbitrary class-common constant to each outgoing row preserves every gradient coordinate, ordinary clipped-Adam training at every finite valid horizon, and the complete ID-indexed vector of immediate and paired-recovery CE deletion effects. Nevertheless, the eligible minimum-raw-norm deletion ID can change strictly. The witness below uses six classes, eight active units and exactly representable initial parameter entries. It is an arbitrary valid state, not a claimed endpoint of the frozen seed convention.

## 1. Model, state and domain

Write parameters as W in R^(d×h), b in R^h, V in R^(h×6), c in R^6. For a finite nonempty minibatch X with valid labels y,

```
H = tanh(X W + 1 b^T),        Z = H V + 1 c^T,
P_ic = exp(Z_ic) / sum_r exp(Z_ir),
ell_i = log(sum_r exp(Z_ir)) - Z_i,y_i,      L = mean_i ell_i.
```

Stable max subtraction is algebraically equivalent and is the source expression. A full state includes the first and second moment arrays M,Q, coordinate ages A, and step/ID/birth/next-ID metadata. Assume finite parameters/M/Q, Q>=0, nonnegative integer ages <=step, distinct nonnegative stable IDs <next_id, correct array shapes, finite input rows, and labels0,...,5. Parameters and optimizer fields are interpreted as independent coordinate arrays over exact reals with the source's layout. An implementation bridge assumes ordinary independently stored blocks, as produced by initialization and preserved when cloning an unaliased state; adversarial storage aliasing between parameters and moments is outside this real-state model, even if a shallow validator accepts it. This does not claim exact real representability of every intermediate by float64.

For fixed finite a in R^h define T_a by V -> V+a 1_6^T, leaving W,b,c, M,Q,A and **all metadata** unchanged. Width, eligibility and ID ordering are therefore unchanged. All future minibatches and their order are prescribed and common. Training has no structural edits, parameter regularizer, weight decay or state-dependent stopping inside the prescribed interval.

The mathematical natural-age extension below is defined for every finite K. To retain the source's int64 counter contract as well, require `step_initial+K <= 2^63-1`; ages begin <=step and increase together. Beyond that range the literal source refuses another step, so no implementation-domain all-K assertion is made. Physical deletion must leave positive width; the candidate deletion rule further requires h>4. Our witness has h=8 and leaves7, within4–48.

## 2. Full gradients, clipping and Adam commute with T_a

For every example, transformed logits are Z_i+(H_i a)1_6. Their maximum shifts by the same scalar. The stable shifted logits, P, each ell_i, and any finite evaluation mean CE are equal. Class argmax predictions are also equal under the same deterministic tie convention, including tied logits.

This loss equality alone is not the update argument. Set R=(P-Y)/n, where Y is one-hot. Then **R1_6=0 exactly**, H is unchanged, and the source's full backpropagation formulas give

```
B   = (R V^T) elementwise-multiplied by (1-H^2),
g_W = X^T B,     g_b = 1^T B,     g_V = H^T R,     g_c = 1^T R.
```

Under the translation,

`R(V+a1_6^T)^T = RV^T + (R1_6)a^T = RV^T`.

Thus B and **all four raw gradient blocks are coordinatewise identical**. This includes the hidden/incoming gradients, not merely outgoing gradients or loss derivatives in the translation direction.

The source global norm and clipping multiplier are

`N = sqrt(sum_blocks sum_coordinates g^2)`,
`alpha = min(1, 5 / max(N,10^-300))`.

Equal blocks give equal N and alpha, including active clipping and N=0. Let G=alpha*g. For each coordinate, the actual ordinary Adam recurrence is

```
M+ = .9 M + .1 G,           Q+ = .999 Q + .001 G^2,
A+ = A+1,
Mhat = M+/(1-.9^(A+)),      Qhat = Q+/(1-.999^(A+)),
Delta = .003 Mhat/(sqrt(Qhat)+10^-8),      parameter+ = parameter-Delta.
```

Both states start with the same M,Q,A and have the same G, so their moments, ages, bias corrections and updates Delta are equal. Therefore W,b,c remain equal and the difference of V remains **the original constant** a1_6^T. Both step counters increase once; IDs, births and next_id do not change. Denoting one common-minibatch step by U_B,

`U_B(T_a s) = T_a(U_B s)`.

No moment rescaling, coordinate-dependent learning rate, changed epsilon or weighted replacement clipping is used. In particular, the proof does **not** assume that Adam's outgoing updates sum to zero across classes. They need not; equality of the two updates is sufficient to preserve their difference.

All real-arithmetic operations exist at every finite mathematical horizon. Inductively, finite X and parameters give finite logits and gradients. Stable exponentials have positive denominator; clipping is defined even at zero norm. Q+ remains nonnegative; after increment A+>=1, both bias-correction denominators are positive, and epsilon makes the update denominator strictly positive. Each update is finite. Consequently the commutation identity inducts over any prescribed finite batch sequence B_1,...,B_K, within the integer validity domain when source counters are retained. This is not a statement about finite-precision overflow or runtime guards.

## 3. Physical deletion and the complete paired endpoint vector

Let D_j remove the unit at the physical position carrying original stable ID j. It slices the matching W columns, b entries and V rows **in every parameter/moment/age group**, and slices IDs/births without renumbering. Output-bias parameters and optimizer state, step and next_id remain unchanged. If a_-j denotes a with that entry removed, the exact source slicing gives

`D_j(T_a s) = T_(a_-j)(D_j s)`.

Here j denotes the original stable identity, with the corresponding physical position located in each paired state. Those positions coincide before deletion; the survivors remain identically ordered. This is not a sequential deletion of several units.

Let F_K denote K ordinary updates under the prescribed common batch sequence; its input width can be h or h-1. For a fixed finite nonempty evaluation set E, define

```
I_j(s)   = L_E(D_j s) - L_E(s),
Rec_j,K(s) = L_E(F_K(D_j s)) - L_E(F_K(s)).
```

The unedited continued branch is trained from the same original full state, once, and serves as the common recovered reference. From the two commutation identities and CE invariance, **for every original unit ID j simultaneously**,

```
L_E(T_a s) = L_E(s),
L_E(D_j T_a s) = L_E(D_j s),
L_E(F_K(T_a s)) = L_E(F_K(s)),
L_E(F_K(D_j T_a s)) = L_E(F_K(D_j s)),
I_j(T_a s)=I_j(s),          Rec_j,K(T_a s)=Rec_j,K(s).
```

The equality holds already for each evaluation row's CE and hence for the entire per-row difference vector, its mean, and the complete ID-indexed vectors of immediate/recovered means. It does not assert that different j values have equal effects, nor that immediate and recovered effects coincide. The optimizer state in each deleted branch is inherited and sliced; zeroing it would be a different intervention.

This is precisely the utility endpoint connection in `engine.py:451–488`: streams120/121 are made once, one full continuation is cloned/refit, every unit is removed afresh from `selected`, and immediate/recovered CE is subtracted from selected/continued CE respectively. Earlier selected checkpoint epochs do not reset ages or step. For the unchanged development protocol,3102 fit rows and batch128 give25 minibatches per epoch, so the two-epoch endpoint is K=50. For the tiny n=2 engineering fixture it is K=2. Common absolute streams determine common finite batches; neither case requires numerical execution for this argument. Equal epoch/update budgets do not mean equal FLOPs for full and narrower branches, and the protocol still charges their different costs.

## 4. Strict six-class, eight-active-unit witness

Take d=5,h=8,C=6, W=0, every b_j=1, c=0. Put

`q=(1,-1,0,0,0,0)`, `t_j=(1,2,3,3,3,3,3,3)`, `V_j=t_j q`.

Use M=Q=0 and A=0 in all four blocks with distinct storage for each coordinate array, step0, IDs0,...,7, born0, next_id8. All initial real entries and integer metadata are exactly representable by their source dtypes. Second moments are nonnegative and ages<=step. Let the deletion event clock be8 (the legal end-epoch40 deletion slot). Every unit meets event-born>=2 and h>4. This is a valid supplied state/metadata configuration at that opportunity, not a claim that training reached it at epoch40.

All activations are t=tanh(1)>0. Every outgoing row is nonzero and class-centered, and each unit's class-centered logit contribution t*t_j*q is nonzero on every finite input. There is no dead padding. The squared raw outgoing norms are

`(2,8,18,18,18,18,18,18)`.

The source's lexicographic minimum `(norm_squared,stable_ID)` is strictly ID0. Now choose a=(2,0,...,0). Row0 becomes `(3,1,2,2,2,2)`, of squared norm26; all other row norms stay fixed. The norm list is

`(26,8,18,18,18,18,18,18)`.

The strict minimizer is now ID1. Minimum-norm ties are absent; the ties among the six other units cannot affect this change. Shapes, eligibility, moments, ages and IDs have not changed. The selector statement is conditional on the deletion opportunity being admitted; no gate acceptance or operational-budget claim follows from a norm calculation.

For a nonempty finite evaluation set with x=0 and label0 on every row (two rows suffice), full logits before translation are21t*q. The translated logits differ only by2t*1_6. Define

`f(u)=log(1+exp(-2u)+4exp(-u))`.

Then full CE is f(21t), deletion of ID0 has CE f(20t), and deletion of ID1 has CE f(19t). Since

`f'(u)=(-2exp(-2u)-4exp(-u))/(1+exp(-2u)+4exp(-u)) < 0`,

`I_1 = f(19t)-f(21t) > I_0 = f(20t)-f(21t) > 0`.

All remaining immediate effects equal f(18t)-f(21t)>0. The translated model has exactly the same fixed-ID vector. Thus changing the norm-selected ID can even change **which unequal immediate effect is selected**, while every fixed-ID effect remains unchanged. The recovered vector is invariant for any admissible finite K under any common fit batches, including a two-row x=0,label0 fit set. No recovered sign/order, numerical magnitude, .002-threshold outcome, or gate acceptance is established for this witness.

## 5. Interpretation and exact exclusions

For any row v with class mean m, the decomposition

`||v+a1_6||^2 = ||v-m1_6||^2 + 6(m+a)^2`

shows the source of representation dependence. The centered norm is invariant under these translations. This is only a mathematical invariant, not a recommendation to replace the selector, an improved usefulness estimator, or a new arm. The witness proves the raw-norm choice is not determined by the predictive distributions and complete fixed-ID CE utility vector alone on this valid-state domain.

This differs from the earlier moment-state obstruction, which holds parameters fixed but changes first moments and obtains different recovery effects. Here moments are identical and recovery effects are equal, while the selector changes. It differs from duplication, which changes width and required a transformed optimizer/clipping rule for its trajectory result; here width and ordinary Adam are unchanged. It also differs from newborn rotation/first-step geometry: class-common translation is an exact symmetry of the full smooth training dynamics, whereas hidden-block rotations are not a global tanh symmetry. No new literature novelty claim is made.

The fixed-seed initializer sets b=0 and draws W,V by `SeedSequence([seed,1,h])`; our b=1,W=0 witness is not asserted to be one of its outputs. A translated arbitrary initialization has a coupled fixed-width trajectory, but translation generally leaves the fixed initializer convention. No pair of specified-seed trained checkpoints, frequency of this phenomenon, or bad actual deletion in the frozen runs is proved.

There is **no full-controller equivariance**. The norm selector itself differs; growth scale uses mean raw outgoing norm clipped to[.05,2]. The cached ablation ranking's tolerance also depends on raw-logit/outgoing-magnitude bounds and is not shown invariant. After different selected deletions the paired states need not be related by T_a. The result also does not cover growth, survivor reselection, early stopping, changed batch order, regularization, optimizer replacement, journal/hash equality or arbitrary operational failures. Source float64 subtraction/row sums/backpropagation may round differently; overflow checks and strict gate boundaries require separate analysis. No bitwise, tolerance-level or observed numerical equality is claimed.

For the unchanged three-arm/all-unit experiment, raw norm is therefore a representation-dependent heuristic, while the exact-real fixed-ID immediate and two-epoch paired CE diagnostics are invariant under this specific translation. Keep reporting those endpoints separately for every selected candidate/scratch unit in each complete failure-free cohort, including cohorts failing feasibility, as R1 requires. No useful-unit, efficiency, generalization, controller superiority or global research/assurance gate is established by this branch result.
