# Why a calculation with independent applications works

## The full policy class

Take the [frozen law and timing](PROTOCOL.md). Fix all randomization of the strategies in advance. Averaging over such choices cannot beat the best fixed choice. Meter priorities remain fresh, uniform and hidden. No symmetry of the strategies is required.

Give each pair three rights for itself, keeping all fees. To simulate the shared service for one focal pair, fix independent random tapes for the other two pairs and the meter. A can internally simulate their responses to its own applications, granting itself a real double read only on simulated success. The simulated refusals use the same fallback as in shared service. The simulator needs only A's legal history. B sees no reply and does not interact with the meter. On the first request every applicant succeeds because there are at most three. Thus the opening cap and the two messages can be respected too. Average over the independent tapes. The optimized isolated bill lower bounds this pair's contribution, even if actual replies become correlated across pairs. Sum these three bounds.

The [released opening search](../172-synthetic/PROOF.md#state-and-feasible-policies) applies in isolation. It also suffices to optimize over reduced openings in the shared problem.

* Moving a binding installation to the start preserves the purchase price, can only lower use prices and relaxes the opening cap. Drop superfluous membership. In isolation a member can always replace a spot use by a cheaper rental. In shared service the lower bound for a member already allows this improvement.
* First records in the same likelihood class have source-independent relative probabilities. Each binary map induces a random bit conditional on class. Sample its table of class outputs in advance. Give the receiver the table, which it may ignore. To replicate even the sender's later behavior, sample the sender's within-class details conditional on its table entry, keeping the same class. This private simulation uses independent coins and preserves the joint record and bit law when averaged over tables. Neither sender sees the incoming bit before sending. Hence an optimal deterministic choice of tables suffices, including for A's later effects on the pool. Bit complements are equivalent.
* There are 566 legal pairs of reduced scripts with positive stock. Both simultaneous bit directions, either direction alone and silence are included, as are paid constants. The [one-pair controls](../172-synthetic/results.txt) optimize both learners' reads and fits. The binding search has 759 openings and an exact role tie. At zero rights the same two scripts tie. At three rights the unique reduced winner is `NXM` with `RBZ`. The second-best opening costs over 0.01038396 more for **one** pair. Even allowing all three pairs their isolated continuation optima, changing any reduced opening costs at least 0.006704555026665 more than the feasible team total. See [bounds.txt](bounds.txt).

Consequently the chosen opening suffices for the unrestricted optimum. B's later actions affect only its own loss and rentals. Optimize B separately. A is a nonmember, so when the meter refuses, only the two free signs remain.

## Source inference and a reference cost

Let $q$ be the private probability of source X. Predict $3(qX+(1-q)Z)/4$ with any unseen sign replaced by zero. This is the conditional mean and fits do not affect subsequent observations. Expected squared loss $L_r(q)$ is one minus $9/16$ times the sum of the squared probabilities of the observed sources. Update by the [likelihood ratios](../172-synthetic/PROOF.md#read-decisions-and-opportunity-costs) of one's own observation and any incoming bit. Conditional on one's own record and request times, meter evidence concerns independent rival tapes and priority. Its likelihood is the same under either own source. In particular, learning about available stock leaves $q$ unchanged.

For A, define the optimal depleted cost from $t$ through 64 by

$$
D_{65}=0,\qquad C_r=L_r+\mathbb E_r D_{t+1},\qquad D_t=\min(C_X,C_Z).
$$

The net saving for a grant at this state is $d=D_t-C_{XZ}-1/3$. The cheaper single has saving zero. The other single has saving $-|C_X-C_Z|$. Summing these differences in expectation cancels the successive $D$ terms, allowing for the evidence actually seen on each branch. The reference bill with no grants is the binding bill plus three option fees. Every refusal in the sealed policies uses the depleted optimum immediately and thereafter. Thus their only changes to the reference bill are the savings of the **granted** reads.

## Which requests win

Generate a potential stream for each pair using its own observations with every application granted, stopping applications at three. Sort the events by time, breaking ties by the corresponding priority order. The first three events (or all if fewer) are exactly the grants. Until exhaustion every applicant has seen only success. At the exhausting step applications precede replies. After this step no action can change the winners. A refusal certifies an empty bank. Potential streams are independent before sorting. Actual grant histories are dependent.

Fix the two rival streams in distribution. For a focal potential application at time $t$ after $g$ earlier applications, write $k=3-g$. Let $i$ be the total number of rival applications strictly earlier and $c$ the number now. Conditional on those streams the success probability is

$$
\min(1,\max(0,k-i)/(c+1)).
$$

Write $w(t,g)$ for its average. This is unconditional on earlier successes. To get the chance of a grant given one's private history before denial, divide by $w(u,g-1)$ for the last grant time $u$, or by one if there is none. Indeed winning now implies all earlier own events won, so the grant events are nested along a fixed potential path. Later private observations on this path supply no further evidence about rivals.

For example X first matches, B sends zero, and X then misses. The odds are $(9/7)(7/4)(15/9)(1/4)=15/16$. The policy asks at time 3. Agreement of the two signs leaves the odds unchanged, so it can ask again at 4 and 5. The three successive conditional probabilities of a grant are 1, 0.930617 and 0.771148. The last divides by 0.930617 (before rounding). [bounds.py](bounds.py) checks reachability and [audit.py](audit.py) computes the probabilities.

## Reoptimizing against two streams

Insert the focal applications into the rival sequence in chronological order. On each success the displaced event, if any, is the $k$-th rival event. Earlier focal events remain served. On failure nothing changes. Define $h(t,g)$ to be the expected saving lost to that displacement, zero if there is no displacement.

* A rival event at rank $k$ strictly after $t$ is always displaced upon this insertion. Sum its unconditional weighted value over later times.
* If the rank falls among today's $c$ rivals, the event at that rank has their mean value in expectation. The focal insertion slot is uniform independently of rival order, so multiply by $(k-i)/(c+1)$.
* If the rank is earlier or absent, add nothing.

These are the computations in [design.py](design.py), using only rival counts and weighted gains by time. Each insertion adds $w(t,g)d-h(t,g)$ in expectation. In the potential process, maximize the sum of these terms by backward induction. With $g<3$, waiting for free on the depleted single gives its expected next value at $g$. Asking gives the insertion term plus the expected next value under a double read at $g+1$. Terminal values and values at $g=3$ are zero. No additional success factor multiplies future terms. Their rank probabilities already include the earlier successes.

The initial rule uses the isolated three-right application decisions at the remaining own count, with the depleted single on waits. Update each pair against the current other two, keeping the incumbent unless the improvement clears numerical error. The [seal](policy.json) records three changes to the same new rule followed by an unchanged sweep. This equality was obtained allowing different policies. The seal hashes contiguous application bytes by offset 0 then −1, time 2 through 64, count 0 through 2 and released lattice index. Opening, fits, fallback and B's continuation are fixed by the hashed design and control.

[bounds.py](bounds.py) also allows both singles on every wait and arbitrary private memory. A suboptimal single incurs its penalty only on paths still live. On a fixed potential path all $g$ past applications must have succeeded if $i+g\le3$. So multiplying its penalty by $\Pr(i+g\le3)$ undercharges it. This quantity is the third entry returned by `rivals`. It lower bounds the probability that no previous attempt failed. After a refusal optimal depleted service suffices. The resulting upper bound on attainable saving uses only $t,g,q$ for each action and transition, so even a policy using the full record cannot exceed the backward maximum. Subtract the incumbent's actual marginal saving. Symmetry of the final rules and the opening gap extend the bound to any one pair changing its entire plan. A joint change by multiple pairs is outside this argument.

## Accounting and numerical checks

[score.py](score.py) combines three distributions of counts and current applications. Positive inventory at entry implies actual and potential histories still coincide. Uniform priority gives each applicant the same chance conditional on this triple. The last potential application losing is equivalent to at least one refusal in that stream. Subtract refusals at positive entry inventory to count those at zero. The final balance is three minus the potential count, clipped below at zero.

[audit.py](audit.py) rebuilds the masked raw sign law with the [independent kernel](../160-synthetic/independent.py), checks the legal continuations by upward rounding and enumerates all six orders. It keeps potential mass, actual mass without a refusal and mass already refused. On application the served mass is potential mass times $w$ by nesting. The excess live mass enters the depleted process before the current signs. Propagate all three with predictive probabilities and check the posterior on every nonterminal edge. Charge risks and actual payments directly, independently of the displacement formula and depleted cost differences.

Both calculations hash the exact daily sequence of four expectations (multiple applicants at positive stock, oversubscription at positive stock, refusals there, grants), in time order from 2 to 64. The exit hash uses probabilities of 0 through 3 rights remaining. Encode reduced fractions, integers when possible, separated by single spaces without a trailing newline.

The main scale is $Q=2^{240}$. The [control error](../172-synthetic/PROOF.md#error-bounds-and-replication) is at most $512/Q$ per isolated pair. In units of $1/Q$, a depleted path loses at most two units per step to flooring. Each gain or wait penalty therefore has error below 256, including the spot price. Success and priority masses are exact. Displacing at most one gain adds at most another 256 units of error per step. In the design recursion rounding a probability before multiplication adds at most 65 units since a remaining loss is at most 64 plus a spot price. Rounding products and expectations adds fewer than ten more. Maxima and expectations preserve uniform error. Even allowing 1,000 units per step for 63 steps, three pairs, both sides of a comparison and the control errors gives less than $10^8/Q$ in total. That allowance also protects the opening gap and the unilateral bound. The direct audit ceilings use $S=375\cdot2^{160}$ with exact prices, at most 384 units of $1/S$ across all six learners. The entire resulting bill interval must fit inside the primary interval. Endpoints round outward. Other displays are approximate.
