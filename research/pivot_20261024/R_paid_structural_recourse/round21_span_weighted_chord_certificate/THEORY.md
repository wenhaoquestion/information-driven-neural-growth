# R21 — Exact-anchor span certificates: strict partial results

This is the central author synthesis for P09-R21-SPAN-WEIGHTED-CHORD-CERTIFICATE. Neither frozen endpoint is proved. The positive endpoint would give a single complete certificate with an absolute bound C epsilon^(-1/4) for every source. The negative endpoint would require epsilon_n^(1/4) inf_C Lambda to diverge on a genuine strict uniform family. The results below establish neither statement, and do not replace the original full-history class by this certificate class.

The new scientific content is (i) a quantitative exact-optimum stability lemma and a cheap exact-anchor certificate on a relative-risk plateau family; (ii) a genuine obstruction to a specific continuous cell-mass-potential batch estimate; and (iii) a true-source all-certificate proxy floor with an exactly computed infimum, despite vanishing complete physical movement. The occupancy and overhead identities organize the cost but are not counted as independent scientific endpoints.

## 1. Frozen quantities and the accepted batch

All actual source atoms have mass 1/N, N>=5, with strictly increasing posteriors in (0,1). Binary entropy uses natural logarithms. R is complete TOTAL risk, H0 is original intrinsic entropy, and U_k is the original unrestricted deterministic at-most-k optimum, including noncontinuous competitors. Accepted exact continuous representatives do not change this benchmark.

A certificate starts at one free exact continuous P2, inherits its actual state and permanent tokens between exact anchors, and in every batch selects a maximum-common-cut exact target. Its cutword is split at every QQ, including zero-P singleton-Q chains. The maximum CURRENT marginal-gain order and the cheaper of the two permitted physical directions are mandatory, with all ties allowed. Every integer on each original endpoint chord must satisfy the original multiplicative (1+epsilon)U_k condition. A uniform additive epsilon H0 condition is sufficient but is not imposed as an extra restriction. Completion means N-1, or an exact anchor already below (1+epsilon)H0 followed by an actual S-only tail.

For one chain q0<p1<q1<...<pr<qr, the accepted R20 result gives legal directional charges L_e,R_e with

    L_e+R_e=(qr-q0)/N.

The certificate executes the cheaper direction. Its proxy is half the sum of the spans of all actual chains of all batches, with repeated spans paid again:

    Lambda=(1/(2N)) sum_batches sum_chains (qr-q0),   M_full<=Lambda.

The R20 actual-batch risk and physical construction are used in their accepted scope, not re-reviewed here. The accepted complete bound <3(epsilon H0)^(-1/4) still depends on H0; this round does not remove that dependence.

## 2. What half-span actually measures

Every nontrivial chain interval (q_(i-1),q_i] is a full target cell containing the exclusive old cut p_i in its interior. A common cut cannot occur inside such a changed block, and no PP excludes two exclusive old cuts in one target cell. Conversely every target cell that contains an old cut appears exactly once this way. Hence

    Lambda_batch = (1/2) sum_target_cells_covering_old_cuts m(C),
    Lambda_batch - M_batch = (1/2) sum_e |L_e-R_e|.

A cut at the target cell endpoint does not count. Singleton-Q chains contribute zero. If nu_i is the number of batches in which original atom i lies in such a target cell, then

    Lambda_full=(1/(2N)) sum_i nu_i.

These formulas retain repeated coverage; they do not take the union of all covered atoms. For a b-cell target, each covered cell has at least two atoms, which gives Lambda_batch<=min(1/2,(N-b)/N). This is a per-batch statement, not a cumulative upper bound.

The full proof and exact physical interpretation are in AUTHOR_ANCHOR_GEOMETRY.md, §§1 and 4.

## 3. The relative-risk plateau has cheap exact-anchor certificates

For every m>=8 and 0<epsilon<=1/2, set

    J=m+2, x_j=2^(-2^j), n_j=2^(2^j-j), j=3,...,J,
    N=sum_j n_j, Delta=x_(J-1)-x_J,
    eta=min{epsilon/2^J, Delta^2/(N^3 2^J)},
    z_(j,l)=x_j(1+eta l/(n_j+1)), 1<=l<=n_j.

Order the original uniform atoms by decreasing j and increasing l. This is directly specified as an original strict finite source. There is no conversion of unequal original atoms to equal ones. The same-index list with all members of cluster j replaced by x_j is only an analytic comparison.

The following useful quantitative lemma supplies the missing exact-anchor condition. For any sorted comparison list with m distinct levels, minimum distinct-level gap Delta and N uniform atoms, every continuous exact-k partition with an interior repeated-level cut, 2<=k<=m, has

    R0(P)>=U0_k+2 Delta^2/N^4.

To prove it, vary the integer allocation t of one shared repeated level between its two adjacent cells. If at least one cell has other levels, the sum of its unnormalized entropy perspectives has second derivative at most -4 Delta^2/N^3. Strong concavity gives improvement at an endpoint of at least 2 Delta^2/N^3 before division by N. Empty endpoint cells may be dropped because U0_k is at most k. If both cells are pure, merging them and splitting some mixed cell retains at most k cells and improves risk by at least Delta^2/N. Such a mixed cell exists because k-1<m. This covers every interior cut, not only one selected optimum.

Every fixed partition of the actual source, continuous or not, obeys

    0<=R(P)-R0(P)<=delta
       <min{epsilon log(2)/(4N), (Delta^2/N^4) log(2)/4}.

This follows from h'<=2^J log 2 and sum_j n_j x_j=sum_j 2^(-j)<1/4. The comparison has an exact seam representative at each k<=m, by affine cross-entropy assignment and refitting. Thus U0_k<=U_k<=U0_k+delta. The quantitative gap forces EVERY actual exact continuous optimum at capacities 2,...,m to use only cluster seams.

All such cuts have original index at least n_J. Consequently unit anchors 2,3,...,m form an admissible certificate from any permitted exact P2, and every allowed maximum-common exact target choice stays inside this seam set. In each actual batch the disjoint chain spans lie in [n_J,N], so

    Lambda_batch<=(N-n_J)/(2N).

There are m-2 batches, and every repetition is charged separately. Because

    (N-n_J)/N <= (m-1)2^(1-2^(m+1)),

the full certificate satisfies

    Lambda_full <= (m-2)(m-1)2^(-2^(m+1)).

At capacity m, all clusters are separated, so U_m<=H0^0+delta<=(1+epsilon)H0. The subsequent actual S-only tail contributes zero and finishes all outputs. This is a bound on the actual frozen proxy, not an inference obtained by reversing M<=Lambda.

The same source retains

    m log 2/N <= H0 <= 2m/N,
    (U_k-H0)/H0 >= 1/32,  2<=k<=floor(m/4).

For completeness, each whole adjacent-cluster pair has unnormalized Jensen excess >1/4 inside the boxes [x_j,(17/16)x_j]. A k-cell partition spoils at most 2(k-1) adjacent-cluster edges. A matching among the remaining edges supplies disjoint within-cell pairs and excess at least (m-2k+1)/(8N); dividing by H0 gives the claimed plateau. AUTHOR_SPAN_AMORTIZATION.md proves the pair inequality, the perturbation bound, the quantitative gap, and the complete route in full.

Thus for EVERY sequence epsilon_m down to zero, epsilon_m^(1/4) inf_C Lambda on this explicit family tends to zero. A persistent relative-value plateau does not by itself obstruct the exact-anchor certificate. This strengthens R20's cheap approximate-seam physical history to a genuine frozen exact-anchor certificate, using a smaller explicitly specified perturbation.

## 4. A true exact batch defeats fixed continuous cell-mass potentials

For every L>=65 there is a strict uniform source of N=2L+1 atoms with unique continuous exact cuts

    P2: L+1,          Q3: L,2L.

Begin analytically with L copies of a=1/4, a bridge t, L-1 copies of b=1/2, and one c=3/4. With F=-h and J(S)=sum F(x)-|S|F(mean S), the difference J(A+t)-J(B+t) is strictly increasing and has a unique zero t*. Adding the high c strictly increases the incremental cost of adding the low t to B, by the derivative of the Bregman divergence. Therefore t can be chosen just above t* so that the bridge prefers B at capacity three but A at capacity two. The other capacity-two seam loses by the strong-convexity lower bound J(A+B)>(L-1)/16>=4, while the desired excess is <3. Strict concavity in any split repeated-level allocation excludes all hidden interior-run optima. A sufficiently small strict perturbation within the finite positive exact-mask gap preserves the two unique masks.

The single chain L<L+1<2L has M=1/N and Lambda=L/(2N). The perturbation can also be chosen below 1/(12N), giving U3-H0<3/(2N). Since H0>3/16, epsilon_L=8/N qualifies anchor 3 for an actual pure-S finish. This gives a complete certificate with M_full=1/N, Lambda_full->1/4.

For any fixed continuous function phi:[0,1]->R with phi(0)=0, let Phi(P)=sum_C phi(m(C)). These exact partitions satisfy

    Phi(P2)-Phi(Q3)
      =phi((L+1)/N)-phi(L/N)-phi(1/N) -> 0,
    0<=U2-U3<7/(2N).

It follows that for any such fixed phi and any fixed finite nonnegative A,B,C, the inequality

    Lambda_batch <= A M_batch
                    +B |Phi(P)-Phi(Q)|
                    +C (R(P)-R(Q))

cannot hold universally over frozen exact batches. This includes additive cell-mass entropy and collision mass potentials. It does not exclude geometry-dependent, capacity-dependent singular or history-dependent potentials, or joint charging across batches. It is not an infimum-over-certificates lower bound. The complete proof and perturbation are in AUTHOR_ANCHOR_GEOMETRY.md, §§2–5.

## 5. All certificate choices can be forced to pay a constant

There is a separate true strict uniform source family D_n, N=3n+1 and epsilon_n=n^(-2), for which

    inf_(sigma in C(D_n,epsilon_n)) Lambda(sigma)
       = (n+1)/(2(3n+1)) -> 1/6,

yet a complete certificate attaining this infimum has M_full=1/(3n+1).

Here is why the lower bound covers all frozen choices. Set a=1/8,b=1/2,c=5/8,d=9/16. If tau(u,w) denotes the equality threshold of the two Bernoulli cross-entropy affine functions, put v=(tau(a,b)+tau(a,d))/2. The threshold increases with its higher report, and tau(a,d)<b, so a<v<b. The bridge strictly prefers report a over d and report b over a.

On the comparison list of n copies each of a,b,c plus this bridge, for all sufficiently large n the unique exact continuous optima have cuts

    P2: n+1;       P3: n,2n+1;       P4: n,n+1,2n+1.

The comparisons are quantitative: on [a,c], -h''<=64/7; the Jensen excess of merging the A,B clusters is at least 9n/64, while that for B,C is between n/64 and n/60. The single-bridge insertion differs from its affine cross-entropy by at most a constant divided by n. These strict inequalities select the three masks. The repeated-level allocation argument excludes all other continuous cuts; at k=4, equality with intrinsic entropy requires all four levels pure.

AUTHOR_CERTIFICATE_LOWER.md, equations (3)–(5), gives an explicit analytic n0 in the fixed positive cross-entropy gaps. Equations (10)–(11) specify a strict perturbation eta_n using the positive finite gap g_n between these masks and all competing exact masks:

    eta_n=min{(v-a)/4,(b-v)/4,(c-b)/4,1/16,
               g_n/(8 log 8),1/(4096 log 8),n^(-3)}.

The A,B,C copies become a+eta_n j/(n+1), b+eta_n j/(n+1), c+eta_n j/(n+1); v stays fixed. This is a mathematically defined genuine finite uniform family, not an executed enumeration of masks. All partition risks change by at most (log 8)eta_n, so the three masks remain unique actual exact optima, with the accepted representation theorem identifying their risk with original unrestricted U_k.

The actual source satisfies

    G_n=U2+H0-2U3 >= 1/1024.

For EVERY prospective first anchor b>=4, monotonicity and U_b>=H0 give, at integer capacity 3,

    L_(2,b)(3)
      =U2-(U2-U_b)/(b-2)
      >=(U2+H0)/2
      =U3+G_n/2
      >=U3+1/2048
      >(1+epsilon_n)U3.

The zero-batch option also fails because U2-H0>=G_n>epsilon_n H0. Therefore every certificate has first anchor exactly 3. Its old and target masks are unique, so every allowed free start, exact-target choice, common-cut choice, order tie and direction choice has been accounted for. The one chain

    n < n+1 < 2n+1

necessarily contributes (n+1)/(2N), and later proxy fees are nonnegative.

This lower bound is attained. The exact unit batch [2,3] moves one bridge atom left at cost 1/N and then performs S at 2n+1. The unit batch [3,4] is a nested singleton-Q chain, so it is only S at n+1 and has zero span. The strict perturbation gives

    U4-H0 <= (64/7)eta_n^2/8 <= 8/(7n^6)
           <= 7/(32n^2) <= epsilon_n H0.

The actual S-only tail then reaches N-1. Thus the displayed infimum is exact, and its attaining full path has one E and N-3 S.

In particular no universal constant can compare inf_C Lambda from above by a constant times inf_(all original qualified histories) M. The right-hand infimum is at most 1/(3n+1), whereas the left tends to 1/6. Nevertheless

    epsilon_n^(1/4) inf_C Lambda
       =n^(-1/2)(n+1)/(2(3n+1)) -> 0.

This is an all-choice proxy/physical separation, NOT the requested normalized divergent counterexample. Nor is it a lower bound on general full-history M. The proof never reverses M<=Lambda.

## 6. Full physical and computational obligations

Every displayed positive witness is one actual complete history, beginning with one free exact P2. Each nontrivial E acts on actual adjacent A,B cells, temporarily merges them, and restores the same token at the new cut. It reports

    R(P),
    R(P^-)=R(P)-r(A)-r(B)+r(A union B),
    R(P')=R(P)-r(A)-r(B)+r(A')+r(B').

Buffer creation serves the old state; merge routing, releases and preparation serve the merged state; the resplit commit serves the new state. At a stage K the complete pre-S count is q=K-1. The resident lifecycle q,q+1,q+1,q,q-1,q,q, followed by S to K, stays within W<=K, hence within the original K+1 allowance. S serves its old state until refinement commits. Initial reports use U2; every later entry and every transient uses the original new-stage U_K, even during the merge. No transient quality ceiling or J bound is added.

The inherited tokens never cross, disappear, get replaced or reset. Each stage performs exactly one S, for total N-3. Every original atom crossing and repeated crossing is paid. Scalar comparison lists, finite-gap arguments, refitting inequalities and alternative directional routes are proof devices; they are never installed as free states. The final S-only tail is justified before it is used. There is no unpaid prefix, access cost in M, interface, or ending.

All source-instance/candidate numerical evaluations, executed enumerations, scans, simulations, training, external searches, installs, payments and uploads are zero. Source reading, original optimum/candidate selection and rejection, finite-gap precision, refitting, risk reports, route computation, token records, logs, storage and physical routing overhead are separate computational costs. No efficient implementation, bounded precision, external originality or neural-training guarantee is claimed.

## 7. Open endpoint and integrity scope

The remaining positive problem is to choose one actual admissible anchor history and sum its repeated target-cell coverage independently of H0 and all source scales. Neither the one-batch half-mass bound nor a bound on actual M supplies this. The remaining negative problem is to realize enough unavoidable repeated macroscopic spans in a genuine strict uniform source, while excluding every long admissible chord and early finish. A sliding-window cut template and a low-entropy fat-core/rare-tail heuristic do not yet establish those conditions.

All five frozen inputs are unchanged. Actual early development bytes and author first writes are archived, rather than reconstructed from polished manuscripts. Stable actual review inputs are to be captured before the sole fresh nonauthor formal review. R20 is cited only in its already accepted scope; no second R20 review is performed. Only this round directory is written; M71 and prior deliveries remain untouched. The bounded delivery must await coordinator handling, with no self-dispatched successor.
