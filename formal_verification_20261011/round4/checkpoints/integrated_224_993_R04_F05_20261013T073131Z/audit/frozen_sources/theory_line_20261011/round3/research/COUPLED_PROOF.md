# Conditional endpoint decisions from paired finite-Adam trajectories

Independent proof note, Round 3, 2026-10-11. All claims below are deterministic, in real arithmetic, and about empirical losses on the fixed selection data. They do not provide a population guarantee under repeated selection-set reuse. The tools are classical perturbation inequalities, not claims of a new optimizer or a novel general pruning principle.

## 1. Actual decision and paid information

The network is `tanh(XW+b)V+c`, all coordinates trainable, with softmax CE, gradient clipping at G=5, local-coordinate-age Adam (beta1=.9, beta2=.999, epsilon=1e-8), and shared minibatch order across structural candidates. Separate growth/deletion candidates are compared with continuation. At the common midpoint T, one epoch of every candidate is already paid for. The complete remaining continuation is also paid for; store its clipped gradient stream and intermediate state/loss checkpoints as needed. A candidate's remaining K updates are the computation to predict.

For candidate j, the final per-example loss is l_{j,i}, continuation loss l_{0,i} is known, paired gain is g_{j,i}=l_{0,i}-l_{j,i}, and the score is

    Q_j = mean_i(l_{j,i}) + .001 * width_j.

Continuation is always eligible. Growth eligibility is the strict inequality

    mean(g_j) > .002 + .5 * SE(g_j),
    SE(g) = ||P g||_2 / sqrt(N(N-1)), P=I-11^T/N, N>=2.

Deletion eligibility is mean(l_j-l_0)<=.002. The full-menu benchmark is the minimum score among branches eligible after their complete original refit, with the implementation's fixed tie order. Local selection regret is the selected eligible score minus this minimum. It is neither a statement about eventual training/test performance nor just an count of discarded eligible candidates.

The Round 2 state-pair counterexample does not give indistinguishability for this interface: its two full continuations have different final losses, and the executed continuation is now observed. Its original scope was an instantaneous interface on explicitly initialized Adam states, without actual-network reachability proved. No such counterexample is reused here.

### R3-C0: A common continuation shift cannot change the midpoint decision

Consider the endpoint estimate

    lhat_{j,end,i}=l_{j,mid,i}+(l_{0,end,i}-l_{0,mid,i}).

It adds the same mean to every midpoint score, so it leaves their ranking unchanged. Its estimated paired gain against the final continuation equals l_{0,mid,i}-l_{j,mid,i} for every row. Therefore it also leaves the midpoint paired-gain mean, paired SE, and growth/deletion eligibility unchanged. This follows by cancellation and applies to the continuation branch itself. Knowing the completed continuation is valuable information, but this particular common-shift use of it supplies no candidate-specific ranking correction. Both methods below add a candidate-specific signal. This is an algebraic boundary, not an originality claim.

## 2. A continuation-coupled surrogate

Flatten each candidate's parameters and optimizer state. Map the known clipped continuation gradient into this coordinate space by retaining coordinates with matching persistent neuron IDs, omitting deleted units, and zero-filling newly born units. The output bias coordinates map identically. This fixed map is a projection/zero-extension for the present operation set, so it does not increase the Euclidean norm. Let h_t be the mapped continuation gradient on remaining batch t.

Start the surrogate from the candidate's exact midpoint parameters, first/second moments, and coordinate ages. Pay for one candidate gradient g_1 on the first remaining batch. Define the fixed defect a=g_1-h_1 and the replay gradient

    gtilde_t = Clip_G(h_t+a),
    Clip_G(x)=x min(1,G/||x||_2), Clip_G(0)=0.

Update every surrogate parameter and inherited Adam coordinate using this stream. In particular, this is not output-only fitting or a frozen-hidden-feature approximation. At t=1 the replay gradient and update agree exactly with the candidate. At subsequent times, hidden-feature motion and gradient feedback are represented only to the extent that the replayed gradient stream captures them.

The decisive conditional assumption is a simultaneous residual envelope

    |g_{t,r} - gtilde_{t,r}| <= rho_{t,r},                 (A)

for all remaining steps and candidate coordinates r, where g_t is the candidate's *actual clipped* gradient at its actual state. The first residual is exactly zero. A universally valid but potentially weak choice is rho_{t,r}=G+|gtilde_{t,r}| for t>=2. A bound estimated from the first measured defect alone is not certified by that observation. Computing all actual future residuals is a shadow diagnostic that pays the refit one hoped to omit.

### R3-C1: Conditional coupled Adam error

Fix a coordinate, with equal exact and surrogate initial (theta_0,m_0,v_0), v_0>=0, age A>=0. Both update with the same positive learning rates eta_t and Adam constants 0<beta1,beta2<1, epsilon>0. For t>=1 define

    M_t = (1-beta1) sum_{s=1}^t beta1^(t-s) rho_s,
    B_t = sqrt((1-beta2) sum_{s=1}^t beta2^(t-s) rho_s^2),
    b_t = B_t / sqrt(1-beta2^(A+t)),
    Dtilde_t = sqrt(vtilde_t/(1-beta2^(A+t))) + epsilon,
    d_t = max{sqrt(beta2^t v_0/(1-beta2^(A+t))) + epsilon,
              Dtilde_t-b_t}.

Then d_t>0, and the coordinate error at endpoint K obeys

    |theta_K-thetatilde_K| <= E_K,

    E_K = sum_{t=1}^K eta_t/(1-beta1^(A+t)) *
          [M_t/d_t + |mtilde_t| b_t/(d_t Dtilde_t)].        (1)

The same formula applies coordinatewise using the actual local ages, including young growth coordinates. It encloses only the difference between a candidate and its continuation-coupled surrogate. If rho=0 it is zero, irrespective of how far either full trajectory travels.

Proof. Equal initial first moments and their linear recursions give |m_t-mtilde_t|<=M_t. Represent sqrt(v_t) as the Euclidean norm of the vector

    (sqrt(beta2^t v_0),
     sqrt((1-beta2)beta2^(t-1)) g_1, ...,
     sqrt(1-beta2) g_t).

The corresponding surrogate vector has the same initial coordinate. The reverse triangle inequality and (A) imply |sqrt(v_t)-sqrt(vtilde_t)|<=B_t. After bias correction this yields |D_t-Dtilde_t|<=b_t, while the retained initial variance gives the other lower bound in d_t. Consequently D_t>=d_t>0. Finally,

    |m_t/D_t - mtilde_t/Dtilde_t|
      <= |m_t-mtilde_t|/D_t
         + |mtilde_t| |D_t-Dtilde_t|/(D_t Dtilde_t).

Insert the bounds, divide by the common first-moment bias correction, multiply by eta_t, and sum the parameter-update differences. This proves (1). No smoothness assumption or neglect of feature motion occurs in this conditional result.

The epsilon floor makes the statement valid when old or new variances vanish, but such coordinates can make the enclosure useless. The observed surrogate denominator lower bound Dtilde_t-b_t is useful only when the residual bound is small enough. Standard clip-G is nonexpansive; if a raw-gradient envelope is available for a clipped replay construction, it can be transferred through that fact. This does not itself produce the missing envelope (A).

### R3-C2: Coupled hidden-motion and per-example CE intervals

Reshape endpoint coordinate errors from (1) into nonnegative E_W,E_b,E_V,E_c. Let all tilded parameters be the known surrogate endpoint. On input row x_i define

    Htilde_i = tanh(x_i Wtilde + btilde),
    q_{i,j} = sum_d |x_{i,d}| E_{W,dj} + E_{b,j},
    e_{H,i,j} = min(q_{i,j},2),
    u_{H,i,j} = min(1, |Htilde_{i,j}|+e_{H,i,j}).

Then the true candidate's hidden value differs from Htilde by at most e_H. A direct logit-coordinate radius is

    e_{Z,i,k} = sum_j [e_{H,i,j}|Vtilde_{j,k}|
                      +u_{H,i,j}E_{V,jk}] + E_{c,k}.

One may use these radii in class contrasts. A tighter directly coupled contrast radius, which preserves the known surrogate contrast cancellation, is

    R_{i,k} = sum_j [e_{H,i,j}|Vtilde_{j,k}-Vtilde_{j,y_i}|
                    +u_{H,i,j}(E_{V,jk}+E_{V,j,y_i})]
              +E_{c,k}+E_{c,y_i},       k!=y_i.            (2)

Set ztilde=Htilde Vtilde+ctilde and

    L_i = log(1+sum_{k!=y_i} exp(ztilde_{i,k}-ztilde_{i,y_i}-R_{i,k})),
    U_i = log(1+sum_{k!=y_i} exp(ztilde_{i,k}-ztilde_{i,y_i}+R_{i,k})). (3)

Then L_i<=l_i<=U_i for the candidate's actual endpoint CE.

Proof. Tanh is 1-Lipschitz and takes values in [-1,1], giving the hidden bounds. For each contrast, expand its true-minus-surrogate value as hidden error times surrogate outgoing contrast, plus true hidden value times outgoing contrast error, plus output-bias contrast error. Absolute values give (2). CE is the log of one plus the sum of exponentials of the incorrect-class contrasts, so monotonicity gives (3). This is an endpoint consequence of a coupled trajectory error, not an enclosure of two entire unrelated networks. Stable log-sum-exp must be used in floating-point code; a formally outward-rounded implementation is a separate obligation.

## 3. An alternative when universal gradient envelopes are vacuous

The following predictor works directly with *paired* per-example losses along the common schedule, avoiding the accumulation of coordinate movement bounds. It changes the assumption, not the truth of an observed heuristic into a certificate.

Let d_{t,i}=l_{candidate,t,i}-l_{continuation,t,i}. Candidate and continuation are both observed at the midpoint T and at an earlier paid-prefix time T-h, h>=1. The earlier continuation can be saved during its paid run. A candidate gate forward at the earlier time is an additional cost when not already stored. Let

    v_i=(d_{T,i}-d_{T-h,i})/h,
    dhat_i=d_{T,i}+K v_i.

### R3-C3: Sharp paired-loss secant remainder

Assume the simultaneous discrete-curvature bounds

    |d_{s+1,i}-2d_{s,i}+d_{s-1,i}| <= C_i                (B)

for every i and every integer s=T-h+1,...,T+K-1. Then

    |d_{T+K,i}-dhat_i| <= K(K+h) C_i/2.                   (4)

The coefficient is sharp: equality is attained by a quadratic loss-difference sequence with constant signed second difference C_i.

Proof. Write u_{r,i}=d_{r,i}-d_{r-1,i}. The observed secant is h^{-1} sum_{j=0}^{h-1}u_{T-j,i}. By telescoping (B),

    |u_{T+k,i}-u_{T-j,i}| <= (k+j)C_i.

Sum this over k=1,...,K and average over j=0,...,h-1. The total coefficient is K(K+1)/2+K(h-1)/2=K(K+h)/2. A sequence with u_r affine and slope C_i makes all differences have the same sign and attains equality.

Since final continuation losses are known, candidate-loss intervals are

    L_i=max(0,l_{0,T+K,i}+dhat_i-r_i),
    U_i=l_{0,T+K,i}+dhat_i+r_i,  r_i=K(K+h)C_i/2.         (5)

Under (B), U_i is nonnegative; a negative computed U_i signals a violated assumption or numerical implementation issue. For an uncertified heuristic output, do not disguise an inconsistent interval by calling it a certificate.

If the paid prefix is split into lengths h1 and h2 with two observed secants v1,v2, the quantity

    Chat_i=2|v2_i-v1_i|/(h1+h2)

equals the absolute second difference for an exact quadratic sequence. It is only an estimate: cancellations in the prefix or changes in future batches/optimization may make it arbitrarily smaller than the maximum curvature required by (B). Thus substituting Chat into (4) is a falsifiable heuristic, not a proved bound. Observed endpoint coverage does not prove the per-step curvature hypothesis. A failed endpoint interval refutes its adequacy for that case.

This alternative uses paid trajectory pairing and hidden-parameter training implicitly through actual losses. It does not require a fixed dictionary or a linearized neural model. It remains conditional because the needed future curvature has not been certified. If it fails on full-refit shadows, it supplies no theorem-based reason to skip those refits.

## 4. Actual growth/deletion eligibility, including empirical SE

### R3-C4: Eligibility intervals

Suppose either preceding construction or another sound procedure provides simultaneous per-example endpoint intervals L_i<=l_i<=U_i for one candidate. Choose any central loss vector lhat_i within these intervals. Define

    ghat_i=l_{0,i}-lhat_i,
    r_i=max(lhat_i-L_i,U_i-lhat_i),
    kappa=||r||_2/sqrt(N(N-1)),
    Glow=mean(l_0-U), Ghigh=mean(l_0-L), S=SE(ghat).

Then the actual growth eligibility statistic F=mean(g)-.5 SE(g) lies in

    [Flow,Fhigh] =
    [Glow-.5(S+kappa), Ghigh-.5 max(0,S-kappa)].            (6)

Hence Flow>.002 certifies growth eligibility and Fhigh<=.002 certifies ineligibility; otherwise abstain. For deletion, mean(L-l_0)>.002 certifies ineligibility, and mean(U-l_0)<=.002 certifies eligibility; otherwise abstain.

Proof. The mean gain is in [Glow,Ghigh]. Since P is an orthogonal projection,

    |SE(g)-SE(ghat)| <= ||P(g-ghat)||_2/sqrt(N(N-1))
                     <= ||r||_2/sqrt(N(N-1))=kappa.

SE is nonnegative. Combining these bounds gives (6). The strict and weak endpoint inequalities above match the controller exactly. This includes the empirical paired-SE term; replacing growth eligibility by a mean-only rule would be a different controller.

If a secant central estimate is outside a nonnegative loss interval after intersecting with l>=0, choose its coordinatewise projection onto the interval before applying this lemma. The theorem only needs lhat inside. This adjustment does not certify an interval whose underlying curvature assumption is false.

## 5. Abstain-and-refit with endpoint score regret

### R3-C5: Deterministic local regret rule

Let B be the exact score of an already fully evaluated eligible branch; paid continuation always supplies one. Let epsilon_regret>=0. For each not-yet-completed branch j, a sound rule may discard it if either

1. the branch is certified ineligible by R3-C4; or
2. its score lower bound mean(L_j)+.001 width_j is at least B-epsilon_regret.

Fully refit every remaining uncertain branch, apply the original eligibility constraints to their exact endpoints, and choose the minimum exact score among these and the incumbent. If all stated intervals are simultaneously valid, the selected branch is eligible and its local score regret against the original full menu is at most epsilon_regret.

Proof. Let Q_selected<=B be the score returned after exact evaluation. Any discarded eligible branch can only have been discarded under condition 2, so its score is at least B-epsilon_regret>=Q_selected-epsilon_regret. Any completed eligible branch has score at least Q_selected by the selection rule. This includes the full-menu optimum and proves the bound. If B improves during the process, a discard made against its older, larger value remains valid. There is no multiplication of regret by the number of discarded candidates.

At epsilon_regret=0 this proves score optimality, not necessarily preservation of the implementation's preferred branch in an exact score tie. To preserve the original tie-selected winner, use strict lower-bound domination or incorporate the known tie order explicitly. With positive epsilon_regret, a full-rule winner may intentionally be omitted within that local gap. Report winner misses, eligible candidates omitted, local score gaps, and eventual test effects as different quantities.

The rule is useful only when the bounds actually discharge some candidates for less work than their omitted fitting. Always-refit is a valid abstention fallback. A heuristic interval with measured coverage is not a sound instance of this theorem.

## 6. Computational and scientific boundaries

Gradient replay costs one additional candidate gradient evaluation per branch beyond its paid midpoint (the resulting first update is also genuine fit work), O(KP_j) optimizer arithmetic, and endpoint gate forwards. Store O(KP_0) continuation gradients, or stream them while all candidate surrogates are live. No candidate future gradients beyond the anchor are used by the predictor. The universal envelope is cheap and valid but may be vacuous; shadow residual envelopes are informative diagnostics but are not pre-decision certificates.

The secant alternative adds a gate forward at one earlier candidate prefix checkpoint if initial and midpoint losses already exist; it uses no remaining candidate fit batches. The full continuation must supply matching per-example losses at the same prefix checkpoints. Verifying all future per-step curvatures by running the candidate defeats the intended compute saving and belongs only to diagnostic shadow accounting.

Neither method is statistically calibrated by the repeated structure split. Source hashes, event IDs, actual candidate menu, shared batch stream, and endpoint eligibility must be preserved in any diagnostic. Testing a different comparison, using test outcomes to select curvature assumptions, or ignoring rejected-proposal cost would not validate these claims.

Paper proof status: R3-C0 is an unconditional algebraic identity. R3-C1 through R3-C5 are proved conditional statements in this note; (A) and (B) are explicit hypotheses, not established properties of the trained learner. The clipped universal residual envelope is unconditional for the implemented clip rule, but power is an empirical question. No claim is Lean-verified here. Closest tools are standard Adam recursions, reverse-triangle perturbation bounds, nonlinear Lipschitz propagation, discrete Taylor remainders, and lower-bound elimination. Conditional finite-horizon elimination/regret bounds already have predecessors such as Hyperband; R3-C5 must not be advertised as a new general allocation theorem. External originality is not asserted.

## 7. Small independent formula checks

`check_coupled_lemmas.py` runs with the existing project NumPy environment and writes `coupled_lemma_checks.json` beside itself. The completed run checked 1,700 coupled Adam steps, 1,100 nonlinear per-example CE enclosures, 100 paired-SE eligibility intervals, and 64 exact rational equalities attaining the curvature coefficient. Every check passed. The largest realized coordinate parameter-error/bound ratio in the random checks was .90897. These computations corroborate formulas; they do not establish either future-residual hypothesis (A), future-curvature hypothesis (B), empirical usefulness, or external originality.

Primary algorithm and allocation sources: [Kingma and Ba, Adam, Algorithm 1](https://arxiv.org/pdf/1412.6980); [Li et al., Hyperband, JMLR 2018](https://jmlr.org/papers/volume18/16-558/16-558.pdf). The latter already studies finite-horizon approximate selection under trajectory/convergence assumptions. The present note specializes elementary bounds to this controller's exact empirical eligibility and width-penalized score, and does not claim the generic conditional-selection framework is new.
