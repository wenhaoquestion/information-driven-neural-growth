# What a certified third cell changes

On the declared Seattle calendar, the 325 raw feature pairs induce **323 distinct partitions**. Three pairs of day indicators all partition the calendar into weekday, Saturday and Sunday. They give identical fitted three-leaf residuals, yet substituting one pair for another before forward validation can reverse the gate decision. On the synthetic grammar all 66 pair partitions are distinct. Everything below uses the registered grammars or an explicitly constructed count table. [Registration](../BRIEF.md) · [Executable enumeration](check_domain.py)

## Domain, support and residual functions

Let $D$ be the declared set of possible feature vectors. For feature set $A$, write $c_A(x)$ for its bit pattern and $P_A$ for the partition of $D$ by that pattern. Eligibility for a pair requires three or four nonempty parts **on $D$**, then at least eight released A observations in each of those parts in the current fit history. The first condition follows from physical encoding. The second changes as history changes. For an all-four pair at a common opening, the original and aware searches have exactly the same support test, four penalties, fitted offsets and role predictions at the shared bank prices. Their whole search can still nominate different challengers.

For a bank value $0<b<1$ the issued probability is $\sigma(\operatorname{logit}b+d)$. It is strictly increasing in the residual offset $d$. Two frozen offset maps equal on $D$ therefore issue equal probabilities there at **every common bank update**, even if the bank changes within a leaf. Conversely, a difference at a point gives different mathematical probabilities at that point. A machine implementation must also preserve the specified bitwise zero-copy of $b$ and its exact scoring/tie rules.

Let $F(P)$ be all grid-valued offset maps constant on each cell of $P$. Then $F(P)\subseteq F(Q)$ exactly when $Q$ refines $P$. Sufficiency follows by copying offsets onto the smaller cells of $Q$. For necessity, if one cell of $Q$ cuts across two cells of $P$, assign those two cells different grid values. Thus two complete function families agree exactly when their partitions agree, up to leaf relabeling. Their intersection is the set of maps constant on the common coarsening obtained by connecting inputs equivalent under **either** partition and taking transitive closure. Different partitions can issue the same particular function when fitted offsets happen to coincide. The topology, component tests, penalties and next permissible edits can still differ.

For the 26 calendar features there are 24 possible hour-threshold signatures and three one-hot day signatures, hence 72 physical vectors. Every pair of the 23 nested hour thresholds has three possible cells. Each of the three day-indicator pairs has three. The 69 hour-by-day-indicator pairs have four. The synthetic domain has $3\times2^{10}=3072$ vectors. Only features 0 and 1 omit the 01 cell. The other 65 pairs have four cells, including pairs with one threshold and one independent bit.

| Grammar | Original eligible pairs before finite support | Aware raw three / four | Aware distinct three / four | Eligible raw reachable leaf fits, original / aware | Unique grid-valued offset maps over all global, stump and pair states, original / aware |
|---|---:|---:|---:|---:|---:|
| Calendar | 69 | 256 / 69 | 254 / 69 | 276 / 1,044 | 997,161 / 1,276,451 |
| Synthetic | 65 | 1 / 65 | 1 / 65 | 260 / 263 | 937,981 / 939,081 |

Each raw leaf fit evaluates 11 grid offsets if computed independently. The calendar's three day pairs require three raw pair records but one fitted partition, reducing the 1,044 leaf fits for eligible pairs to 1,038 distinct-partition leaf fits if all attained minimum support. This arithmetic counts pair fits in one unrestricted catalogue search. Incumbent restrictions, finite support, separate nested/refit roles, intermediate table reuse and wall time have their own costs.

The executable obtains the function counts by enumerating every partition obtained by merging cells of an allowed topology. A map that takes exactly $r$ distinct offsets has a unique partition into its equal-value sets. For any one such partition the number of maps is $(11)_r=11!/(11-r)!$. Summing this across distinct equal-value partitions counts each map once. On the calendar the counts of such partitions for $r=1,2,3,4$ are $(1,371,414,69)$ originally and $(1,624,668,69)$ with the certificate. Each internal hour band adds one new binary partition (middle versus the two ends) and one three-part partition, for 1,100 new maps per band. The day partition adds only 990: all its binary groupings were already stumps. The total gain in calendar capacity is $253(1100)+990=279{,}290$ offset maps. The one synthetic band adds 1,100. The fixed one-dimensional band baseline alone can express 280,841 calendar maps across its 253 band pairs. The informed synthetic baseline has a single ternary partition and exactly $11^3=1,331$ maps. These are catalogue capacities. Actual eligibility and forward confirmation determine which growing states enter service.

## What remains reachable from an admitted stump

The following counts include the stump's own refits and any eventual refit of a pair containing it. They assume all physical cells meet minimum training support. Once a pair is admitted its future refits range over $11^3$ or $11^4$ offset maps according to its physical partition.

| Incumbent feature | Original legal pair IDs | Aware legal pair IDs / distinct partitions | Original / aware maps still expressible |
|---|---:|---:|---:|
| Calendar hour threshold | 3 | 25 / 25 | 43,681 / 70,301 |
| Calendar day indicator | 23 | 25 / 24 | 334,081 / 335,291 |
| Synthetic threshold | 10 | 11 / 11 | 145,321 / 146,531 |
| Synthetic independent bit | 11 | 11 / 11 | 159,841 / 159,841 |

A cache can key a partition by its vector of cell IDs on a fixed ordering of the **whole declared domain**, relabeling cells by first occurrence. It also needs a permutation from each raw feature pair's bit patterns to the cached leaf order. With a common fit history, relabeling preserves the per-cell observations, released-label numerator, bank-dependent log partitions and one ridge penalty per reachable coefficient. The cached fit can thus be translated back exactly, including the fixed zero sentinel in each unreachable slot. To rank candidates, restrict the raw feature sets by the current state, order equal objectives by reachable leaves and lexicographic feature IDs, then preserve the **chosen raw feature set** for the nested comparator roles and possible service.

For example, the globally first day pair is (weekday, Saturday). After a Sunday stump its legal equivalents are (weekday, Sunday) and (Saturday, Sunday). Global canonicalization followed by filtering the canonical pair alone would erase both legal expansions. Conversely, accepting the global canonical pair after the Sunday stump would illegally remove the admitted Sunday feature. A cache may report partition work saved while still charging and recording each raw consideration. Neither support on historically observed rows alone nor a shared current served probability is a complete cache key.

## A relabeled challenger can change the gate

Use three exhaustive one-hot indicators in order weekday, Saturday, Sunday, with 64 historical observations per day type at base 1/2 and respectively 55, 9 and 22 successes. Eight-per-cell eligibility holds for every reachable cell. Enumerating the ridge-penalized grid gives the following objectives: global 132.112, weekday 99.113, Saturday 113.822, Sunday 130.189, and 96.497 for **each** pair. Thus the pair really wins the historical search. Its fitted weekday/Saturday/Sunday offsets are $(1.5,-1.5,-0.5)$ under every labeling. The global refit is $-0.25$ and the served incumbent is zero.

Take four fixed forward panels with 16 observations per day type in each, original base values $(0.50,0.60,0.40,0.55)$, and success triples $(14,3,3),(13,2,3),(14,3,2),(13,3,3)$. These are supplied probabilities for a finite comparison, independent of the registered bank trajectories. Summing the original unpenalized Bernoulli scores gives T gains over I, global refit, weekday stump, Saturday stump and Sunday stump of **40.983, 36.849, −3.177, 28.858 and 32.027 nats**. The lexicographic pair (weekday, Saturday) fails the weekday hurdle. The alternate pair (Saturday, Sunday) would pass every hurdle with exactly the same T predictions. Selecting that alternate because its forward evidence looks better changes the registered policy. This example tests both component comparators under a moving common base without issuing any deployment.

An old fitting result cannot generally be carried to a new four-block history just because the feature partition, support counts and busy totals agree. For leaf $C$ the objective relative to its zero offset is

$$
\sum_{i\in C}\bigl[\log(1+e^{z_i+d})-\log(1+e^{z_i})\bigr] - d\sum_{i\in C} y_i + d^2/2,
\qquad z_i=\operatorname{logit} b_i.
$$

It uses each original bank price. With the same half-busy observations, a constant original base 1/2 fits offset zero, whereas a base 3/4 fits $-1$ in the executable example. A history cache needs the original per-grid scores or equivalent sufficient statistics, including those base-dependent terms and the exposure masks. A frozen validation role instead keeps its original offsets across the four issues and recomputes each issue's prediction using that issue's bank.

## Full-vector validation and transfer

The zero in an unreachable coefficient slot makes its stored representation deterministic. It has **no scored exposure** on the certified domain. At a genuinely reachable leaf the fitted coefficient can also be zero and must reproduce $b$ bit for bit. Distinguish these cases using the certificate's cell mask. A vector outside the declared domain is a contract violation even when its projected pair cell is reachable.

For example, every hour vector accompanied by day bits 000 passes **every** allowed one- and two-coordinate calendar projection. Each two-day pair already has an allowed 00 cell for the third day. The combination of three zeros is impossible. The resulting 24 vectors are exactly the extra vectors admitted by checking only pairwise projections: the hour implications enforce a proper threshold signature and the day pairs enforce at most one active day. The full calendar certificate additionally requires exactly one. In the synthetic grammar the single implication $x_1\Rightarrow x_0$ does suffice, because the other ten bits are unrestricted.

An encoding that adds a fourth day category with all three original day bits zero changes the physical domain. On 000 the fitted (weekday, Saturday) map above interprets pair cell 00 as Sunday and applies $-0.5$. The (Saturday, Sunday) pair interprets 00 as weekday and applies $+1.5$. At the same base 0.7 their predictions are 0.585962 and 0.912719. Neither pair hits a sentinel even though their old equivalence has failed. In another transfer, $D_1=\{00,10,11\}$ and $D_2=\{00,01,11\}$ have the same cardinality but incomparable supports. Data containing only 00 and 11 agree with either grammar. They cannot establish which middle cell exists or authorize treating the other as absent.

If an actually possible fourth cell has exposure probability $\epsilon$, $n$ independent observed features miss it with probability $(1-\epsilon)^n$. Conditional on that event, a model that includes the fourth cell can have exactly the same observed features and labels as one that forbids it: choose the same conditional law on the other cells. A procedure that certifies absence on every valid finite history of the smaller domain will falsely certify with probability at least $(1-\epsilon)^n$ in this construction. At $\epsilon=10^{-4}$ and $n=256$ this is 0.974724. Certification therefore comes from the physical encoding. Small training counts continue to block nomination on every cell the encoding permits.

Run `python3 -B research/growth_coordination_20261120/round_25/theory/check_domain.py` from the project root. The checker calls no deployment or data reader. [Grammar and finite-table checker](check_domain.py)
