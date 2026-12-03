# R21 author result: exact occupancy and genuine proxy overcharge

**Status: strict partial result. Neither full R21 endpoint is proved here.** This author file proves a geometric identity, constructs genuine strictly ordered uniform sources with unique exact anchors and unbounded proxy-to-movement ratio, and rules out a class of simple batch potentials. It gives a complete certificate witness, but no lower bound over all certificates. In particular it does not refute the requested universal fourth-root upper bound.

The only scientific inputs read by this author are the five frozen R21 files. The accepted R20 exact-continuous-representative and physical-batch results are used in their frozen scope. No old scientific delivery was opened. Parent discussion supplied the occupancy observation; another current author independently developed a bridge-atom obstruction and owns a stronger forced-anchor construction. This file is author development, not independent review. The actual earlier development bytes are in `DEVELOPMENT_ANCHOR_01.md` and are not rewritten to match this polished argument. Live STOP was absent before this write. All reasoning below is analytic; scientific numerical evaluation, source generation, computational enumeration, parameter scanning, simulation, and external search are zero.

## 1. The proxy is half the target mass that swallows old cuts

Fix an actual exact old partition P and its chosen max-common exact target Q. Use the frozen no-PP chain decomposition. For a nontrivial chain

    q_0 < p_1 < q_1 < ... < p_r < q_r,

its consecutive intervals (q_{i−1},q_i] are precisely target Q cells whose interiors contain the corresponding exclusive old cut p_i. They are full target cells: a common cut would separate changed blocks, and another exclusive Q cut would already appear in the displayed order. No PP ensures that such a cell contains at most one exclusive old cut. Conversely every target cell with an old cut in its interior appears in exactly one such interval. A singleton-Q chain has zero span and contributes no cell. Therefore the exact identity is

    Λ_batch = (1/2) Σ_{C∈Q : int(C) contains an old P cut} m(C).                 (1)

The interval interior here is in cut coordinates; an old cut coinciding with a target endpoint is not covered. Equation (1) uses original masses and does not deduplicate a cell's atoms across different batches. In particular nested old cuts give zero proxy cost.

If L_e and R_e are the physical fees of the two prescribed directions for chain e, their sum is its span divided by N. The route selected by the certificate has fee min(L_e,R_e), so

    Λ_batch − M_batch = (1/2) Σ_e |L_e−R_e|.                                  (2)

This is an equality for the actual fixed batch, including its prescribed cheaper directions. It is not a comparison with another route or another anchor target.

Writing ν_i for the number of batches in which original atom i lies in a target cell covering an old cut gives the complete-certificate identity

    Λ_full = (1/(2N)) Σ_{i=1}^N ν_i.                                         (3)

Thus a positive answer needs a joint bound on repeated target-cell coverage for one admissible anchor history. A bound on covered mass in each separate batch is insufficient.

For a b-cell target every covered cell has at least two atoms. Since Σ_C(|C|−1)=N−b,

    Λ_batch ≤ min(1/2, (N−b)/N).                                              (4)

This useful tail estimate has no source-independent summability by itself.

## 2. A comparison lemma excluding hidden optima inside repeated levels

The next lemma concerns a scalar risk comparison, not a permitted physical repartitioning operation. Repeated levels are used only to prove existence of a nearby strict source.

**Lemma.** For a finite ordered list with d distinct values and uniform atoms, every continuous exact-k entropy-risk minimizer, k<d, places its cuts only between distinct levels.

**Proof.** Suppose a cut separates two copies of one value v. Consider its adjacent cells.

If both adjacent cells contain a value other than v, their non-v parts are nonempty, the left mean is below v, and the right mean is above v. Let r be the number of copies of v in their union and let u of them be assigned to the left cell. The total entropy risk of these two cells, omitting the constant global factor 1/N, is

    f(u)=(n_L+u) h((s_L+uv)/(n_L+u))
         +(n_R+r−u) h((s_R+(r−u)v)/(n_R+r−u)).

Here n_L,n_R>0 are the sizes of the non-v parts and s_L,s_R their sums. The entropy perspective is strictly concave in u whenever the fixed part has mean different from v. Hence f is strictly concave on [0,r]. Since the actual cut has 0<u<r, one endpoint has strictly smaller risk. Both endpoint partitions retain two nonempty adjacent cells and use whole atoms, a contradiction.

If exactly one cell is pure v, move all copies of v in the other cell into this pure cell for the purpose of comparison. The other cell remains nonempty. Strict Jensen inequality shows that separating the v copies from its non-v remainder strictly decreases risk. This is again a continuous exact-k partition with smaller objective.

If both cells are pure v, merge them without increasing the scalar objective. Since k<d, at least one other cell contains two distinct values. Split such a cell at a distinct-level seam. Strict concavity of h makes this split strictly decrease risk, and the final comparison partition again has exactly k cells. This is impossible for a minimizer.

Every possible interior repeated-level cut is covered by these cases. No atom splitting, fractional source construction, or free physical merge is inferred. The real variable u is used only to prove an inequality whose endpoint competitors are integer allocations. ∎

## 3. A family with unique exact anchors and one-atom actual movement

**Theorem.** For every integer L≥65 there is a genuine source with N=2L+1 uniform atoms and 0<x_1<...<x_N<1 such that its continuous exact P_2 and Q_3 are unique and have cuts

    P_2 : L+1,                 Q_3 : L, 2L.                                  (5)

For ε_L=8/N, the exact batch [2,3] followed by a legal pure-S tail is a complete frozen certificate. Its full charges are

    M_full=1/N,          Λ_full=L/(2N),          Λ_full/M_full=L/2.              (6)

Consequently Λ_full tends to 1/4 while M_full tends to zero. This is an existential sequence of certificates, not an infimum statement over all certificates.

### 3.1 Construct a comparison list and choose the bridge analytically

Set a=1/4, b=1/2 and c=3/4. Begin with L copies A of a, a singleton bridge t∈(a,b), L−1 copies B of b, and one copy of c. This comparison list has four distinct levels and N=2L+1 original-size positions. Set F=−h and use the unnormalized excess

    J(S)=Σ_{i∈S} F(x_i)−|S|F(mean S).

For every partition, TOTAL risk equals the source's H_0 plus the sum of its cells' J values divided by N. Comparisons of J therefore compare the original TOTAL objective on the same list.

Define

    D_3(t)=J(A∪{t})−J(B∪{t}).

At t=a it is negative, and at t=b it is positive. Differentiating gives

    D_3'(t)=F'(mean(B∪{t}))−F'(mean(A∪{t}))>0.

Thus there is a unique t_*∈(a,b) at which D_3 vanishes.

We need a strict inequality that distinguishes the capacity-two decision from the capacity-three decision. Give c a temporary mathematical weight w∈[0,1] while keeping B and t fixed, and let

    G(w)=J(B+w{c}+{t})−J(B+w{c}).

This continuous weight is only an analytic device for comparing the two actual integer-weight lists at w=0 and w=1. It is not a source atom and is never physically executed. For the Bregman divergence D_F(x,y)=F(x)−F(y)−F'(y)(x−y), differentiation yields

    G'(w)=D_F(c,μ_with_t(w))−D_F(c,μ_without_t(w))>0.

Indeed μ_with_t<μ_without_t<c, and ∂_y D_F(c,y)=(y−c)F''(y)<0 below c. At w=0, J(B)=0, so

    J(B+c+t)−J(B+c)>J(B+t).                                                   (7)

In particular

    D_2(t)=J(A+t)+J(B+c)−J(B+c+t)

is strictly negative at t_*. By continuity choose t slightly above t_* such that

    D_3(t)>0,                         D_2(t)<0.                                (8)

This is a symbolic existence choice. No numerical root, instance, or parameter search is used.

### 3.2 Prove uniqueness at capacities two and three

By the lemma, every exact minimizer at either capacity uses only seams between the four distinct levels. At capacity three the desired partition is

    A | (t+B) | c.

It beats (A+t)|B|c by D_3(t)>0. It also beats A|t|(B+c): symmetry F(1−x)=F(x) and b=1/2 give J(B+a)=J(B+c), while

    dJ(B+t)/dt=F'(t)−F'(mean(B+t))<0  for t<b.

Since t>a, J(B+t)<J(B+a)=J(B+c). These strict inequalities cover the other two seam partitions, proving the unique capacity-three mask in (5).

At capacity two the desired partition is

    (A+t) | (B+c).

It beats A|(t+B+c) by D_2(t)<0. To compare the last seam partition, use fixed reports a and b and the minimizing property of a cell mean:

    J(A+t)+J(B+c) ≤ D_F(t,a)+D_F(c,b) ≤ log 4+log 2 < 3.                       (9)

The loose upper bounds follow from Bernoulli KL being at most the cross entropy at the fixed report. On the other hand F''(x)=1/[x(1−x)]≥4. Strong convexity and the exact variance of the two-level group give

    J(A+B) ≥ 2 [L(L−1)/(2L−1)] (b−a)^2
            = L(L−1)/[8(2L−1)]
            > (L−1)/16 ≥ 4.                                                  (10)

Adding an atom cannot decrease J, by convexity or the grouped Jensen identity, so J(A+t+B)≥J(A+B). The last seam competitor (A+t+B)|c therefore has excess greater than 4, while (9) is less than 3. The desired P_2 is unique among all continuous exact partitions, including those with cuts inside the repeated groups.

### 3.3 Pass to a strictly ordered original uniform source

Let ζ>0 be the smallest normalized TOTAL-risk gap between either desired mask and any different exact mask of the corresponding capacity on the comparison list. Such a gap exists: the collection of masks is finite, and both minimizers have just been proved unique. Defining this finite minimum is an existence argument; no list of masks was generated or evaluated.

Keep the bridge t and the value c. Replace the A entries, in order, by

    a+δ i/(L+1),                 i=1,...,L,

and the B entries, in order, by

    b+δ i/L,                     i=1,...,L−1,

where

    0<δ<min(t−a, c−b, 1/8, ζ/12, 1/(12N)).                                  (11)

This gives precisely N indivisible uniform atoms with strictly increasing interior values. No atom is copied or split, and no new denominator replaces N. All values and all cell reports lie in [1/8,7/8], where |h'|≤log 7<3. Every individual coordinate changes by at most δ; hence the normalized risk of every fixed mask changes by at most 3δ, and each competing risk gap changes by at most 6δ<ζ/2. Both masks in (5) remain unique exact continuous minimizers.

The frozen accepted theorem identifies the exact continuous minimum at each capacity with the original unrestricted at-most-k U_k. We keep that original U_k throughout. Nothing in this perturbation replaces it by the repeated-list optimum. The comparison list has now served its sole purpose; the rest of the theorem concerns the strict source from (11).

### 3.4 The exact batch and the complete tail

At the actual inherited P_2 there is the single old cut p=L+1. The unique Q_3 has q_0=L and q_1=2L. It is automatically the max-common exact target. Its changed word is QPQ, so there is one chain and no gain-order choice. The span is L. The left route moves p to L at fee 1/N, followed by S at 2L. The right route costs (L−1)/N. Thus the prescribed cheaper route is the left route and has the charges in (6) for this batch. The unit interval [2,3] is multiplicatively admissible for every allowed ε: there are no internal integer capacities, and its endpoints are exact.

For the strict source, the comparison-list Q_3 excess is at most D_F(t,b)/N≤log 2/N. Perturbing its TOTAL risk and H_0 changes their difference by at most 6δ, so (11) gives

    U_3−H_0 < (log 2+1/2)/N < 3/(2N).                                       (12)

All source values are in [1/8,7/8]. Consequently

    H_0≥h(1/8)≥(3/8)log 2>3/16.

With ε_L=8/N, which lies in (0,1/2] because N≥131, inequality (12) gives U_3≤(1+ε_L)H_0. Thus the exact anchor 3 qualifies for the frozen pure-S finish. Repeatedly split any nonsingleton current cell until there are N−1 cells. Every output has risk at most U_3, and hence at most (1+ε_L)H_0≤(1+ε_L)U_k. The S-only tail has zero actual movement and zero proxy charge. This proves the complete statement (6).

## 4. The physical ledger uses one complete history

Initialization chooses the proved unique exact P_2 once, with two actual cells [1,L+1] and [L+2,N]. Its risk is U_2 and is reported against U_2. At stage K=3, the inherited old-state report is U_2/U_3.

The one E truly merges those adjacent cells to [1,N] and recuts at L, restoring the same boundary token. If T denotes this intermediate complete two-cell state, the required sequence of risks, always normalized by the original new-stage U_3, is

    U_2/U_3,                 h(mean all x)/U_3,                 R(T)/U_3.

The temporary merged risk is the original one-cell risk; it is not normalized by U_1 or by a buffer-dependent capacity. Buffer creation and the preparatory release states serve the corresponding old or merged state as prescribed by the frozen protocol. Starting with two resident cells, one merge buffer requires at most three resident objects; releasing and rebuilding gives a complete two-cell T. The subsequent S at 2L creates the third resident cell and commits Q_3 with normalized risk 1. Thus W≤3=K for this stage. Transient risk is reported, not subjected to an extra ceiling.

The E crosses exactly the original bridge atom at index L+1. The fee is 1/N regardless of its binary value or how small δ is. The old token moves from L+1 to L and survives. S creates one new token at 2L. No token is deleted, replaced, renamed, or reset.

At each tail stage K=k, one S takes k−1 cells to k cells, with W≤k. The inherited and submitted risks are reported against the original U_k; the risk decreases under S. Every output k=2,...,N−1 is present. Totals for this particular complete certificate are J=1, S=1+(N−4)=N−3, and M=1/N. There is no unpaid prefix, access step, interface, or tail. The same actual state and token identities persist throughout.

The proof is offline existence. Source access, exact optimum identification, comparisons, selection of t and the finite gap ζ, precision sufficient for δ, risk reports, and route/log storage remain separate computational costs. No efficiency, finite universal precision, or neural training benefit follows from (6).

## 5. A limitation on simple mass and risk potentials

For a fixed continuous function φ:[0,1]→R with φ(0)=0, define an additive cell-mass potential

    Φ_φ(P)=Σ_{C∈P} φ(m(C)).

The strict source perturbation does not alter cell masses. In the batch just constructed,

    Φ_φ(P_2)−Φ_φ(Q_3)
      =φ((L+1)/N)−φ(L/N)−φ(1/N) → 0.                                        (13)

Also M_[2,3]=1/N→0. Equations (9), (11), and the nonnegative final Q_3 excess imply

    0≤U_2−U_3≤U_2−H_0<7/(2N)→0.                                           (14)

But Λ_[2,3]=L/(2N)→1/4. Therefore no fixed finite nonnegative constants A,B,C can make the batchwise inequality

    Λ_batch ≤ A M_batch + B |Φ_φ(P)−Φ_φ(Q)| + C (R(P)−R(Q))                  (15)

valid for all frozen exact batches. This covers cell-mass entropy φ(s)=−s log s with φ(0)=0, collision mass φ(s)=s², and every fixed continuous additive mass potential of the displayed form. The conclusion also covers a signed potential drop, since its absolute value is the more generous allowance.

This does not rule out a potential depending on cut positions, source geometry, capacity-dependent singular weights, or the past history; nor does it rule out charging different batches jointly. It identifies a precise failure of one local telescoping strategy, rather than claiming a general amortization impossibility.

## 6. Quantifiers and what remains open

The family proves that even unique exact targets and max-common selection can produce constant proxy overcharge with vanishing physical movement. It realizes this inside a complete certificate with ε→0. It is therefore stronger than an abstract ordered-cut picture or a hypothetical edge-weight example.

It does not prove that this certificate minimizes Λ. Other certificates may skip anchor 3, choose a different admissible first chord, or qualify for an earlier pure-S finish. The construction here neither excludes nor analyzes those possibilities. Its own normalized quantity ε_L^(1/4)Λ_full tends to zero, not infinity. The negative endpoint requires divergence after an infimum over every frozen choice, which is wholly different.

No source-independent upper bound on (3) is proved. No genuine full-history M lower bound is proved. The all-N positive endpoint and the all-certificate normalized-divergence endpoint remain open in this author contribution. The useful new obstruction is the genuine separation (6), together with the precisely scoped failure (15); the geometric identities explain exactly what extra cumulative information a positive proof must control.
