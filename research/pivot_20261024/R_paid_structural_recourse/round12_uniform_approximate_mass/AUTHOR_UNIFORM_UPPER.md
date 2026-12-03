# Participating-author proof: entropy-budgeted endpoint compression

P09-R12-UNIFORM-APPROXIMATE-MASS. This is an author development, not the independent review. Only this author file is written. Live STOP was absent when checked before reading and again before writing. All scientific numerical evaluations, enumeration, scans, simulations, training, external search, installation, and uploads are zero.

## 1. Claimed full endpoint

For every frozen uniform source, there is one actual complete legal path in the original class F_2 with

\[
 \boxed{M\le C_*:=\frac{8+2/e}{2\log(4/3)}<16.}
 \tag{1}
\]

Consequently M_2(mu)≤16. The construction changes the exact endpoint selection problem by compressing two carefully chosen endpoint blocks only as an offline restriction of the allowed cuts. It does not change the original source, its H0, its Uk, its physical atoms, or any denominator. Compressed blocks are unions of real atoms, and crossing such a block charges its entire real mass. The blocks are later split by ordinary S actions.

The main new ingredients are: a capacity-preserving two-tail comparison; an entropy budget that bounds core mass times the logarithmic risk range; and an original-Uk anchor clock for restricted exact targets. The old R6 exact-target transport and physical bridge are used as an explicit dependency.

## 2. Notation and a one-sided gap estimate

For a nonempty contiguous set A, write

\[
 H(A)=\sum_{i\in A}m_i h(x_i),\qquad
 G(A)=r(A)-H(A)\ge0.
\]

The empty set has H=G=0. Throughout H0=H([1,N])>0. For any nested contiguous prefixes, G is nondecreasing: adding an atom changes G by the nonnegative Jensen gap for merging the old block and that atom. The corresponding statement holds for suffixes.

**Lemma 1 (bounded posterior endpoint gap).** If all posteriors in A lie in (0,z], with z≤1/2, then

\[
 G(A)\le m(A)z\le z.
 \tag{2}
\]

Indeed, with u the block mean, concavity and h(0)=0 give

\[
 H(A)\ge m(A)\frac{u}{z}h(z).
\]

The elementary entropy bounds h(u)≤u[log(1/u)+1] and h(z)≥z log(1/z) yield

\[
 G(A)\le m(A)u[\log(z/u)+1]\le m(A)z.
\]

For the last inequality put v=u/z∈(0,1]; v[log(1/v)+1]≤1. Reflection x↦1−x gives the identical bound for a suffix whose reflected posteriors lie in (0,z]. No small-posterior asymptotic is used.

## 3. Choose the tails using disjoint entropy budgets

Let L={i:x_i≤1/2} and R={i:x_i>1/2}; these are a prefix and a suffix, either possibly empty.

If L is nonempty, choose the longest prefix A⊆L satisfying

\[
 G(A)\le H0/4.
 \tag{3}
\]

Such A exists because a singleton has gap zero. If L is empty set A=∅. If R is nonempty, choose the longest suffix B⊆R satisfying G(B)≤H0/4; otherwise B=∅. The two tails are disjoint. Let the uncompressed core C=[1,N]∖(A∪B), and put

\[
 G=G(A)+G(B)\le H0/2,\quad
 \beta_L=m(L\setminus A),\quad
 \beta_R=m(R\setminus B),\quad
 \beta=\beta_L+\beta_R=m(C).
 \tag{4}
\]

In the frozen uniform source β=|C|/N.

**Lemma 2 (mass times risk range).** These particular tails satisfy

\[
 \boxed{\beta\log\frac{\log2}{H0}\le8+2/e.}
 \tag{5}
\]

If βL=0 its contribution is zero. If βL>0, let z be the posterior of the first atom of L∖A. Maximality of A implies that the enlarged prefix A+ consisting of A and this atom has G(A+)>H0/4. Every posterior of A+ is at most z≤1/2, so Lemma 1 implies

\[
 H0<4z.
 \tag{6}
\]

All atoms of L∖A have posterior between z and 1/2, where h is increasing. Hence

\[
 H0\ge\beta_L h(z)
 \ge\beta_L z\log(1/z),\qquad
 H0\ge\beta_L z\log2.
 \tag{7}
\]

Combining (6) and (7),

\[
 \beta_L\log(1/z)<4,
 \qquad
 \beta_L\log\frac{\log2}{H0}
 <4+\beta_L\log(1/\beta_L).
 \tag{8}
\]

The same argument, reflected, applies to βR. Summation and t log(1/t)≤1/e for t∈[0,1] prove (5), with 0 log(1/0):=0. The bound is deliberately loose when one side is empty. Crucially, it applies to sources arbitrarily near either entropy endpoint.

## 4. A capacity-preserving comparison with the original Uk

The compressed source consists of A if nonempty, then every core atom individually, then B if nonempty. Let q be its number of atoms, let V_k be its unrestricted deterministic at-most-k TOTAL optimum for 1≤k≤q, and let

\[
 H_c=H0+G
 \tag{9}
\]

be its all-singletons TOTAL risk. Each macroatom has its real mass and its posterior mean. The compressed posteriors are strictly increasing: a mean of a nontrivial ordered block lies strictly between its extreme atom posteriors, and the following block is strictly to its right. Its atoms and its partitions are mathematical restrictions of original contiguous blocks, never new physical atoms or free cell objects.

The accepted one-dimensional interval-optimum property supplies a continuous partition attaining each original unrestricted at-most-k value U_k. It is also applicable to the compressed source. Thus V_k is attained by a continuous partition; by strict concavity and strict ordering an exact k-cell representative exists when k≤q.

**Lemma 3 (two-tail restriction, without spending extra cells).** For all 2≤k≤min(q,N−1),

\[
 \boxed{U_k\le V_k\le U_k+G.}
 \tag{10}
\]

The lower bound follows because compressed partitions are original partitions. For the upper bound start with a continuous representative of an original optimum having at most k cells. To forbid internal cuts of the prefix A, do nothing if there is no such cut. Otherwise insert the right endpoint of A as a boundary if absent, and remove every boundary strictly inside A. The insertion costs at most one boundary; at least one internal boundary is removed, so the cell count does not increase.

For the risk bound, first refine by the right endpoint of A. Refinement cannot increase risk. Then merge only the cells lying in A. Their pre-merge total risk is at least H(A); replacing it by r(A) raises risk by at most G(A). This operation results in no internal cut of A. Repeat the reflected operation for B. Its new boundary is outside the interior of A, so the second operation preserves the first restriction and again does not increase cell count. The total increase is at most G(A)+G(B).

The resulting partition is a partition of the q macroatoms with at most k cells. This proves the upper bound for at-most-k V_k. If an exact k-cell witness is needed, split at unused macroatom gaps until k cells are present; these are feasible whenever k≤q and only decrease risk. There is no assertion for arbitrary interior compression blocks, for which this capacity argument would not automatically work.

In particular,

\[
 H_c\le V_k\le U_k+G\le\tfrac32 U_k,
\qquad V_2\le\log2\quad(q\ge2).
 \tag{11}
\]

The first chain in (11) uses the original-capacity range 2≤k≤min(q,N−1); the final V2 inequality is asserted only when q≥2. That inequality holds because every partition risk is at most the one-cell risk, which is at most log2. It does not replace the original denominator by V_k. V_k itself remains defined for 1≤k≤q, and Hc=V_q; no original U1 or UN is introduced.

## 5. New original-Uk anchor schedule on exact restricted targets

Suppose first q≥5, so the original R6 source-size domain applies directly. Choose one exact compressed 2-cell partition P2 as the single free initial state. By (11) it is a valid original factor-two P2. At an actual anchor a, the physical output is a particular exact compressed a-cell optimum P_a and has risk V_a.

If there is b with a<b≤q−1 and original U_b<V_a/2, choose the least such b. Choose an exact compressed b-cell target Q using the R6 fixed-current transport theorem. This theorem concerns any a<b and needs no halving condition, so it applies to the compressed source and to the particular physical old P_a. It gives an ordered token injection with minimum cost at most

\[
 \frac{\beta_c}{2},\qquad
 \beta_c=1-m(\text{first macroatom})-m(\text{last macroatom})\le\beta.
 \tag{12}
\]

If both sides are present, βc=β; if just one side is present, the other endpoint is a core atom and βc≤β. There is at least one nonempty chosen tail, so these cases are exhaustive.

Use the accepted R6/R4 physical bridge with a true minimum global injection, not merely a cost certificate. At each intermediate capacity t=a+1,...,b−1, insert one unmatched target boundary by S. These actual outputs refine P_a. The defining choice of b therefore gives

\[
 R(P_t)\le V_a\le2U_t.
 \tag{13}
\]

At the final stage b, execute the R6 old-token movement order, with all early-born tokens fixed, then the final S. The output Q is exactly compressed-optimal and by (11) is original-factor-two. All macroatom boundaries are original atom gaps; each movement pays the sum of the actual original masses crossed. Thus this is a physical path in the frozen source, and its epoch mass is at most β/2.

The next anchor risk obeys a strict contraction:

\[
 V_b\le U_b+G\le\tfrac32U_b<\tfrac34 V_a.
 \tag{14}
\]

The middle inequality uses G≤H0/2≤U_b/2. It does not assume that the prior output was original-exact.

Retain Q itself, including its permanent token identities, as the next old anchor and repeat. If no such b exists, continue by ordinary S at unused macroatom gaps through capacity q−1. All those outputs refine the final anchor and satisfy the same original factor-two inequality by the absence of another b.

If L_* is the number of these actual reconstruction epochs, the finite decreasing sequence of anchor risks, all at least Hc, gives

\[
 L_*\le\frac{\log(V_2/H_c)}{\log(4/3)},
 \qquad
 M\le\frac{\beta L_*}{2}.
 \tag{15}
\]

This includes L_*=0 and V2=Hc. If L_*>0 the contraction is strict, but the non-strict displayed bound suffices. Repeated moves at different epochs are paid separately in the sum; (15) concerns the one recursively retained physical path.

## 6. All original capacities, including the small-q cases

If q≤N−1, at capacity q perform the one S needed to split the sole remaining nonsingleton compressed cell of the (q−1)-cell state. This produces every macroatom as a separate cell and has risk Hc≤3H0/2. For later capacities q+1,...,N−1, split original atoms inside the tails by ordinary S in any fixed order. Every such refinement has risk at most Hc≤3H0/2≤2U_k. There are enough original atom gaps to reach N−1 cells. If q=N this continuation is unnecessary: the preceding construction already ended at the requested N−1 capacity.

If q=2, use the two macroatoms as free P2. Its risk Hc≤3H0/2 makes every subsequent pure-S refinement admissible. If q=1, the one macroatom is the whole original source; choose any continuous free P2, which refines it and has risk at most Hc≤3H0/2. Again use only S thereafter. These cases have M=0. No two-cell state is pretended to exist in a one-atom compressed source.

For q=3, choose an exact compressed P2. One S at stage 3 produces all three macroatoms, after which the preceding pure-S continuation applies; M=0. For q=4, choose exact compressed P2 and any exact compressed 3-cell target Q3. There is one old cut and two target cuts. Inject the old cut into a nearest target. If it already lies there, only S is needed; otherwise move it with one E and then S at the unmatched cut. The unmatched cut is outside the closed movement span, by nearest-target minimality, so the E and S are legal with the original token. The movement span lies between macroatom gaps and crosses neither outermost macroatom, hence costs at most βc≤β≤1. The stage-3 output is Q3 and satisfies (11). At stage 4 a single S produces all four macroatoms, and later outputs are pure-S refinements. Since N≥5, every stage just described is within the required capacities. This direct treatment does not extend the cited R6 theorem beyond its stated source-size domain.

Thus every original output capacity 2,...,N−1 is present, with exactly one S per stage. The total S count is N−3. For q≤4 the full path has M≤1.

## 7. Close the constant

For q≥5, equations (5), (9), and (15) imply

\[
 \begin{aligned}
 M
 &\le\frac{\beta\log(V_2/H_c)}{2\log(4/3)}\\
 &\le\frac{\beta\log((\log2)/H0)}{2\log(4/3)}\\
 &\le\frac{8+2/e}{2\log(4/3)}<16.
 \end{aligned}
 \tag{16}
\]

For an entirely elementary final comparison, log t≥2(t−1)/(t+1) for t≥1, so log(4/3)≥2/7; also e>2. Hence C*<(9)/(4/7)=63/4<16. No decimal calculation or numerical risk evaluation is needed.

In the uniform frozen domain each nontrivial E crosses at least one atom and therefore costs at least 1/N. On this same path the optional consequence J≤NM<16N follows. This is restricted to the uniform domain and is not an assertion of the already refuted general linear-J claim.

## 8. Physical states, reporting, and resources

The transfer never carries extra live macroatom objects. A macroatom is only an offline prohibition on certain cut positions before the tail is released. Every serving cell remains a real contiguous original-atom block.

At a bridge stage of capacity K=b there are b−1 complete serving cells before the final S. Each E uses the original one-buffer true-merge transaction; the accepted R6 schedule has W≤K, and hence meets W≤K+1. Each later S also has W≤K. No token is deleted, replaced, renamed, or passed through a neighboring token. Early inserted tokens are kept fixed by the true minimum-injection avoidance lemma; old right movers are processed right-to-left and old left movers left-to-right. Every endpoint is transaction-complete and its identities carry to the next stage.

For every physical E on the actual neighboring cells D,E, the required three TOTAL risks are exactly

\[
 R(P),\quad
 R(P^-)=R(P)-r(D)-r(E)+r(D\cup E),\quad
 R(P')=R(P)-r(D)-r(E)+r(D')+r(E').
\]

Buffer creation serves P; merged-route submission, old-cell releases, and split preparation serve the genuine P^-; final split submission serves P'. At every new stage entry and throughout its temporary states, the denominator is the original U_K, even during a merge. Each S reports the pre-commit old state and post-commit refinement with that same denominator. The initial state uses original U2. The proof supplies exact state formulas and the finite state/action selection rule; it imposes no transient-quality ceiling and never substitutes V_K or a smaller-capacity denominator.

Finding the maximal safe tails and exact original/compressed minima is an offline finite existence specification. Source access, prefix statistics, exact entropy predicates, candidate comparisons and rejections, real precision, target and injection selection, report/refit computation, routing writes, log storage, token records, and source tables are separate costs. No bound on total computation, efficient numerical search, or neural training is claimed. The only free choice is the original initial P2.

## 9. Dependencies, development history, and scope

Mathematical dependencies used here are the R6 accepted arbitrary a<b fixed-current exact target theorem D≤βc/2, its minimum-injection avoidance and physical bridge as exposed in THEORY.md §§6–7, and the accepted ordered interval representative of unrestricted binary-entropy optima. The R6 coordinator acceptance was read and provides the old scope and clock baseline; its O(loglog N) conclusion is not used as the new constant. R10 coordinator acceptance and R11 coordinator acceptance/RESULT/FAILED were read solely to maintain their established boundaries: exact-at-every-original-capacity is unavailable as a universal constant mechanism, and near-half zero movement is not the claimed advance. No old author drafts were read.

The author first considered a one-shot safe-tail compression transfer with the old logarithmic clock but without a universal tail-mass certificate. That provisional idea did not settle the problem. The new Lemma 2 resolves that missing point: if a tail cannot be enlarged without exceeding its entropy budget, its first excluded posterior certifies a bound on core mass times the logarithm of the full risk range. Combined with the original-Uk 3/4 anchor contraction, this yields (16). This history is retained rather than describing the intermediate incomplete idea as a separate finished theorem.

During participating-author checks, the small compressed-source cases q=3 and q=4 were made direct constructions with M≤1, so the main proof invokes R6 only when q≥5. This is an author-stage scope clarification before any formal independent review; it changes neither the universal constant 16 nor the general q≥5 derivation.

The prior stable author version had SHA-256 4d7ad4657cbe848689cab2f2ba33d5f59d226cc74eef8408eb565a7bb11d75cd. Before formal freezing, a notation clarification restricted Lemma 3 and the original-Uk chain in (11) to 2≤k≤min(q,N−1), and explicitly conditioned the V2 inequality on q≥2. The compressed values V1,...,Vq remain defined, with Hc=Vq; the q=1 physical construction stays separate. This avoids implicitly introducing original U1 or UN and changes no scientific claim, proof step, or constant. The earlier hash is retained as author history, without reconstruction of its bytes.

The proof text is stated for the frozen uniform problem. Inspection suggests the mass/entropy inequalities and tail-compression construction may extend more widely; no separate nonuniform scientific endpoint, external originality claim, historical final-review obligation, or neural-network advantage is declared by this author file. The formal independent reviewer must not be an author of this development.
