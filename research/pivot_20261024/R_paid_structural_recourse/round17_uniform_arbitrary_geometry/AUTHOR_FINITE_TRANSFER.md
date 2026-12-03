# R17 finite-transfer author: entropy control on arbitrary finite geometry

Status: **strict partial; participating author development, not an independent review**. This file proves finite inequalities for every source in the frozen R17 domain and a common finite nested block construction. It does **not** prove the requested actual complete-history quarter-power bound, and it does not give a negative all-history family. The missing path and original-optimum comparison are stated explicitly below.

Only this author file was written. The live `research/continuous_20261012/STOP.json` path was checked before development and immediately before the first write; it was absent. All calculations are analytic. Scientific numerical source or candidate evaluations, enumeration, scans, simulations, training, external research, installation, paid work, and uploads are **0**. This is the first stable write; its actual bytes must be archived before any subsequent edit.

## 1. Notation and the exact claims

Fix arbitrary N >= 5, equal masses 1/N, and strictly ordered 0 < x_1 < ... < x_N < 1. Put

    h(x) = -x log x - (1-x) log(1-x),
    H0 = (1/N) sum_i h(x_i),
    theta_i = arcsin(sqrt(x_i)),
    Delta_i = theta_(i+1) - theta_i.

All logarithms are natural. For a contiguous set C of original atoms, let w_C = |C|/N, let its original posterior mean be mu_C, and put

    G(C) = w_C h(mu_C) - (1/N) sum_(i in C) h(x_i).

Thus for any actual contiguous partition P,

    R(P) = H0 + sum_(C in P) G(C).                     (1)

The original U_k remains the optimum over all original noncontinuous at-most-k partitions. In particular U_k >= H0. No interpolated distribution below is substituted for that source or that optimum.

The finite claims are:

1. With at most the single gap separating x <= 1/2 from x > 1/2 excluded, an exact discrete Fisher-gap functional is bounded by an absolute constant times H0^(1/5).
2. Every actual finite cell satisfies G(C) <= w_C times its squared angular diameter, with constant one, without smoothness or endpoint restrictions.
3. One finite forest of contiguous blocks, with actual atom-gap subdivisions and no divisibility condition, has a uniform entropy-normalized geometric bound at **every** frontier. Its creation as a physical system is not presumed free.
4. These estimates close the entropy normalization in a precisely stated conditional block budget. They do not supply the local histories, capacity scheduling, or comparison to original U_k needed to invoke that budget.
5. An explicit analytic eight-atom example shows why imposing even a natural interior block boundary can destroy the required same-capacity comparison to U_k.

## 2. Exact discrete entropy inequality, with one central exception

Let

    r = max { i : x_i <= 1/2 },

with r=0 if the set is empty. If 1 <= r < N, call edge r the central edge and remove it from the set E of retained edges. Otherwise retain every edge. Then

    I_E := N^(-3/5) sum_(i in E) Delta_i^(2/5)
         <= 2 (pi/2)^(2/5) H0^(1/5).                  (2)

Consequently, for every 0 < epsilon <= 1/2,

    I_E^(5/4) / (epsilon H0)^(1/4)
         <= 2^(3/4) sqrt(pi) epsilon^(-1/4).           (3)

Every subset of E satisfies the same bounds. The convention at an atom x_r=1/2 is intentional: edge r is removed when there are atoms to its right, so that atom's entropy is not charged from both sides.

### Proof

On each retained open angular interval (theta_i,theta_(i+1)), define the auxiliary density

    rho(theta) = 1/(N Delta_i),

and set rho=0 elsewhere. This is an ordinary piecewise constant density, constructed exactly from the finite source. It need not have total mass one; its mass p=|E|/N is at most one. It is used only to prove an inequality about the displayed finite sum.

For left-half retained edges, h(sin^2 theta) is increasing and its maximum is h(x_(i+1)). For right-half retained edges it is decreasing and its maximum is h(x_i). The left edges use distinct upper endpoints with index at most r. The right edges use distinct lower endpoints with index at least r+1. The endpoint assignments are therefore injective, including the x_r=1/2 case. If all atoms are in one half there is just one of these assignments. Hence

    H_tilde := integral h(sin^2 theta) rho(theta) dtheta
              <= H0.                                 (4)

Let d(theta)=min(theta,pi/2-theta). Concavity of h and the sine chord inequality give

    h(sin^2 theta) >= min(sin^2 theta,cos^2 theta)
                    >= 4 d(theta)^2/pi^2.

Set A=(pi/2) sqrt(H0), which is strictly positive, and v=1+d^2/A^2. From p<=1 and (4),

    integral rho v <= 2.

Also

    integral_0^(pi/2) v^(-3/2) dtheta
      <= 2A integral_0^infinity (1+u^2)^(-3/2) du
       = 2A.

Hölder, with exponents 5/3 and 5/2, now yields

    integral rho^(3/5)
      <= (integral rho v)^(3/5)
         (integral v^(-3/2))^(2/5)
      <= 2 A^(2/5).

The integral on the left is exactly I_E. This proves (2), and raising it to the power 5/4 proves (3). The argument is finite, with no limit, sampling, small-gap expansion, entropy floor, or atom subdivision.

### What the exception means

Including every gap in (2) is false with a universal constant. For fixed N, choose some strictly ordered atoms tending to zero and the rest tending to one. Then H0 tends to zero, while the central angular gap tends to pi/2. Its contribution N^(-3/5) Delta_r^(2/5) stays bounded away from zero. This analytic family is an obstruction to the unmodified inequality, not to the R17 movement bound: one actual cut can separate the two sides.

The exact full-edge estimate is

    N^(-3/5) sum_(i=1)^(N-1) Delta_i^(2/5)
      <= 2 (pi/2)^(2/5) H0^(1/5)
         + N^(-3/5) (pi/2)^(2/5).                     (5)

For example, H0 >= c/N^3 absorbs the second term into

    [2+c^(-1/5)] (pi/2)^(2/5) H0^(1/5).

For smaller H0, establishing that a suitable existing physical token already removes the central edge is a separate original-risk argument. The coordinator communicated a proposed proof through qualified initial P2 and is authoring that argument separately. It is not assumed in the proof of (2), and this file does not claim that arbitrary central cuts may be installed for free.

## 3. A uniform exact local Jensen bound

For any actual cell C, put a=min_(i in C) x_i, b=max_(i in C) x_i, alpha=arcsin(sqrt(a)), and beta=arcsin(sqrt(b)). Then

    0 <= G(C)
      <= w_C [(sqrt(b)-sqrt(a))^2
               +(sqrt(1-a)-sqrt(1-b))^2]
      <= w_C (beta-alpha)^2.                          (6)

This includes singleton cells, where both sides are zero. No regular spacing or restriction on the distribution of atoms inside the cell is required.

### Proof

For a nonsingleton cell, choose the fixed auxiliary Bernoulli report q=(a+b)/2. The mean mu_C minimizes average Bernoulli relative entropy, and log u <= u-1 gives D(P||Q) <= chi^2(P,Q). Therefore

    G(C)/w_C
      = average_(i in C) D(Ber(x_i) || Ber(mu_C))
      <= average_(i in C) D(Ber(x_i) || Ber(q))
      <= (b-a)^2 / [4q(1-q)]
       = (b-a)^2 / [(a+b)(2-a-b)].                    (7)

The identity

    (sqrt(b)-sqrt(a))^2 +(sqrt(1-a)-sqrt(1-b))^2
      = (b-a)^2 [1/(sqrt(a)+sqrt(b))^2
                  +1/(sqrt(1-a)+sqrt(1-b))^2]

and (sqrt(s)+sqrt(t))^2 <= 2(s+t) show that this squared Hellinger distance is at least the final expression in (7). It also equals

    2-2 cos(beta-alpha)
      = 4 sin^2((beta-alpha)/2)
      <= (beta-alpha)^2.

This proves (6).

Consequently, any actual partition P satisfying

    sum_(C in P) w_C (theta_max(C)-theta_min(C))^2
       <= epsilon H0                                  (8)

has R(P) <= (1+epsilon)H0 <= (1+epsilon)U_|P|. If this partition has already been physically reached at a required output capacity at most N-1, one actual S per subsequent required stage gives a valid zero-E-cost suffix through N-1: refinement decreases the exact TOTAL risk. The additional mathematical refinement to N singleton cells is outside the frozen complete history and is not executed by this suffix. This gives a rigorous terminal certificate, but no bound on the cost or capacity needed to reach it.

The range in (6) cannot in general be replaced by a constant times the within-cell angular variance. For one posterior near a positive fixed b and many posteriors tending to zero, the Jensen gap contains the rare-event factor p log(1/p), while the angular variance is only of order p. This is another reason a finite cell cannot automatically inherit a smooth Fisher quadratic approximation. This observation is asymptotic algebra, not a numerical source evaluation.

## 4. One common finite block forest and a uniform frontier inequality

The following construction is valid for arbitrary original finite atoms. Its roots are **bookkeeping blocks**, not newly installed physical boundaries.

Separate the atoms into x<=1/2 and x>1/2. On each side let d_i=min(theta_i,pi/2-theta_i). For every integer s>=0, use the angular band

    (pi/4) 2^(-s-1) < d_i <= (pi/4) 2^(-s).           (9)

Each nonempty band on each side is a contiguous atom block. There are finitely many occupied bands, at most N. In each root block recursively split its atom list at a median gap until singleton leaves. This is a finite laminar forest on the original indices. All subdivisions are actual atom gaps, and the median rule applies to every positive integer block size without any divisibility assumption. The singleton x_i=1/2, if present, belongs to the left side and has no duplicate assignment.

For every node B in this forest,

    max_(i in B) h(x_i) <= 4 min_(i in B) h(x_i).       (10)

Indeed, on either side use the reflected posterior y=sin^2 d in (0,1/2]. Within a root band d_max/d_min<2, so

    y_max <= 4 y_min.

Concavity and h(0)=0 imply h(y_max)/h(y_min) <= y_max/y_min <=4. The entropy is increasing on (0,1/2], and every descendant inherits the same extrema ratio. This proves (10).

Let F be **any** frontier of this same forest: its blocks are disjoint, consecutive, and cover all original atoms. For B in F define

    w_B = |B|/N,
    ell_B = theta_max(B)-theta_min(B),
    a_B = (ell_B/w_B)^2,

with ell_B=a_B=0 on singleton blocks. Then, simultaneously for every such frontier,

    S_F := sum_(B in F) w_B a_B^(1/5)
          = sum_(B in F) w_B^(3/5) ell_B^(2/5)
          <= 2*4^(1/5) (pi/2)^(2/5) H0^(1/5).         (11)

### Proof

For each nonsingleton B put constant density w_B/ell_B on its endpoint interval [theta_min(B),theta_max(B)]. These intervals are disjoint except possibly at endpoints. The density's mass is the sum of the nonsingleton w_B, at most one. Its entropy integral is bounded by

    sum_(B in F) w_B max_(i in B) h(x_i)
       <= 4 sum_(B in F) (1/N) sum_(i in B) h(x_i)
        = 4 H0,                                       (12)

where the first inequality uses monotonicity within a posterior half and the second uses (10). The same Hölder proof as in Section 2, now using entropy bound 4H0, gives (11). Its integral of rho^(3/5) is exactly S_F.

This is a bound for genuine disjoint finite blocks, not overlapping two-atom edge blocks. It is uniform over all choices of frontier, including highly irregular spacing and arbitrarily small endpoint distances. It does not assert that the auxiliary uniform density has the same means, original entropies, optimizer, or physical cuts as the atomic source.

The exact finite risk certificate for each frontier remains

    R(F)-H0 = sum_(B in F) G(B)
             <= sum_(B in F) w_B ell_B^2.              (13)

All frontiers and the singleton limit belong to one common finite forest. If a frontier already consists of actual cells, moving to one of its refinements by S uses original gaps; if a proposed regrouping uses existing physical cell boundaries, that regrouping alone requires no token motion. Otherwise the forest is only an analytic object. Equation (11) does not authorize adding its root cuts or intermediate cuts without the required S or E actions.

## 5. What the finite inequalities would close in a block budget

Here is an exact conditional consequence, stated to isolate the remaining theorem. Fix one frontier F and put delta=epsilon H0 and S_F=sum_B w_B a_B^(1/5). If S_F>0, define the particular optimized allowance vector on its positive-a_B blocks by

    delta_B^* = delta w_B a_B^(1/5) / S_F.             (14a)

Its entries are positive and sum to delta. Assume that **one compatible global construction, with its original-risk comparison and actual cost certificates, is available at this very vector**. Specifically it must supply simultaneous local histories in the actual blocks, account for initial access and changes of block system, schedule global capacities with exactly one S per stage, permit these absolute allowances in the original TOTAL-risk comparison, and certify for those same histories

    M_B <= C0 w_B (w_B a_B/delta_B^*)^(1/4).           (14)

Blocks with a_B=0 are assumed to have zero M_B in this conditional cost certificate and need no allowance. The premise is not supplied by certificates for some different fixed allocation. Under the stated availability premise, direct substitution of (14a) gives

    sum_B M_B
      <= C0 delta^(-1/4) S_F^(5/4)
      <= C0 2^(5/4) sqrt(pi) epsilon^(-1/4).           (15)

The algebraic minimization identity behind that choice, for S_F>0, is

    min_{delta_B>0, sum delta_B=delta}
      sum_B w_B^(5/4) a_B^(1/4) delta_B^(-1/4)
       = delta^(-1/4) S_F^(5/4),

where the sum and minimization use only positive-a_B blocks. Holder proves the lower bound and (14a) attains it. This identity alone does not turn an upper certificate at one allocation into a certificate at its infimum. If S_F=0, the algebraic sum is zero; a zero actual-cost conclusion still requires the zero-cost premise, not merely that scalar identity. The constant in (15) follows from

    [2*4^(1/5)(pi/2)^(2/5)]^(5/4)
       = 2^(5/4) sqrt(pi).

If a stronger local certificate uses ell_B^2 in place of a_B and is available at the same vector (14a), (15) still follows since 0<w_B<=1 implies ell_B^2<=a_B. Thus neither endpoint concentration nor arbitrarily many occupied bands forces a logarithm in this conditional sum. Costs outside the supplied M_B certificates are not bounded by minimizing their right sides.

This is not a physical theorem. In particular:

1. No local result (14) is proved here for an arbitrary atomic posterior shape. A block of equal-mass atoms can have arbitrary gaps, so its smooth cubic model is unproved.
2. The forest roots may contain arbitrarily many boundaries. They cannot all be imposed at a small global capacity, and original U_k does not honor them.
3. A frontier-dependent application cannot be summed independently over every epoch. Doing so could reuse the full error budget or pay the same mass repeatedly without a global bound. One needs one coherent allocation and a summable chronological cost, or a correctly proved replacement.
4. No per-capacity risk estimate R(P_k)-U_k is obtained from (11). The comparison (13) is a terminal-to-H0 certificate; before it is small enough, it does not yield near-optimality at that capacity.
5. Even if all these inequalities hold, the actual token injection, old-state transport, one-S schedule, E buffers, and every repeated charge must still be supplied for the same full history.

These are missing mathematical hypotheses, not offline bookkeeping costs. The new finite theorem closes a normalization gap in R16's continuous diagnostic, while leaving the physical construction gap explicit.

## 6. Why mandatory block boundaries do not preserve original U_k

This analytic example rules out one tempting inference from the block inequalities. Let N=8 and 0<eta<=1/256, and take equal-mass original posteriors

    1/4-3eta,  1/4-eta,
    1/2-3eta,  1/2-eta,  1/2+eta,  1/2+3eta,
    3/4+eta,   3/4+3eta.                              (16)

They are strictly ordered and interior. The three natural clusters are atoms 1-2, 3-6, and 7-8. The original contiguous three-cell comparator with cuts 2 and 6 has each cell's posterior range at most 6eta. All atoms lie in [1/5,4/5], where -h''<=25/4<7. The exact variance remainder therefore gives

    U_3 <= H0 + (7/2)*(6eta)^2/4
         <= H0 + 32 eta^2.                            (17)

Now require an actual three-cell partition to contain cut 4, the gap crossing x=1/2. Only one further cut remains, so at least one of the two natural separating gaps 2 and 6 is absent. Its adjacent atoms then lie in the same cell and differ in posterior by at least 1/4-2eta >= 1/8.

For any two equal original atoms with posterior difference D, strong concavity -h''>=4 gives their combined Jensen excess at least D^2/N. Merging further atoms cannot reduce this pair's contribution: for every common report q, the sum of their two KL terms is at least its minimum at their own mean, and the other atoms' KL terms are nonnegative. Consequently every three-cell partition containing cut 4 satisfies

    R(P)-H0 >= (1/8)*(1/8)^2 = 1/512.                 (18)

Take any 0<epsilon<=1/2048. Since U_3<=log 2<1 and eta<=1/256,

    (1+epsilon)U_3-H0
       <= 32eta^2+epsilon
       <= 1/1024
        < 1/512.                                     (19)

Thus **no** three-cell output that retains this mandatory central cut meets the original (1+epsilon)U_3 requirement. This is a finite uniform source statement using no endpoint or entropy degeneration. It does not say the allowed history class is empty, and it is not an all-history lower bound. It says that installing a convenient universal band boundary and then optimizing only inside its blocks can change the benchmark enough to invalidate a same-capacity claim.

This example also explains why the central-edge exception in Section 2 cannot always be removed by simply declaring a central cut. A separate proof that the relevant cut already belongs to a qualifying actual initial state, or a paid and quality-compatible schedule for that cut, is necessary.

## 7. Retained failed routes and exact scope

* **All-gap interpolation without an exception:** false as H0 tends to zero on a two-endpoint source. Equation (5), not an H0-only bound, is the unconditional statement for all gaps.
* **Smoothing the finite quantile as a source reduction:** rejected. The auxiliary density proves scalar inequalities only; it changes cell means, atom indivisibility, and potentially U_k. No rounding or transport is deduced from it.
* **Using local angular variance with a universal coefficient:** fails for a rare positive posterior among many near-zero atoms; the entropy gain can have an additional log(1/p) factor. The range certificate (6) remains valid.
* **Free root or epoch interfaces:** rejected. A laminar analytic forest is not a supply of permanent tokens. Subdivision is costless only as bookkeeping over cuts already physically present.
* **Near-optimality inside every fixed block implies original near-optimality:** false at the same capacity, as (16)-(19) demonstrate.
* **Summing independently optimized per-frontier budgets:** not established. The same chronological history, capacity allocation, error budget, and repeated transport accounting remain necessary.
* **Rounding the old Fisher-flat family:** not attempted or claimed. All finite inequalities here apply to arbitrary original posterior geometry, but they are partial ingredients rather than a completed arbitrary-geometry path.

The original scientific target remains open in this contribution: an attained full original history with M<=C epsilon^(-1/4), or a genuine family whose normalized infimum over all allowed histories diverges. Neither terminal cell count, a static potential, nor the finite functional I_E or S_F is substituted for actual M.

No transient risk cap or J restriction has been introduced. All actual risk references are TOTAL risk, including H0. A hypothetical application must still report stage entries and every old, merged, repartitioned, and buffer service state against the original new-stage U_K, use W<=K+1, preserve token order, and count every repeated crossed original mass.

## 8. Exact content-read inventory and separate resources

The following eight files were read in full; this is the complete bounded content-source inventory for this author contribution:

1. `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/QUESTION.md`
2. `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/OPERATION_PROTOCOL.md`
3. `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/QUALITY_ADDENDUM.md`
4. `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/DISPATCH.json`
5. `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/DISPATCH_MESSAGE.md`
6. `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/COORDINATOR_ACCEPTANCE.md`
7. `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/AUTHOR_MULTISCALE_DYNAMICS.md`
8. `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/AUTHOR_JOINT_PATH_UPPER.md`

The live STOP path was checked and absent; no historical STOP file was read. Filename-only discovery returned prior filenames without opening their contents. Initial relative-path attempts from the tool's default directory returned missing-path results; the actual reads and STOP checks then used the explicit workspace directory. No M67 file, other chat, global control, frozen input, or prior-round delivery was edited.

Author coordination messages discussed the one-central-gap issue, the coordinator's separate qualified-P2 argument, and the scope of the finite forest. They were participating derivation, not independent review. No formal review was consumed by this author.

Source reads, symbolic reasoning, selection of this analytic route, author coordination, writing, byte hashing, and manuscript storage are separate costs; they are not claimed free because a conditional mass bound holds. A future physical theorem would also have to account separately for source access, original optimal/candidate evaluation and rejection, exact comparison precision, schedule selection, token routing, risk reporting, and logs. No such runtime is bounded here. The scientific numerical/source/candidate-evaluation, enumeration, scan, simulation, training, external-search, installation, paid, and upload counts remain zero.

Delivered result: the universal finite inequalities (2), (6), and (11), their conditional normalization consequence (15), the exact finite boundary obstruction (16)-(19), and the remaining physical hypotheses. Preserve this first-write byte image before any editorial or scientific revision.
