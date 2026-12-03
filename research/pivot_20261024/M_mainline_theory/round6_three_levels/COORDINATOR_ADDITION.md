# Coordinator addition: a sharper baseline and exact fifth-level elimination
2026-10-25. This is new information within M6, not a separate assignment. The root pivot_audit derived the argument and the coordinator checked the inequalities. No numeric computation.

Keep C=(L+1)/log(L+1), K=1+C, t=1/(L+1). Any aggregate partition Q with at least three cells, masses each>=gamma and sum1, can be coarsened into at most three groups by centroid location: x<=t, t<x<1-t, x>=1-t. Empty groups are omitted.
For a nonempty left group let x*=max x_i, s=log(1/x*), M=sum m_i, z=sum m_i x_i. Then z>=gamma x*, M<=1, R_group<=z(L+s+1) and H_group>=zs. Thus R_group<=H_group+(L+1)z<=K H_group. Reflect for right group. For the middle group R_group<=M log2<=(log2)/h(t) H_group<=C H_group<=K H_group. Adding gives a coarsening of total risk<=K R(Q). If fewer than three groups, split along Q cells to obtain exactly three, without increasing risk. Any further compatible refinement to four also stays below K R(Q).

Apply to flat5, and set u=U3/U4>=1,v=U4/U5>=1. Three complete 3/4/5 chains give:
(1) preserve flat3 and refine twice: price<=uv;
(2) preserve flat4, M5 coarsen once and refine once: price<=max(K/u,v);
(3) preserve flat5, threshold-coarsen to3 and choose a compatible intermediate4: price<=max(1,K/v). Indeed coarse ratio K/(uv)<=K/v.
Therefore
tau345 <= min{uv,max(K/u,v),max(1,K/v)} <= K^(2/3).
Proof: if uv<=K^(2/3), use(1); if v>=K^(1/3), use(3); otherwise uv>K^(2/3) and v<K^(1/3), implying u>K^(1/3), so use(2).
This replaces the initial weaker K baseline. The real open range is Omega(sqrtK) to O(K^(2/3)). A complete writeup may incorporate this lemma with attribution; do not spend a new batch rediscovering it.

Exact finite interface:
For any exact-four partition Q of six original atoms, let q(Q) be the minimum original two-atom Jensen gap over pairs contained in a common cell of Q. Its best exact-five refinement has total risk H0+q(Q): retain the minimizing pair and split every other atom into singleton cells. Conversely every exact-five partition has exactly one pair, which must be contained in a Q-cell. Hence
tau345 = min over Q4 refining P3 of
max{R(P3)/U3,R(Q4)/U4,(H0+q(Q4))/U5}.
Exact capacities lose nothing: any at-most chain can be refined to exact capacities while respecting nesting and lowering risks, starting with the coarse level then the next. Please include an explicit short saturation argument if using this equality.
Q4 has either a triple or two disjoint pairs; the obstruction is a globally cheapest pair excluded by Q4, with its repair potentially damaging P3. This is a concrete compatibility question beyond two independently good adjacent hierarchies. Do not assume the interval-only restriction for arbitrary Q/P; a construction upper can of course choose intervals when justified.

