# From private meter replies to an exact path problem

## Which continuation is being priced?

The order is fixed **before service**. The three local times and last pair suffice to optimize the expected total with a specific accounting of the prefix. They need not determine the raw expected loss still to be realized. Here we distinguish these two statements.

At local time $t$, let $D_t(q)$ be A's expected remaining loss with only free single signs available, where $q$ is its probability of source X. The terminal value is zero. For each read $r$ let $L_r(q)$ be current squared risk under the conditional mean and let $C_r=L_r+\mathbb E_r D_{t+1}$. Then

$$
D_t=\min(C_X,C_Z),\qquad d_t(q)=D_t(q)-C_{XZ}(q)-1/3.
$$

The [likelihoods and fits](../172-synthetic/PROOF.md#read-decisions-and-opportunity-costs) are unchanged by the order. The prediction is $3(qX+(1-q)Z)/4$ with unread signs set to zero. Given the local record, reply evidence concerns independent rival tapes. The source likelihood ratio of a reply is one. The [sealed team rule](../196-synthetic/PROOF.md#source-inference-and-a-reference-cost) uses a depleted-optimal single on every wait and immediately upon refusal. A successful application earns $d_t(q)$, including the changed value of all future single reads. All openings and B's ordinary service are fixed.

Sum the differences in expectation along the actual path. Successive $D$ terms cancel. Thus a full bill equals the common no-grant bill (including fees) minus the sum of expected grant gains, plus switching charges. At a cut through service, crediting gains in the prefix already accounts for the change in expected depleted continuation value. In particular the expected future A bill after the cut equals the mean remaining $D$ at the cut minus future grant gains for learners already opened. Add the fixed opening and depleted baseline for any pair still to start. The first term can vary with the prefix but is independent of which suffix is chosen.

## Computing the edges

Generate three independent local histories in which every application through the third succeeds. Keep the sealed rule throughout. These are potential histories, constructed solely for taking expectations. Interleave their applications according to any fixed word. The first three applications (or all if fewer) give exactly the actual grants, because before exhaustion there has been no denial. Thereafter a denial is free and triggers single-sign service for the rest of that learner's requests. No continuation can introduce another grant. Actual reply histories need not be independent.

Let $p_j(k)$ be the probability of $k$ potential applications through $j$ local turns. It includes mass at three and $p_0(0)=p_1(0)=1$. Define

$$
m_t(g)=\mathbb E[\mathbf 1\{N_{t-1}=g,\ \text{apply at }t\}\,d_t(q_t)]
$$

under the potential law of one pair, with $m_1(g)=0$. This is a joint moment. Replacing it by the product of an application probability and an unconditional mean gain would lose the dependence on the applicant's evidence.

Suppose the focal pair has finished $i$ requests, the others $j,k$. The next edge earns

$$
R(i,j,k)=\sum_{g=0}^2 m_{i+1}(g)\sum_{u+v\le2-g}p_j(u)p_k(v).
$$

For each own potential history the inner sum is precisely the chance of ranking among the first three. Winning now implies every earlier own application was served. This accounts for the information in earlier grants without multiplying by an additional survival probability. It also handles displacement. Moving an application earlier can remove the gain of a later one by changing its rank. The later edge then loses that gain. Subtracting a separate displacement cost here would count the loss twice.

The distributions and joint moments are precomputed functions of local time under the one common rule. Any two prefixes with the same local times and last pair induce identical sequences of these edge values and switch costs for every common suffix. Their expected total difference therefore equals their prefix score difference regardless of suffix. This proves the optimization reduction for the frozen rule, including the denial branches. It would require a new argument if applications used calendar position or if the order could respond to the meter.

## Exhaustive optimization

With local times $x$, last pair $l$ and cost $c$ per change, maximize

$$
V(x,l)=\max_{a:x_a<64}\{R(x_a,x_b,x_d)-c\,\mathbf 1\{a\ne l\}+V(x+e_a,a)\},
$$

where $b,d$ are the other two indices. At $(64,64,64)$ the value is zero. At the origin the first letter is free. [optimize.py](optimize.py) uses a dummy previous letter 1 there. Permutation symmetry gives a best path starting with 1 even after the change-count tie break. Only that first letter avoids a dummy change. Add back $2c$ for the changes already present in full blocks. Every feasible word follows exactly one path. Storing three last-letter values at each of $65^3$ grid points suffices. Keep the largest net saving, then the fewest changes, then the smallest next letter. The seal hashes decision bytes 0, 1, 2 in coordinate order, last pair varying fastest, with zeros at the terminal point.

[certify.py](certify.py) works forward by number of letters with a separate initial state and no dummy charge. It recomputes the rank sums from the local rows. For each last letter it retains the best and second distinct prefix scores. Every extension adds the same edge score to all prefixes at that state, so deeper ranks cannot contribute a new top-two value. Tied predecessors use a bit mask. The three terminal letters have identical top-two values by symmetry.

## Numerical separation and exact ties

All local masses are integers over $U=4096\cdot16^{63}$. The [released downward calculation](../196-synthetic/PROOF.md#accounting-and-numerical-checks) bounds a single gain error by $256/Q$ with $Q=2^{240}$. The depleted recursion rounds each risk and expectation down by less than one unit, with one further rounding for the spot price. At most three grants occur on any path. Integer scores over $10^9 Q U^3$ therefore have error at most $768/Q$ in normalized units for any word. The switching price is exact. The difference between any two scores has error at most $1536/Q$. The [forward gaps](certificate.txt) clear this allowance. The reported total and comparison intervals use the larger inherited $10^8/Q$ allowance to include errors in the no-grant and public bills. Released block controls enter with their own outward endpoints.

Rounding might still conceal differences *within* the winning set. For each $(t,g)$ sum the exact integer numerators of the rival probability coefficients of $m_t(g)$ along a path. Omit components where the application mass is exactly zero. There are at most three occurrences of each local time, so each sum is at most $3U^2$. Pack each component in enough bits to preclude carries. This is an injective encoding. Starting at optimal terminals, recursively visit only their maximizing predecessors. Verify identical packed vectors at every tie and identical switch counts when the tariff is positive. Equal vectors guarantee equal true total gains for the common rule, even with unrounded $m_t(g)$. Summing predecessor multiplicities counts all labeled minimizers. Minimizing changes and then the entire prefix lexicographically recovers both sealed words independently.

## Direct cost check

[direct.py](direct.py) reconstructs the [masked raw signs](../160-synthetic/independent.py) and checks posterior updates and the depleted and rental choices with upward rounding. It tracks each pair's potential mass, surviving mass and refused mass. An application wins with potential mass times the rival rank probability. Subtract this from the surviving mass to send the remainder immediately to the depleted process. Advance the actual histories through all remaining observations, charging squared errors directly. This check uses no grant gains for billing. Each risk ceiling adds less than one unit at scale $375\cdot2^{160}$. Prices are rational. The resulting full interval with 384 units of allowance must lie inside the primary bill interval. Grant counts agree exactly by pair. Their sum equals the expected drop in inventory.

## Counterexample for raw suffix costs

Use the prefixes $1^6 2^5 3^3$ and $2^5 1^6 3^3$, followed in each case by $1^{58}2^{59}3^{61}$. Superscripts count repetitions. Both cuts have local times $(6,5,3)$, last pair 3 and two changes. All opening exchanges precede the cut. B's remaining expected costs agree because each B ignores the meter. The same suffix has the same switch charges and exactly the same expected grants (about 0.626562043227) for both prefixes. Yet the first has **0.000295261439519106 more expected squared error** after the cut. See the [direct check](verification.txt). The error of the difference is below $384/(375\cdot2^{160})$ before display rounding.

Thus a recursion for *raw remaining bills* using just the proposed state would be false. In the transformed recursion this difference belongs to the depleted continuation values already charged to the prefixes. It cannot change the ranking of suffixes. The proof and the example separate the sufficient state for choosing an order from the richer state required to forecast later losses on their actual dates.
