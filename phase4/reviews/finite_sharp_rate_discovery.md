# New research candidate: sharp source-mass exponent for four-state hierarchy

This is new Phase IV mathematics, separate from the completed editorial preparation of the original P1. Status at creation: derivation completed; independent adversarial review and prior-art scrutiny required. Do not infer author approval or global priority.

## Candidate theorem

Let X have exactly four states, each of mass at least gamma>0, and let Y have any finite alphabet. Define logarithmic excess distortion D and flat optima Dk* as in P1. There is a deterministic hierarchy H such that, for k=2,3,

    D(Hk) <= [2+2 sqrt(3+log(1/gamma))] Dk*.

The same inequality holds for total Bayes logarithmic loss R after adding the common nonnegative baseline. The inequalities include zero-optimum cases. Together with the existing full-support binary-target family, this gives sharp worst-case order Theta(sqrt(log(1/gamma))) for both deterministic hierarchies and stochastic Markov refinements as gamma decreases to zero. It does not give the sharp worst-case leading constant.

## Lemma 1: scalar likelihood-ratio second moment

For M>=1 and 0<=r<=M, let f(r)=r log r-r+1 and define 0 log²0=0. Then

    r (log r)^2 <= (2+log M) f(r).

Proof. For r<=1 put t=-log r>=0. The stronger bound with coefficient 2 is equivalent to

    t² <= 2(exp(t)-1-t),

which follows from the exponential series (or integrating exp(t)>=1+t twice). For r>=1 put t=log r>=0. The bound with coefficient 2+t is equivalent to

    t-2+(t+2)exp(-t) >= 0.

The left side vanishes at 0 and has derivative 1-(t+1)exp(-t)>=0. Since t<=log M, the stated coefficient follows. Endpoints are continuous.

## Lemma 2: square-root entropy Lipschitz bound

Let mu=(mu_1,...,mu_m) have positive entries summing to one. For nonnegative u define

    E_mu(u²)=sum mu_i u_i²,
    Ent_mu(u²)=sum mu_i u_i² log(u_i²/E_mu(u²)),
    F_mu(u)=sqrt(Ent_mu(u²)),

with F_mu(0)=0. Put C_mu=2+log(1/min mu_i). Then for nonnegative u,v,

    |F_mu(u)-F_mu(v)| <= sqrt(C_mu) sqrt(sum mu_i(u_i-v_i)²).

Proof away from F=0. Write m=E_mu u² and r_i=u_i²/m. Every r_i<=1/mu_i<=1/min mu. Differentiation gives

    partial_i F = mu_i u_i log r_i / F.

Its weighted dual gradient norm is

    sum_i (partial_i F)²/mu_i
      = m [sum_i mu_i r_i log²r_i] / Ent_mu(u²)
      <= C_mu,

by Lemma 1 and sum mu_i f(r_i)=Ent_mu(u²)/m. This yields the derivative bound along any positive line segment avoiding the constant vectors.

To remove exceptional points, first suppose all coordinates of u,v are strictly positive. Along their segment, entropy is zero exactly when the vector is constant. The segment either lies entirely in the line of constants (F identically zero), or meets it at at most one point. On each open interval away from that point the derivative bound holds. Integrating over compact subintervals and using continuity at that point and at the segment endpoints gives the result. For arbitrary nonnegative u,v replace both by u+epsilon*1,v+epsilon*1 and pass to epsilon↓0; their difference is unchanged and F is continuous. This also covers zero coordinates and the zero vector.

## Lemma 3: one-sided regrouping bound

Let P2 be an optimal two-cell partition, A=D2*, and let i,j be a minimum-cost pair, r=D3*. If i,j share a P2 cell, the optimum P2 and the partition merging only i,j are compatible and both exact optima are attained.

Otherwise let a=p_i<=p_j=b (exchange i and j if necessary). Move i into j's cell C. Let A_C=D(C). For each target coordinate y apply Lemma 2 on C union {i}, using its normalized source weights, to u_x=sqrt(P_x(y)) and v with i's coordinate replaced by sqrt(P_j(y)). The normalized minimum mass is >=gamma because the cluster mass is <=1. Multiply by cluster mass and use the Euclidean triangle inequality across the target coordinates. This gives

    sqrt(D(C union {i})) <= sqrt(D_replaced) + sqrt(C_gamma * a * He²(P_i,P_j)),
    C_gamma=2+log(1/gamma).

Here He² is sum_y(sqrt(P_i(y))-sqrt(P_j(y)))². The artificial replaced configuration duplicates P_j with combined weight a+b<=2b. Evaluate its KL cluster objective at the original C centroid. All other weights are unchanged, so

    D_replaced <= 2 A_C.

The pair distortion obeys the weighted Hellinger lower bound

    r >= [ab/(a+b)] He²(P_i,P_j),

because KL dominates squared Hellinger and the unconstrained Euclidean centroid minimizes squared distance. Thus a He²<=2r. Consequently

    D(C union {i}) <= (sqrt(2 A_C)+sqrt(2 C_gamma r))².

Removing i from its old cell does not increase that cell's excess distortion, by the Jensen aggregation identity. If t is the total distortion of the new partition, therefore

    t <= (sqrt(2A)+sqrt(2 C_gamma r))² <= 4A+4 C_gamma r.

The two resulting cells are unions of the three fine cells {ij},{other1},{other2}. If moving i empties its old cell, split the remaining cell into two nonempty unions of these fine cells. This does not increase distortion, so the resulting two-cell partition is compatible with the minimum-pair three-cell partition.

## Proof of the candidate theorem

If r=0, Lemma 3 (or exact compatibility) gives D(H3)=0 and D(H2)<=2A, since the perturbation term vanishes. This is within the displayed theorem constant and includes A=0.

Suppose r>0 and put u=A/r>=1. A hierarchy retaining optimal P2 and refining it once has D(H2)=A and D(H3)<=A, hence simultaneous factor at most u. The minimum-pair hierarchy from Lemma 3 has factor at most 4+4 C_gamma/u. Choose the better hierarchy. For all u>0,

    min(u,4+4 C_gamma/u) <= 2+2 sqrt(1+C_gamma),

by solving u=4+4C_gamma/u and using that the first function increases and the second decreases. This is 2+2sqrt(3+log(1/gamma)). Adding B0=H(Y|X)>=0 preserves every multiplicative factor at least one for total loss.

For the lower order, use P1's explicit family with w=gamma=exp(-L). Its anchor masses exceed gamma for sufficiently large L. Existing deterministic and stochastic ratios are respectively asymptotic to sqrt(L)/(2sqrt(log2)) and sqrt(L)/(4sqrt(log2)). The new upper bound applies to deterministic hierarchies; stochastic optima can only be smaller. Both worst-case orders therefore match.

## Attribution and uncertainty

The final bound closes P1's stated square-root-log versus log gap if the proof survives review. The likelihood-ratio inequality, entropy perturbation ideas, and KL/Hellinger bound may be standard or derivable from established functional inequalities. The new candidate claim is the resulting sharp hierarchy exponent and exact quantifier scope, not independent novelty for the gradient lemma. A literature search for equivalent hierarchy theorems is still necessary.
