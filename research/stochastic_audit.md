# Independent audit C: stochastic refinements retain an unbounded cost

Status: complete mathematical derivation, independently checked against the deterministic four-state construction. The stochastic upper construction below matches the random-table lower bound asymptotically. The result is about total Bayes logarithmic loss, with hard alphabet budgets.

## 1. Instance and notation

All logarithms are natural. Let L tend to infinity and define

    w=exp(-L), e=w^2=exp(-2L), d=sqrt(log(2)/L), c=(1-2w)/2.

For sufficiently large L, define a source X in {1,2,3,4} with masses (c,w,w,c), and a binary label Y whose success probabilities conditional on X are (e,d,1-d,1-e). Every joint probability is strictly positive. Write h(p)=-p log p-(1-p)log(1-p). The irreducible risk is

    H0=H(Y|X)=2c h(e)+2w h(d)=o(w).

For a partition P of the source states, its risk is R(P)=H(Y|P(X)), and its distortion D(P)=R(P)-H0. Let R_k^* be the minimum risk over all encoders with at most k output states. The minimum is unchanged if encoders are required to be deterministic; proof given in Section 4.

Let a be the distortion of either near pair {1,2} or {3,4}; b that of either far pair {1,3} or {2,4}; r that of the rare pair {2,3}; q that of the anchor pair {1,4}; t that of either triple containing both rare states and one anchor; u that of either triple containing both anchors and one rare state. Singleton blocks have zero distortion.

## 2. Independent asymptotic check

For a block of total mass W and success mass s, its contribution to total risk is W h(s/W). Uniformly for W bounded above and below away from zero and s tending to zero,

    W h(s/W)=s log(W/s)+s+O(s^2).

This follows from -(1-z)log(1-z)=z+O(z^2). For the near pair, W=c+w and s=ce+wd=wd+O(w^2). Perturbing s by O(w^2) changes s log(W/s)+s by O(w^2 L), since its derivative is log(W/s)=O(L). Subtract c h(e)+w h(d), and use h(d)=d log(1/d)+d+O(d^2). The d log(1/d) and linear d terms cancel, yielding

    a=wd[L+log(c+w)]+O(w d^2+w^2 L) ~ wdL.

For the triple with anchor 1 and both rare points, W=c+2w and s=ce+w. The same expansion gives

    t=w[L+log(c+2w)+1-2h(d)]+O(w^2 L) ~ wL.

The remaining quantities satisfy

    b~wL,
    r=2w[log(2)-h(d)]~2w log(2),
    q=2c[log(2)-h(e)] -> log(2),
    u -> log(2).

For b, apply the near-pair computation with d replaced by 1-d; its leading success mass is w(1-d), and subtracting w h(d) is o(wL). For u, its total mass tends to 1 and its posterior tends to 1/2, whereas the subtracted singleton entropies tend to zero. Finally H0/w=2c h(w^2)/w+2h(d) tends to zero because h(w^2)=O(w^2 L) and h(d) tends to zero.

The six 3-block partitions have distortions {a,a,b,b,r,q}. The seven 2-block partitions have distortions {2a,2b,q+r,t,t,u,u}. Therefore, for all sufficiently large L,

    R_2^*=H0+2a ~2wdL,
    R_3^*=H0+r ~2w log(2).

Set

    A=(H0+a)/(H0+r),
    T=(H0+t)/(H0+2a),
    M=sqrt(L)/(2sqrt(log(2))).

Then A~M and T~M. In particular A,T>1 eventually.

## 3. All deterministic hierarchies and exact randomized frontier

A deterministic exact hierarchy at capacities 3 and 2 is a nested pair of partitions with exactly 3 and 2 blocks. Its 3-block partition contains one pair.

If the pair is not {2,3}, the 3-block distortion is at least a. Every 2-block distortion is at least 2a. This hierarchy is consequently Pareto-dominated in the two risk coordinates by a near hierarchy with distortions (2a,a), hence ratios (1,A). Such a hierarchy exists: take {1},{2},{3,4} at capacity 3 and {1,2},{3,4} at capacity 2.

If the pair is {2,3}, then any coarsening to 2 blocks has distortion either t or q+r. Eventually t<q+r. Thus this hierarchy is Pareto-dominated by a rare hierarchy with distortions (t,r), hence ratios (T,1). Such a hierarchy exists: take {1},{2,3},{4} at capacity 3 and {1,2,3},{4} at capacity 2.

Therefore the exact deterministic optimum of the maximum of the two risk ratios is min(A,T)~M. Capacities 1 and 4 add no penalty because the constant representation and identity representation are unique up to relabeling and optimal.

Now permit a public random choice of a deterministic hierarchy, and evaluate the maximum of the expected risks at each capacity. If theta is the probability of choosing the rare hierarchy, the risk ratios are

    1+theta(T-1),  A-theta(A-1).

The preceding domination argument shows that no other randomized hierarchy improves this frontier. Their intersection is at theta=(A-1)/(A+T-2), giving the exact randomized value

    B_L=(AT-1)/(A+T-2) ~ M/2.

This is not a claim that revealing a random hierarchy seed fits the original alphabet budgets. It is a useful lower bound for the stochastic encoding model below. Also, if one evaluates the expectation of the pathwise maximum instead, randomization cannot improve min(A,T), since every realized hierarchy has maximum ratio at least min(A,T).

## 4. Flat stochastic encoders do not improve the benchmark

Fix a finite stochastic channel Q(z|x) with at most k output states. Let R=(R_x:x in {1,2,3,4}) be a table independent of (X,Y), with mutually independent coordinates and P(R_x=z)=Q(z|x). Define Z=R_X. This generates exactly channel Q. For each table realization r, the map f_r(x)=r_x is a deterministic encoder with at most k values. Consequently

    H(Y|Z) >= H(Y|Z,R)
             = E_R H(Y|f_R(X),R=r)
             = E_R H(Y|f_R(X))
             >= min_f H(Y|f(X)).

Independence of R and (X,Y) justifies the penultimate equality. The reverse inequality holds because deterministic channels are admissible. Thus the flat stochastic and deterministic minima coincide.

## 5. Stochastic refinement lower bound

Consider ANY channels Q(z3|x), V(z2|z3) with |Z3|<=3 and |Z2|<=2, with joint law

    P(x,y,z3,z2)=P(x,y) Q(z3|x) V(z2|z3).

Equivalently Y-X-Z3-Z2 is a Markov chain. No deterministic encoding assumption is made.

Construct an independent random table R=(R_x:x in {1,2,3,4}) with row laws Q(.|x), and another independent table S=(S_z:z in {1,2,3}) with row laws V(.|z). Both are independent of (X,Y). Set Z3=R_X and Z2=S_(R_X). The resulting joint law is exactly the prescribed one, since

    P(R_x=z3,S_z3=z2)=Q(z3|x)V(z2|z3).

Conditional on the pair of tables U=(R,S), these variables are deterministic functions f_U(X) and g_U(f_U(X)). Their induced partitions are nested with at most 3 and 2 blocks.

For clarity, such a pair can always be completed to an exact 3-to-2 hierarchy whose risk at each capacity is no larger. First refine the finer partition to exactly 3 nonempty blocks, possible because there are 4 source states. The resulting three blocks all lie inside the original coarse partition, which has at most 2 blocks. Merge two of those three blocks that lie inside one original coarse block. Such a pair exists by the pigeonhole principle. This gives exactly 2 blocks refining the original coarse partition. Refinement cannot increase H(Y|representation), by conditioning.

Hence, for each U, the normalized risk pair is bounded below coordinatewise by either (1,A) or (T,1), by Section 3 applied to a completed hierarchy. Let theta be the probability of the latter choice. For k=2,3,

    H(Y|Zk) >= H(Y|Zk,U)
             = E_U H(Y|deterministic representation k under U).

It follows that

    max{H(Y|Z2)/R_2^*, H(Y|Z3)/R_3^*}
        >= max{1+theta(T-1), A-theta(A-1)}
        >= B_L ~ sqrt(L)/(4sqrt(log(2))).

This proves that no finite constant can simultaneously approximate the optimal hard-cardinality risks, even using arbitrary stochastic Markov refinement channels with capacities 2 and 3.

## 6. Matching stochastic upper bound within the actual state budgets

For any fixed p in (0,1), define a 3-state encoder by

    X=1 -> Z3=1,
    X=2 -> Z3=2,
    X=4 -> Z3=3,
    X=3 -> Z3=2 with probability p, and Z3=3 otherwise.

Define the coarse map deterministically: Z3 in {1,2} maps to Z2=0, and Z3=3 maps to Z2=1. This has exactly 3 and 2 states and requires no decoder-visible random seed.

At capacity 2, the low-output cell has mass c+(1+p)w and success mass

    ce+w d+p w(1-d)=pw+(1-p)wd+O(w^2),

while the high-output cell has mass c+(1-p)w and failure mass

    ce+(1-p)wd=(1-p)wd+O(w^2).

Using the small-probability entropy expansion gives

    H(Y|Z2)~p wL.

At capacity 3, state 1 contributes c h(e)=o(w). State 2 has mass (1+p)w, so its entropy contribution is at most (1+p)w log(2)=O(w). State 3 has mass c+(1-p)w and failure mass ce+(1-p)wd. Its entropy contribution is asymptotic to (1-p)wdL. Since dL tends to infinity, this dominates the O(w) term. Therefore

    H(Y|Z3)~(1-p)wdL.

The two normalized risks are asymptotic to pM and (1-p)M. Taking p=1/2 yields maximum ratio asymptotic to M/2. Combined with Section 5,

    inf_(Y-X-Z3-Z2, |Z3|<=3, |Z2|<=2)
      max_{k=2,3} H(Y|Zk)/R_k^*
        ~ sqrt(L)/(4sqrt(log(2))).

This is the matching stochastic minimax asymptotic. There is no assertion that the finite-L optimum equals B_L; the explicit upper construction establishes only asymptotic equality. The deterministic asymptotic coefficient is exactly twice as large.

## 7. Minimality and robustness

Four source states are minimal for any deterministic all-capacity incompatibility: with at most three source states, the only nontrivial budget is k=2. Select a flat optimal 2-partition and add the identity and constant representations; they form an optimal hierarchy at every budget. This deterministic construction is also an admissible stochastic refinement, so no stochastic impossibility can occur with fewer source states. Binary Y is the smallest nontrivial target alphabet.

For every desired factor C, take L large enough that the stochastic optimum exceeds C. This strict inequality persists on an open neighborhood of the joint distribution. Proof: the channels Q and V range over a fixed compact product of simplices; conditional entropy is continuous in the joint law, including at zero output masses. The flat risks are minima of finitely many continuous partition-risk functions and hence continuous. In a neighborhood of the strictly positive instance, the denominators are bounded below by a positive constant because H(Y|X)>0. Thus the normalized objective is uniformly continuous jointly in P,Q,V on the compact channel set. Its minimum over Q,V is continuous in P, so a strict gap persists. No claim is made about a neighborhood radius uniform in L.

The theorem does not imply a large absolute risk: all optimal and constructed risks tend to zero. It does establish unbounded multiplicative loss for total Bayes risk, which was NOT true for the earlier scale choice w=e^2 with e=exp(-L). The revised scales eliminate that baseline-dominance problem.

## 8. Computation actually performed by auditor C

An independent Python decimal calculation at precision 220 evaluated the exact entropy formulas for L=10,20,50,100. The deterministic total-risk hierarchy ratios were approximately 1.6814, 2.4804, 4.0734, 5.8604, compared with asymptotic values 1.8991, 2.6858, 4.2466, 6.0056. This was a formula-level numerical check, not a proof or exhaustive stochastic global optimization. Root/B are producing saved reproducible computations.

### Additional stochastic numerical check

An independent mpmath calculation used decimal precision `floor(2L/log(10))+60`, preserving both tiny anchor probabilities and their complements. Entropies were computed with `log1p(-p)` for stability. Direct evaluation of the channel in Section 6 gave:

| L | rigorous mixture lower B_L (evaluated) | explicit p=1/2 channel | p balancing the two risks | balanced channel upper |
|---:|---:|---:|---:|---:|
|20|1.9006088467|2.2490606677|0.6267291618|1.9527262124|
|50|2.6820968783|2.9710915046|0.5606300462|2.7418364131|
|100|3.5535262297|3.8151642794|0.5358486406|3.6191512492|
|500|7.2444836328|7.4697535223|0.5116037057|7.3215357106|
|1000|10.0188130732|10.2348563694|0.5073937763|10.0995322066|
|5000|21.7452011937|21.9477824029|0.5027761417|21.8319428908|

The balancing calculation applied 150 bisection iterations on p in [0,1] to equalize the explicit formulas H(Y|Z2)/R2* and H(Y|Z3)/R3*. These are feasible-channel upper bounds, not claimed global stochastic optima. The asymptotic lower/upper proof is independent of the numerical computation. The explicit formulas suitable for reproduction are:

    high(p)=(c+(1-p)w) h((ce+(1-p)wd)/(c+(1-p)w)),
    low(p)=(c+(1+p)w) h((ce+wd+pw(1-d))/(c+(1+p)w)),
    middle(p)=(1+p)w h((d+p(1-d))/(1+p)),
    R2(p)=low(p)+high(p),
    R3(p)=c h(e)+middle(p)+high(p).
