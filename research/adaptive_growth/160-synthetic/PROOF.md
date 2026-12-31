# Certificate for the price boundary

## Feasible sets

All decisions concern the [frozen experiment](PROTOCOL.md). Fixing policy coins before service expresses a randomized bill as an average of deterministic pair bills. This includes correlated randomization of dates and message tables. Conditional means minimize squared error and do not change observations. A binding finite installation can move to request 1 while simulating its old behavior. Earlier rentals become cheaper installed reads, membership becomes redundant and first-request capacity can only increase. Thus immediate and never suffice for each binding buyer.

**The first lottery order needs separate treatment.** It precedes all data. Give the team the independent speed draw for free before choosing its reads and simulate each branch with a binding immediate installation. The same purchase price is paid, and any rental on a slow first request can become a cheaper installed use. Even if a branch makes different observation or signaling choices, each resulting deterministic plan costs at least the binding minimum before the option fee. This lower bound on a first order exceeds the winning lottery bill **before** the fee by over 0.005501. The remaining lottery search waits on request 1. No information about delivery is then available to either learner until an actual order, after the only exchange.

**All binary messages.** Under either source the probabilities of the visible first record split into the following likelihood classes. The numbers are in sixteenths. A win requires disagreement and the named sign matching Y.

| Read | Events | X is source | Z is source |
|---|---|---:|---:|
| X | match, miss | 14, 2 | 8, 8 |
| Z | match, miss | 8, 8 | 14, 2 |
| Both | agreement, X wins, Z wins | 8, 7, 1 | 8, 1, 7 |

Within each class the detailed record has the same conditional law in both worlds. A map that splits a class therefore induces a randomized binary channel on classes. Simulate it by drawing each table entry before service with the corresponding class probability. Given the source, the two first records are independent. Revealing this table to the receiver can only lower its optimal expected bill, which now averages deterministic table costs. One table does at least as well. The sender retains its record and has the same incoming information because the bits are simultaneous. Its own cost is unaffected by changing its outgoing map, since the learners have no later coupling and the objective adds their expectations. Apply the argument to both directions. See the [released proof](../128-synthetic/PROOF.md) for the raw-record reduction.

Up to a bit complement, there are three communication choices on one sign including silence and a paid constant, and five on both signs. Fix A as the designee by symmetry. B has 28 scripts, six single-sign openings times three choices plus two paid double-sign openings times five. Of these, five use the shared rental opportunity. The script counts after removing double bookings are

| Class | A scripts | A scripts consuming shared capacity | Pair count |
|---|---:|---:|---:|
| Binding | 28 | 5 | 28 × 28 − 5 × 5 = 759 |
| Lottery waiting initially | 17 | 5 | 17 × 28 − 5 × 5 = 451 |
| Spot | 22 | 10 | 22 × 28 − 10 × 5 = 566 |

A spot buyer can start with either membership choice and read both. The cheaper legal service suffices on each request since channel identity changes neither observations nor future rights. Ordinary membership never discounts spot reads. Both ways of paying for a second sign consume the same first-request capacity.

## Private recursion

Prior X odds are 9/7. Update by the local event likelihood ratio and once by the incoming symbol ratio. The latter comes from summing the transmitted event classes in the table. If the outcome of an X-win test is zero this ratio is 3/5. For a Z-win test the zero ratio is 5/3. All posterior odds thus have the form $(9/7)(3/5)^s7^i4^j$ with offsets $s=0,1,-1$. The [released lattice](../128-synthetic/continuation.py) permits up to two initial increments and then one per private request. Because all later history is private and inputs are fresh, a learner's posterior, time and contractual rights suffice.

For belief $q$ in X, the conditional mean is $3(qx+(1-q)z)/4$ with skipped signs represented by zero. The risk before observing signs is $1-9(q^2 I_X+(1-q)^2 I_Z)/16$, where indicators denote the read set. For a row with weights $a,b$ in sixteenths, the predictive probability is $(qa+(1-q)b)/16$ and the new belief is $qa/(qa+(1-q)b)$. Write $T_c V$ for the minimum over read sets of risk plus price $c$ for a second read if taken and the expected continuation $V$. Use infinite price when a second sign is unavailable.

After request 1 the partner and every binding learner use the fixed-price recursion at infinity, 9/32 or 5/32. Spot uses $p$ without membership or $\min(p,9/32)$ with membership. For the hidden lottery, let $c$ be the current uninstalled price, $L$ the installed value and $H$ the value before ordering. Terminal values vanish after request 64. Work backward using

$$
L_t=T_{5/32} L_{t+1},\qquad
H_t=\min\left\{T_c H_{t+1},\ \tfrac12+\tfrac9{10} L_t+\tfrac1{10}T_c L_{t+1}\right\}.
$$

This places commitment outside the speed average and read choice inside. Waiting preserves the original speed distribution. A slow order pays for any current rental and always activates next request. Ordering on request 64 cannot improve either branch. Add both optimized private continuations to first risks and all opening charges. This induction optimizes each script, then each class.

## Why the supremum is a tie

Fix every deterministic contingent policy, including which payment channel to use. The paid spot bill is affine in $p$, with nonnegative slope equal to expected spot uses. There are finitely many histories and actions after replacing predictions by conditional means. The minimum is continuous, nondecreasing and concave. It is enough to optimize below and above a putative crossing, without assuming an opening.

[The two certified prices](seal.py) have identical opening and private actions, including payment choices. The difference between the sealed policy’s bill and each competitor’s bill is affine. If the sealed policy is optimal at both endpoints, it is optimal everywhere between them. Its positive slope $u$ is reconstructed exactly. For binding bill $B$, lower price $l$ and paid spot value $S(l)$, the unique tie in this interval is

$$
p_* = l + \frac{B-S(l)}{u}.
$$

The full-class signs at the endpoints and monotonicity settle everything outside. The paid lottery costs strictly more than binding. Thus all nonnegative prices strictly below the root win against both, and equality fails. This does not require spot to use the same opening outside the bracket.

## Numerical and policy checks

- [problem.py](problem.py) floors risk, continuation and any non-dyadic spot charge separately at scale $2^{240}$. Each step adds at most three units of downward error including a possible lottery average in place of spot rounding. Private comparisons require at least 128 units for ordinary and lottery recursions (two floors per request plus at most one speed floor on any path), and 256 for spot. Pair comparisons allow 512 units including opening charges and averaging. The binding tie has identical cost and weighted continuation states after relabeling.
- The exploratory probe at 3/8 initially stopped at the opening tie check because two differently labeled continuations had equal costs. [seal.py](seal.py) verifies that every reachable nonmember spot action there equals the no-access action by induction. A member at this price uses ordinary rental. Swapping who holds the option therefore reproduces the binding bill before the fee exactly. At 9/32 a spot read has the same transitions and price as rental. The winning allocation replaces one membership and swaps the roles, with identical risks and second-read costs.
- [The seal](seal.json) binds files, first choices, fits and transitions. Hash action bytes by offset 0, 1, −1, then request 2 through 64, then mode N, R, L, HN, HR for controls or S for spot, then released state index. Codes 0, 1, 2 mean X, Z, both. Lottery code $4+3f+s$ places an order with immediate read code $f$ or slow read code $s$. Both branches next enter L. The [receipt correction](AMENDMENT-20261230.md) changed no decisions.
- [forward.py](forward.py) verifies the seal and propagates exact source masses by raw visible records. A lottery branch splits only at the order. Each ledger hash encodes A then B, one line per request, integer masses for orders, rentals, installed reads and spot reads separated by spaces and ending in LF, denominator $10\cdot256\cdot32^{65}$. First error and charges are exact. Later risks are floored at scale $2^{200}$, giving pair error below $126/2^{200}$. Bounds subtract opposite endpoints and round outward.
- [independent.py](independent.py) imports no optimizer or replay code. It builds belief updates from masked sign triples, enumerates pairs of contingent reads on purchase and rounds combined costs upward at scale $2^{160}$. The private error is below 192 units (one full step and at most one second-read price rounding per request plus one lottery average). It uses 384 units for the pair. Its separate forward pass uses total predictive probability at each posterior instead of two source masses. All private action hashes, daily ledger hashes, openings and crossing bounds agree. No winning comparison remains unresolved.
