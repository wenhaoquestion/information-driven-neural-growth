# R18: a universal quarter-power tail for the arbitrary pairing phase

P09-R18-ARBITRARY-PAIRING-PHASE. **Positive endpoint.** Under exactly the frozen original-source pairing-representative premise, the construction below gives one attained original complete history with
\[
 \boxed{M_{\rm tail}\le
 \left(1+\frac94\sqrt{2\pi}\right)\varepsilon^{-1/4}
 <7\varepsilon^{-1/4}.}
 \tag{1}
\]
Its actual prefix, including entry into the chosen \(k_0=\lceil N/2\rceil\) state, is executed and paid, with the separate finite bound
\[
 \boxed{M_{\rm prefix}<
 \frac{(k_0-2)(k_0-1)}2.}
 \tag{2}
\]
Thus \(C=7\) is an explicit absolute answer to R18. The earlier prefix is not claimed to have the same accuracy order. This does not prove the general complete-history quarter-power conjecture.

This manuscript and the three participating author appendices form the scientific package for the sole subsequent non-author formal review. AUTHOR_MATCHING_UPPER.md and AUTHOR_ENTROPY_AMORTIZATION.md give the jointly developed positive proof; AUTHOR_SOURCE_LOWER.md proves an independent necessary true-source restriction and preserves unsuccessful lower routes. That auxiliary restriction is not needed for (1).

## 1. Unchanged original source, benchmark, and allowed class

Let \(N\ge5\), \(m_i=1/N\), \(0<x_1<\cdots<x_N<1\), \(0<\varepsilon\le1/2\), and
\[
 Q=\lfloor N/2\rfloor,\qquad k_0=N-Q.
\]
The only additional source premise is the frozen one: every original unrestricted at-most-\(k\) TOTAL optimum, \(k_0\le k\le N-1\), has an exact-\(k\) continuous singleton/adjacent-pair representative. No symmetry, convexity, monotonicity, endpoint distance, entropy floor, spacing or divisibility of the actual pair costs is assumed.

The allowed class remains all original complete qualifying E/S histories, including all qualifying inherited \(k_0\) states and all approximate outputs with larger cells. Our witness chooses exact anchors and pair outputs; this is a construction inside that class, not a restriction of its infimum. The attained bound (1) implies
\[
 \nu(D,\varepsilon)\le M_{\rm tail}(\sigma)<7\varepsilon^{-1/4}.
\]
It therefore excludes the frozen divergent normalized-tail negative endpoint on this domain. No claim about every possible initial state is needed for this existence upper bound.

## 2. The original-risk curve and its entropy envelope

For each original adjacent gap, define its actual excess
\[
 w_i=\frac{2h((x_i+x_{i+1})/2)-h(x_i)-h(x_{i+1})}{N}>0.
\]
A matching A of the original N-vertex path represents a genuine singleton/pair partition, of TOTAL risk \(H_0+W(A)\), where \(W(A)=\sum_{i\in A}w_i\). Let \(F(q)\) be the minimum weight of a cardinality-q matching, \(0\le q\le Q\). The convention \(F(0)=0\) is mathematical only.

For \(1\le q\le Q\), matching partitions are original admissible partitions, and an original optimizer is a matching by the domain premise. Both comparisons give
\[
 U_{N-q}=H_0+F(q).
 \tag{3}
\]
This identifies a value; it does not redefine original \(U_k\). Put
\[
 f_s=F(Q-s),\quad 0\le s\le Q,\qquad D=Q-1.
\]
Physical tail indices are only \(0\le s\le D\), corresponding to \(k=k_0+s\); \(s=Q\) is never a physical output.

The matching value F is strictly increasing because weights are positive. It is discretely convex for arbitrary weights: take optimal matchings of sizes q−1 and q+1. Their symmetric difference contains an alternating path with one extra edge from the larger matching. Swap that component. Both resulting matchings have size q, with unchanged combined cost, so
\[
 2F(q)\le F(q-1)+F(q+1).
\]
Consequently f is decreasing and convex, and \(d_s=f_s-f_{s+1}\) is positive and nonincreasing.

The sole imported substantive scientific inequality is the accepted R17 bound for actual equal-weight sources:
\[
 w_{(t)}\le8\pi^2H_0/t^3,\qquad t\ge2,
 \tag{4}
\]
where decreasing order statistics are used. It is never applied at t=1.

For each \(1\le s\le Q\), remove the s largest-weight edges from consideration. Any fixed cardinality-Q matching loses at most s edges, leaving at least Q−s. A Q−s subset is a feasible comparison matching whose cost is at most the sum of all remaining weights. Hence
\[
 \boxed{0\le f_s\le\sum_{t>s}w_{(t)}
 \le\frac{4\pi^2H_0}{s^2}.}
 \tag{5}
\]
The last step uses \(\sum_{t=s+1}^\infty t^{-3}\le1/(2s^2)\). This is an offline comparator, not a free physical edge deletion. The possibly exceptional largest pair cost is absent whenever (5) is used.

For even \(a\ge2\), \(a\le Q-1\), convexity and (5) imply
\[
 \frac a2\,d_a\le f_{a/2}-f_a\le f_{a/2},
 \qquad
 d_a\le\frac{32\pi^2H_0}{a^3}.
 \tag{6}
\]

## 3. Two exact endpoints give one cheap batch

Fix the actual exact q-matching A and p<q. Choose an optimal p-matching B. Its symmetric difference with A consists of disjoint alternating path components. Components have cardinality changes zero, +1 or −1 when moving from A to B.

A zero-change component can be exchanged in either direction while retaining the endpoint cardinalities. Optimality at both endpoints forces its cost difference to be zero. Replace B there by A, eliminating that component while keeping B optimal. Likewise, if both +1 and −1 components occur, exchange their union: its cardinality change is zero, both endpoint optimalities force zero combined cost difference, and replacing B by A on that union removes both components. Repeat finitely.

The resulting B is still an exact p-matching, A is never changed, and the difference now consists of exactly q−p **vertex-disjoint deletion paths**. Path j has \(r_j\) old pair edges and \(r_j-1\) new pair edges on \(2r_j\) consecutive atoms. Let \(g_j\) be its weight decrease. Sort these paths in nonincreasing \(g_j\). After l completed paths, the actual matching cost is
\[
 F(q)-\sum_{j\le l}g_j
 \le\left(1-\frac l{q-p}\right)F(q)+\frac l{q-p}F(p).
 \tag{7}
\]
The average of the largest l gains is at least the overall average; no sign assumption on the individual gains is needed. Disjoint supports ensure every partial exchange remains a matching.

Each path is one legal original capacity stage. In local coordinates its old pairs are
\((1,2),(3,4),\ldots,(2r-1,2r)\); its new pairs are
\((2,3),(4,5),\ldots,(2r-2,2r-1)\), with singleton endpoints. Move the old internal boundary tokens at \(2,4,\ldots,2r-2\) one atom left, in increasing order, and then use the stage's sole S at \(2r-1\). Every move is a true adjacent E, strictly between the current neighbors, and costs exactly \(1/N\). For r=1 use S alone. Exterior cuts remain fixed. This retains every permanent token and produces exactly the new matching.

The path fee is \((r-1)/N\). Since \(2\sum_jr_j\le N\), one whole batch has
\[
 \boxed{M_{\rm batch}=\frac1N\sum_j(r_j-1)\le1/2.}
 \tag{8}
\]
It spans q−p actual capacity stages, one S per stage. It ends at the exact B that becomes the fixed current state for the next batch. Supports in later batches may overlap and are charged again. The alternative one-atom-right route in AUTHOR_MATCHING_UPPER.md is also legal; the left route above fixes a single witness convention.

If a chord of f from u to v has error at most \(\delta=\varepsilon H_0\) at every intermediate integer, apply this batch with \(q=Q-u\), \(p=Q-v\). Equations (3) and (7) certify all actual outputs in that batch:
\[
 R(P_{k_0+s})\le H_0+f_s+\delta
 \le(1+\varepsilon)U_{k_0+s}.
 \tag{9}
\]
There is no accumulation of approximation error between batches because their endpoints are exact and physically inherited.

## 4. Finite chord selection with a counted number of batches

For any convex decreasing sequence on integers a,…,b, define the chord error
\[
 E(u,v)=\max_{u\le t\le v,\ t\in\mathbb Z}
 \left[\frac{v-t}{v-u}f_u+\frac{t-u}{v-u}f_v-f_t\right].
\]
Starting at a, choose the farthest integer endpoint v≤b with \(E(u,v)\le\delta\), then continue from v. A one-step chord always qualifies, so this produces a concrete finite partition into m chords.

For any interior t, the chord gap equals
\[
 \frac{(t-u)(v-t)}{v-u}
 \left[\frac{f_u-f_t}{t-u}-\frac{f_t-f_v}{v-t}\right].
\]
The bracket is the difference of average deletion gains. Thus
\[
 E(u,v)\le\frac{v-u}{4}(d_u-d_{v-1}).
\]
For each nonfinal selected chord [u,v], its one-step extension is rejected. With \(\ell=v-u\ge1\),
\[
 \delta<E(u,v+1)\le\frac{\ell+1}{4}(d_u-d_v)
 \le\frac{\ell}{2}(d_u-d_v).
\]
The lengths sum to at most b−a, while these successive slope drops telescope to at most \(d_a-d_{b-1}\). Cauchy–Schwarz gives
\[
 \boxed{m\le1+
 \sqrt{\frac{(b-a)(d_a-d_{b-1})}{2\delta}}
 \le1+\sqrt{\frac{(b-a)d_a}{2\delta}}.}
 \tag{10}
\]
The m=1 case is immediate. This finite proof covers flat slope stretches, length-one intervals and a truncated final chord. No continuous curvature approximation is used.

For an even band start a and endpoint \(b=\min(2a,D)>a\), substitute (6), \(b-a\le a\), and \(\delta=\varepsilon H_0\) into (10):
\[
 \boxed{m_a\le1+\frac{4\pi}{a\sqrt\varepsilon}.}
 \tag{11}
\]
Each counted chord is realized by the actual batch from Section 3, so (11) counts charges on one history, rather than unrelated comparison bounds.

## 5. The actual schedule and the absolute constant

Set
\[
 \alpha=\varepsilon^{-1/4}>1,\quad
 \delta=\varepsilon H_0,\quad
 T=2\lceil\sqrt{2\pi}\,\alpha\rceil,\quad
 B=2\pi\alpha^2.
 \tag{12}
\]

Choose any exact Q-matching as the target at completed \(k_0\); Section 6 reaches it with paid actual actions. From that state:

1. Execute exact one-stage batches for the first \(\min(T,D)\) tail stages. Their cost is at most T/2. If D≤T, stop at N−1.
2. Otherwise the actual current state at s=T is exact. For even dyadic starts \(a=T,2T,4T,\ldots\) with a<B and a<D, partition \([a,\min(2a,D)]\) into the greedy delta-chords and execute their batches in order.
3. Stop at s=D if reached. If an exact dyadic endpoint a≥B is reached first, (5) gives \(f_a\le\delta\). Split any remaining matched pair with one S per stage until s=D. This final portion has zero E cost and actual risk at most \((1+\varepsilon)H_0\le(1+\varepsilon)U_k\). If T≥B, this rule applies immediately after the initial exact stages.

The S-only portion stops with one pair at capacity N−1. There is no physical output at N.

Let L be the number of nonempty dyadic bands used. Truncation can only reduce it, and
\[
 L\le\max\{0,\lceil\log_2(B/T)\rceil\}\le B/T,
 \qquad\sum_{\text{band starts }a}a^{-1}\le2/T.
\]
Equations (8) and (11) therefore give
\[
 M_{\rm tail}\le T/2+L/2+\frac{4\pi}{T\sqrt\varepsilon}.
 \tag{13}
\]
Since \(T\ge2\sqrt{2\pi}\alpha\), \(T/2\le\sqrt{2\pi}\alpha+1\), and \(1\le\alpha\), the right side is at most
\[
 \left(1+\frac94\sqrt{2\pi}\right)\alpha<7\alpha.
\]
The final comparison uses the elementary bound \(\pi<32/9\). If the initial exact portion already reaches D, its smaller cost also satisfies this bound.

This proves (1) on the same actual sequence certified by (9). All thresholds, tolerances, rejected chords and target selections define that sequence. No minimum over incompatible actual-cost certificates is taken, so the earlier C1 budget-availability issue does not arise.

Both parities are included: \(N=k_0+Q\), \(D=Q-1=N-1-k_0\). In particular, for even \(N=2L+2\), the first output is \(k_0=L+1\), and its first tail transition is included. The earlier R17 start at L+2 is not reused.

## 6. One complete paid prefix, with no free tail initialization

Every original at-most-k optimum has an exact continuous representative. Fix its optimal reports: Bernoulli cross-entropy is affine in x, and the reports' ordered slopes permit a nondecreasing minimum-loss assignment. Refit the resulting nonempty intervals. This cannot increase risk. If there were fewer than k cells, strict posterior order and strict concavity would permit an improving split, contradicting optimality. Thus exact continuous representatives exist at all prefix capacities.

Choose an exact P2 once for free. Choose any exact target at capacities \(3,\ldots,k_0-1\), and choose as \(P_{k_0}\) the desired exact Q-matching. At a prefix stage k→k+1, assign the k−1 old tokens in order to the first k−1 target cuts. Move left-going tokens in increasing order, then right-going tokens in decreasing order; ordered targets guarantee every move stays strictly between current neighbors. Each nontrivial move is one genuine adjacent E. Finally S inserts the one remaining target cut. This reaches the prescribed next state with its actual inherited identities.

Each old token moves by less than unit original mass, so the stage costs less than k−1. Summing all prefix stages, including entry into \(k_0\), yields (2). Every completed prefix output is exact for original \(U_k\); every cost is recorded. No cells or tokens are reinitialized at \(k_0\). The full S count is
\[
 (k_0-2)+(Q-1)=N-3.
\]
This constructs a finite qualifying **complete** history and proves class nonemptiness for the witness. Only its stated tail, after the completed \(k_0\) output, is charged in (1). Any separate improved prefix result would need compatibility with this actual chosen state before it could be combined.

## 7. An auxiliary true-source restriction

The positive proof uses only the frozen representative premise and accepted rank bound (4). The independently developed source-author lemma is retained as an additional result, not an assumption of (1).

If an original exact optimum contains adjacent cells \(\{i,i+1\}\mid\{i+2,i+3\}\), then
\[
 w_i+w_{i+2}\le
 \frac{2}{(\sqrt{2/\kappa}-1)^2}\,w_{i+1}
 <200w_{i+1},\qquad \kappa=\frac{\log3}{\log2}.
 \tag{14}
\]
AUTHOR_SOURCE_LOWER.md proves this with actual triple+singleton competitors, a scalar entropy contraction, and a self-contained Hilbert-distance representation of the pair Jensen gap. In outline, raw pair excess \(g\) has \(\sqrt g\) satisfying the triangle inequality, and the raw triple excess satisfies \(T(a,b,c)\le\kappa g(a,c)\). The two triple+singleton competitors for the adjacent pairs then imply (14). The exact scalar and integral proofs are included in that appendix and belong to this round's formal scope.

At even N the minimum-capacity pair representative is the unique perfect adjacent pairing, so (14) holds between each consecutive pair of its cells. At odd N it has one singleton, at an odd atom index; the bound applies inside each of the two pair runs and is not asserted across that singleton. This necessary condition is not a characterization of realizable pair costs or a source satisfying all original-optimum premises. It explains why a free edge-weight lower example cannot simply be declared a true source. The new positive theorem itself excludes the frozen negative endpoint.

## 8. Original physical reporting, costs, and scope limits

All prefix and tail E operations precede their stage's unique S. At new capacity K, E operates on K−1 complete cells with resident sequence
\[
 K-1,\ K,\ K,\ K-1,\ K-2,\ K-1,\ K-1.
\]
The true merge buffer is released as specified, and S reaches K. Thus the constructed witness has \(W\le K\), within the unchanged allowed \(K+1\). All outputs complete their transactions and retain their real geometric state and ordered token identities. Temporary cells larger than pairs are permitted and reported; the original allowed output class is never narrowed.

For every actual E, report
\[
 R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves old P; merged routing, releases and report preparation serve true \(P^-\); resplit commits \(P'\). S serves the old state until refinement commits. Initial P2 uses U2. Every later stage entry and every old, merged, resplit, buffer, S and output state uses the **original new-stage \(U_K\)**, even when the serving cell count temporarily drops. No transient quality ceiling or J restriction is introduced. Every repeated crossing is charged, including revisits in later batches and the separately accounted prefix.

Scientific numerical/source/candidate evaluation, enumeration, scans, simulation, training, external search, installation, payment and upload are all zero. The finite minima, greedy chord tests and analytic thresholds describe an existence construction; they were not evaluated on a scientific instance. Source reads, exact optimum and candidate evaluation/rejection, precision, sorting, tie choices, chord and route selection, refitting, risk reports, token records, routing writes, logs and storage remain separate from M/J/W. The theorem does not bound computational complexity or neural-training performance.

The result closes R18's arbitrary-realizable-pairing **tail** endpoint with C=7. It does not close arbitrary-source complete quarter-power, general square-root, general static potential, external originality or practical total-cost obligations. Frozen inputs, old deliveries, global controls and M68 are untouched; no successor is opened. Actual first-write and pre-review bytes are retained. One pre-review typesetting escape repair is recorded separately from mathematical corrections; it changes no theorem.
