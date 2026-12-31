# Bounds and replay for fixed turns

## Opening choices

Preselect any random tapes for the strategies. The average cannot beat the best deterministic choice. Give each pair three private rights for itself. It can simulate the common meter by drawing rival records independently and using its own applications to advance their simulations. The simulation sees no hidden local evidence. B receives no meter feedback. Thus even if its own first application would be denied, A can reproduce its fallback while B follows the prescribed opening. If the two opening reads could both require the same rental slot, their combination was infeasible in the original service as well.

There is a subtlety here absent from simultaneous service. A later pair may already face zero stock on its first request. Conditional on a fixed simulation of the rivals up to that request, its opening either has a known refusal or can receive a grant. This condition is independent of its source and records. A refusal can be simulated by a legal opening that does not ask. For a successful opening application the double read displaces B's rental opportunity just as in isolation. The [opening reductions](../184-synthetic/PROOF.md#public-comparison-and-opening-search) for private sequential service apply.

The three isolated optima sum to 181.309622766955. With positive initial inventory the [566 reduced openings](../172-synthetic/PROOF.md#state-and-feasible-policies) have a unique winner, NXM with RBZ, and the gap exceeds 0.01038396. The two letters after each membership code give the read and message. A stays unenrolled, reads X and reports a match. B enrolls, rents both signs and reports disagreement won by Z. Neither installs. B's later reads optimize its own ordinary rental service. Moving a binding installation to the start can only help. A member never needs to spend a right in isolation because a rental buys the same evidence for less. Splitting a likelihood class can be simulated with presampled tables and private within-class details as in the [team proof](../196-synthetic/PROOF.md#the-full-policy-class).

For a policy without an opening query, membership, messages and first reads cannot depend on the rival tapes. A different reduced script incurs the full gap. An opening query by A precludes the winning B rental, even on the denied branch, since B cannot see the reply. If a grant were impossible with probability one, simply remove that query. Thus these alternatives cannot improve on the bills in [limits.txt](limits.txt). The role exchange in the depleted and binding controls ties exactly. It is covered by the positive-stock gap in the private three-right relaxation.

## Local costs and order

Let $q$ be the private probability of X as source. The optimal fit is $3(qX+(1-q)Z)/4$, replacing unread signs by zero. Conditional on the local record, success or denial concerns the independent rival streams and supplies no further source evidence. Use the [released likelihood ratios](../172-synthetic/PROOF.md#read-decisions-and-opportunity-costs) on each local observation and incoming bit. Pausing between turns changes neither this update nor the available records.

Let $D_t$ be the optimal cost of A's remaining requests using only single signs, with $D_{65}=0$. At a given state let $C_r$ be immediate squared risk plus expected $D_{t+1}$ after read $r$. Then $D_t=\min(C_X,C_Z)$. A grant earns

$$
d=D_t-C_{XZ}-1/3.
$$

An inferior single costs $|C_X-C_Z|$ relative to the depleted choice. Summing these differences cancels the expected continuation terms along actual paths. The base is three depleted bills including fees. On a denial A uses its optimal depleted single immediately and continues with no further applications.

Generate independent potential histories in which each request for a right succeeds up to three per pair. In schedule order, the first three applications are precisely the actual grants, or all if fewer. This holds up to exhaustion by induction. After exhaustion, no history can change the winners. Only the potential histories factor. The actual replies are dependent.

For a focal potential application after $g$ previous ones, let $w(t,g)$ be the probability that the **other** streams made at most $2-g$ applications before this slot. Compute it by convolving their counts at their respective local times. On a fixed focal history, winning now implies winning all earlier attempts. Given previous successes, the probability of success now is $w(t,g)/w(u,g-1)$ for last grant time $u$, using denominator one before the first attempt. This accounts for private information without telling any learner the balance.

[replay.py](replay.py) weights each potential application's net gain and grant count by $w$. The unchanged rule gives identical final inventory at every turn length because reordering leaves all potential counts fixed. For unit turns, the three exchangeable streams give the same aggregate expected bill as uniform priority. The individual grant counts need not agree.

## Allowing different policies

Remove one pair. Insert its potential applications in order. If a new application wins, it displaces the rival event of rank $3-g$ if that event exists later. If that event occurred earlier, the new application cannot win. [positions.py](positions.py) scans backward, keeping the expected value $h$ of that later event. When a rival applies after $k$ earlier own applications, the remaining rival must have count $2-g-k$ for this event to occupy the required rank.

The focal application contributes $wd-h$ relative to no focal applications. Use this term plus its potential double-read continuation with count $g+1$, versus the depleted single and continuation at $g$. Future terms already include their own probabilities of success. The factor six in the code converts both coefficients to the existing optimizer's denominator. There is no lottery. [bills.py](bills.py) independently removes each stream and checks the resulting change in the total against this sum.

Starting with the previous team policy, visit positions in order up to three times, stopping at an unchanged sweep. Retain the incumbent unless the change exceeds the rounding allowance. Each length reached an unchanged sweep. The [seal](rules.json) hashes the decisions in the [prior byte order](../196-synthetic/PROOF.md#reoptimizing-against-two-streams) and records each changed position. The first development invocation stopped before optimization because the fraction alias was missing. The import was corrected before sealing.

To bound a change by any one pair, allow either single at every wait. Charge the inferior single its excess times $w$. This undercharges it because every path that would win a new application has survived all earlier ones. This relaxation depends only on local time, posterior and count. The [backward maximum](../196-synthetic/bounds.py) bounds even plans with arbitrary private memory. Once refused or after three grants, depleted continuation suffices. Subtract the incumbent's marginal value, maximize over the three possible positions and add the error allowance. This test keeps the other two policies fixed. It cannot exclude a joint improvement.

## Independent checks and precision

[audit.py](audit.py) derives the pair index from each of 192 slots, enumerates the [raw signs and outcomes](../160-synthetic/independent.py), checks posterior transitions, and propagates potential, surviving and refused masses. At an application the potential mass times the chance of winning gives actual served mass by nesting. The leftover surviving mass joins the depleted process before seeing current signs. Direct risks and charges include the opening, two bits, membership, all rentals, three option fees and one payment per grant. Exact grant counts by position and the complete final inventory law must match. Total grants must equal the expected balance drop.

The primary scale is $Q=2^{240}$. The [prior error budget](../196-synthetic/PROOF.md#accounting-and-numerical-checks) of $10^8/Q$ covers comparisons. A control costs at most 512 rounding units per pair. Each grant or single penalty has error below 256 units, displacement involves at most one rival gain, and 1,000 units per step covers products, continuation rounding and subtraction. Maxima and expectations preserve uniform bounds. No recursive error accumulates across sweeps because each incumbent is evaluated anew. The raw check rounds upward at $375\cdot2^{160}$ with exact charges. At most 384 units cover all risks and the resulting interval must be inside each printed bill interval. The ordinary rental subtotal used only to display nine-digit losses in the first calculation is rounded to twelve places. The audit reprices it directly. Intervals round outward. Other numbers are approximate.
