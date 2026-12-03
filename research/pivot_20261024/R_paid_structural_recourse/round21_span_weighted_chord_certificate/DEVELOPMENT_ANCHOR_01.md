# R21 anchor geometry: first actual development record

Author role only. This is the first saved development state, not a referee report or a claim to solve the full R21 endpoint. Live STOP was absent at intake and immediately before this write. No scientific program, numerical instance, enumeration, parameter scan, simulation, external search, or installation has been used.

## Intake and provenance

The five frozen R21 files were read in this author session: `QUESTION.md`, `OPERATION_PROTOCOL.md`, `QUALITY_ADDENDUM.md`, `DISPATCH.json`, and `DISPATCH_MESSAGE.md`. The protocol and quality addendum were read again after context compaction. No older scientific file was opened by this author. R20 statements in the inherited task and parent messages are inherited context, not additional prior reads. The parent supplied the target-cell occupancy observation and requested a true-source separation between span proxy and physical movement. Another current author independently found a bridge-atom separation; ownership was coordinated so this file develops the explicit source proof and geometric identities while that author pursues the full-certificate obstruction.

## 1. Occupancy identity and exact overhead

In a fixed anchor batch from exact P to a max-common exact target Q, write a nontrivial chain as q_0<p_1<q_1<...<p_r<q_r. Its span is the sum of q_i-q_{i-1}. Each corresponding target cell (q_{i-1},q_i] contains exactly one exclusive old P cut. Conversely every target cell whose interior contains an old P cut occurs this way. The no-PP property excludes two old cuts in a single target cell. Therefore

    Λ_batch = (1/2) Σ { m(C): C is a target Q cell containing an old P cut in its interior }.

Common cuts do not count. Nested old cuts give Λ=0. If L_e and R_e are the two physical directional fees of chain e, then L_e+R_e=span(e)/N and the prescribed route costs min(L_e,R_e). Hence

    Λ_batch − M_batch = (1/2) Σ_e |L_e−R_e|.

The identity isolates the potentially large unused direction. It supplies no summability over repeated coverage. Since every covered target cell is nonsingleton and a b-cell partition has Σ_C(|C|−1)=N−b, it also gives Λ_batch≤min(1/2,(N−b)/N).

## 2. A geometric template that is not a true-source obstruction

Consider hypothetical partitions with a left cell [1,p−k+2], a middle cell [p−k+3,N−k+2] of fixed size N−p, and k−2 trailing singleton cells. At each next capacity the old left cut shifts left by one atom and the middle cell loses a right singleton. This creates q_0=p−k+1<p_old=p−k+2<q_1=N−k+1, with M=1/N but Λ=(N−p)/(2N) per step. This is only an ordered-cut template. No ordered binary source, exact optimality, multiplicative-chord obstruction, or forced choice among certificates has been established for it. It cannot be used as a negative answer. It explains why cell-size accounting without optimality information is insufficient.

## 3. Genuine exact-optimal one-batch separation

Let L≥65 be an integer, N=2L+1, and first use a repeated-level comparison list: L copies A of a=1/4; one bridge value t in (a,b); L−1 copies B of b=1/2; and one value c=3/4. The final source will be a strictly ordered perturbation, with original uniform atoms unchanged.

Put F=−h and J(S)=Σ_{i∈S}F(x_i)−|S|F(mean S), the unnormalized Jensen excess. Define D_3(t)=J(A+t)−J(B+t). At a it is negative and at b positive, while

    D_3'(t)=F'(mean(B+t))−F'(mean(A+t))>0.

There is a unique t_* in (a,b) with D_3(t_*)=0. The incremental cost of adding the low bridge to B+c is strictly larger than its incremental cost of adding it to B. One direct proof adds c to the right-hand group continuously in its mathematical weight: the derivative of the bridge increment with respect to that weight is strictly positive, since c is above both relevant means and the mean with t is smaller. Thus

    J(B+c+t)−J(B+c)>J(B+t).

Consequently D_2(t)=J(A+t)+J(B+c)−J(B+c+t) is negative at t_*. Choose t just above t_* so that both D_3(t)>0 and D_2(t)<0.

At capacity three, A | (t+B) | c beats (A+t) | B | c by D_3>0. It beats A | t | (B+c) because symmetry about b yields J(B+a)=J(B+c), and t>a yields J(B+t)<J(B+a).

At capacity two, (A+t) | (B+c) beats A | (t+B+c) by D_2<0. Its total excess is at most D_F(t,a)+D_F(c,b)≤log 4+log 2<3, using the fixed reports a and b. The remaining seam competitor (A+t+B) | c has excess at least J(A+B). Since F''≥4,

    J(A+B) ≥ L(L−1)/(8(2L−1)) > (L−1)/16 ≥ 4.

The missing issue being resolved in the polished proof is not a numerical comparison: it is exclusion of cuts inside equal-valued runs. For adjacent mixed cells sharing copies of one repeated value v, the sum of their entropy perspectives is strictly concave in the allocation of those copies, so an interior allocation is not minimal when both endpoints remain nonempty. If one cell is pure v, transferring every v from the other cell into it strictly improves the objective whenever the other cell is mixed. If both cells are pure v, merging them costs zero; because k=2 or 3<4 distinct levels, some other cell is mixed and can be strictly improved by splitting it, retaining exactly k cells. This excludes every non-seam optimum and proves uniqueness among all continuous exact masks, not just the displayed seam candidates.

For the final strict source, retain t and c, replace the A values by a+δ i/(L+1), i=1,...,L, and B values by b+δ i/L, i=1,...,L−1. The unique repeated-list minimizers have a positive gap ζ to the other finitely many exact masks at capacities two and three, measured in normalized TOTAL risk. This is an existence minimum, not an executed enumeration. Choose δ>0 smaller than min(t−a,c−b,1/8,ζ/12). All source and report values remain in [1/8,7/8], where |h'|≤log 7<3, and every partition risk moves by at most 3δ. Therefore all competing gaps remain positive and the same two masks are unique exact continuous optima.

Thus actual P_2 has p=L+1 and the unique exact Q_3 has q_0=L,q_1=2L. The only chain has span L, left fee 1/N and right fee (L−1)/N. The prescribed cheaper route performs p→L followed by S at 2L, giving

    M_[2,3]=1/N,     Λ_[2,3]=L/(2N),     Λ_[2,3]/M_[2,3]=L/2.

The target is automatically max-common because it is unique. A unit anchor interval is multiplicatively admissible for every allowed ε because its only integer stages are its exact endpoints. There is one chain, so gain ordering is automatic. The source is a genuine strictly ordered interior binary uniform source. The original unrestricted U_k and TOTAL H_0 remain the original benchmark; only the accepted continuous representative property is used.

## 4. Limits and next proof obligations

This disproves a universal constant batchwise comparison Λ≤K M within the exact frozen certificate geometry. It does not prove divergence of ε^(1/4) inf_C Λ. In particular a certificate may choose its next exact anchor above three; this construction does not force anchor three or exclude such bypasses. M≤Λ must never be inverted into a physical-M lower bound. A full legal certificate can include this initial batch and then use exact unit stages, but existence of an expensive optional certificate says nothing about the infimum.

The polished author file will give the complete no-interior-cut lemma, the derivative proof of the strict increment inequality, and the protocol ledger for the one physical E and one S. Computational choices of t, ζ and δ are mathematical existence choices with offline comparison/precision costs separately acknowledged; no finite numerical source has been generated or evaluated.
