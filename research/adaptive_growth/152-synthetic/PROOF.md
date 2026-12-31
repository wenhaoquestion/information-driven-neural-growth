# Optimality and reconstruction

## Sufficient information and openings

Conditional on the common index, the two learners' observations are independent. Prior odds of X are 9/7. Multiply them by the likelihood ratio for each delivered record and, once only, by the likelihood ratio for the incoming symbol. The outgoing bit is determined by the local record. Conditional weights in sixteenths are

| Read | Event | X world | Z world |
|---|---|---:|---:|
| X | match, miss | 14, 2 | 8, 8 |
| Z | match, miss | 8, 8 | 14, 2 |
| Both | agreement, X wins, Z wins | 8, 7, 1 | 8, 1, 7 |

A win requires disagreement and an outcome matching the named sign. Within each likelihood class, the distribution of the detailed record is identical under either index. A map splitting a class therefore simulates a mixture of deterministic class tables. Draw the binary outputs independently by class in advance with their class-specific probabilities. Revealing that table to the receiver can only improve its minimum. At least one deterministic table then does as well as the original map. The sender's own cost is unchanged because its record is retained, the incoming bit is simultaneous, and thereafter no resource constraint or communication connects the learners. Apply this in both directions. Separate optimization after the exchange follows from additive costs even when posterior beliefs are correlated. See also the [released proof](../128-synthetic/PROOF.md).

Up to complement this leaves the constant or match for one sign, the constant or one of the three singleton events for both. A paid constant still incurs its fee. Fixing all policy randomness before service expresses any lottery as an average of deterministic bills, including correlated choices of dates or messages. Taking the included read can only help because it can be ignored.

Move a binding finite purchase to request 1. The learner can simulate the later policy, omit its membership and replace earlier rentals by cheaper installed uses. This weakly frees first-request capacity. Thus immediate or never is exhaustive for the binding partner. By relabeling let A hold the discretionary right and search both message directions and all role allocations.

- For immediate service there are 28 scripts per learner. Each of the six single-sign openings (two possible signs across three access states) has three signaling choices including silence. Each of two double-sign openings has five. Excluding two simultaneous rentals gives $28^2-5^2=759$ pairs.
- With lag A begins uninstalled with or without membership. It has 17 scripts, five renting. Independently, it can **order on request 1** or retain discretion. B still has 28 scripts. This gives $2(17\cdot28-5^2)=902$ pairs. On a first order A pays 1/2, keeps first-request access and uses the installed continuation from request 2. Ordering and renting on request 1 pays both charges.

This is a fresh search, including the exchanged orientation with discretion for the renter. The fixed and full controls use the [released envelopes](../140-synthetic/baseline.py). The two-date control regenerates the [joint search](../140-synthetic/dates.py) and its original seal.

## Bellman equations

Let $q$ denote the current probability of source X and set skipped signs to zero. Observing current signs alone leaves $q$ unchanged. The conditional mean is $3(qx+(1-q)z)/4$. For read set $r$ the risk before seeing the signs is

$$
e_r(q)=1-\tfrac9{16}(q^2 I_{X\in r}+(1-q)^2 I_{Z\in r}).
$$

Write $T_c V$ for the minimum over reads of this risk plus $c$ for a second sign if used, plus the expected next value $V$ after observing the record and outcome. Infinite price forbids a second sign. For a row with weights $a,b$ the event probability is $(qa+(1-q)b)/16$ and the next belief is $qa/(qa+(1-q)b)$. Thus this operator optimizes the current observation experiment and fit. Memory of earlier signs carries no further predictive information given the posterior.

After request 1 there is no shared rental limit. Let $c$ be 9/32 for a member and infinity otherwise. With all values zero after request 64, define installed value $L$, immediate discretion $I$ and delayed discretion $D$ at each request $t$ by

$$
\begin{aligned}
L_t &= T_{5/32} L_{t+1},\\
I_t &= \min\{T_c I_{t+1},\ 1/2+L_t\},\\
D_t &= \min\{T_c D_{t+1},\ 1/2+T_c L_{t+1}\}.
\end{aligned}
$$

With a pending order the current price stays $c$. The next period is installed whatever the intervening outcome. This accounts for the information from a rental on the order request. At request 64 ordering costs exactly 1/2 more than waiting, including for members. At request 63 even a free installed port for the last request has no value. The maximum last-request error reduction from a second read is $9/64<5/32$. The [diagnostic](example.py) verifies the last opportunity by raw enumeration.

Backward induction proves optimality conditional on a script. Every action precedes current signs. Add both first risks and charges and average private values over the first records and received messages. Minimizing this sum gives the pre-fee optimum. The upfront fee is constant within a discretionary class.

## Exact ties and separation

The delayed minimum has two reduced openings with A designated. They put A in either the nonmember or renter role. For each posterior after the exchange, [policy.py](policy.py) follows every successor under the never-buying policy and requires equality of **actions** with the corresponding delayed column, recursively through request 64. Hence the same histories, predictions and charges occur on every path as under fixed timing. The other openings have a strictly higher lower bound. Similarly, the unrestricted immediate renter follows exactly its never-buying policy by the released branch check. The chosen immediate nonmember has the same private policy under designated and full discretion. These two exact equalities do not depend on numerical rounding. Bit complements and relabeling both the learner and the designation also tie.

## Checks and precision

- The [seal](seal.json) binds inputs, both released seals for transitions, fits and controls, the new recursion, first orders and scripts. For each posterior offset, hash the action bytes by increasing request from 2 to 64, then installed, immediate nonmember, delayed nonmember, delayed member, then [released state order](../128-synthetic/continuation.py). Codes 0, 1 and 2 mean X, Z and both. Adding 4 orders before that read. Immediate membership uses the sealed released column.
- Lower values floor risk and the continuation expectation separately at scale $2^{240}$. At most 126 units are lost in 63 steps of probability averaging and minimization. Immediate purchase adds an exact fee to the installed value. A delayed purchase has the same per-step bound as waiting. The algorithm requires at least 128 units between competing private values. At most 253 units cover a pair with one extra opening floor, with 260 reserved. The independently computed strict gaps and exact policy identities resolve all winning comparisons.
- [forward.py](forward.py) verifies all seals and propagates separate masses under both worlds by raw visible records. Each day it checks posterior calibration, total mass, activation and second-read eligibility. The exact counts over $256\cdot32^{65}$ use the [released daily digest convention](../128-synthetic/PROOF.md). Error after request 1 is floored at scale $2^{232}$, with less than 126 units of uncertainty per pair. Charges are rational. All interval endpoints round outward. The first replay stopped because a lookup by the word “fixed” also matched direction rows in the released file. Restricting that lookup to numeric bill rows left every seal unchanged. All reference ledgers then matched.
- [verify_raw.py](verify_raw.py) uses the released raw observation and state routines separately from the new optimization code. It enumerates all combinations of order and read, rounds each complete step upward once at scale $2^{176}$ and prices the first records directly for every script. It verifies all four new action columns on each grid. A private upper value is within 63 units and a pair within 126. The separate history check propagates exact posterior odds and mass up to first disagreement and also along the entire delayed path. It verifies each of the 208 marginal and shared probabilities, both actions and both signed margin intervals. The two-date policy is also checked by the [released savings calculation](../140-synthetic/check.py).
