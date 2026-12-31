# Joint decisions and the first-request bound

[Protocol](PROTOCOL.md) · [Results](results.txt) · [Additional checks](checks.txt)

## Why the two beliefs suffice

At the beginning of a request, condition on the delivered joint history and any shared randomization. The persistent sources are initially independent. Given a history, orders and read sets are fixed before the new signs arrive. The likelihood of the two delivered observations factors into the two local likelihoods. Bayes' rule therefore preserves the product of the two posterior distributions. Combining histories with the **same pair of beliefs** also preserves that product. Allocation may correlate the histories themselves.

For a learner let $q$ denote the probability that X is the source and $d_X,d_Z$ the live indicators. Current signs carry no source information before the outcome. The other learner's signs cannot help the fit. The flip multiplier has mean $3/4$ and the omitted sign has mean zero. Under squared loss the optimal fit and pre-read risk are

$$
\hat y=\tfrac34(qd_X X+(1-q)d_Z Z),\qquad
\ell=1-\tfrac9{16}(q^2d_X+(1-q)^2d_Z).
$$

This uses independence of the two fair signs and the fact that predictions do not change feedback. For each row below the conditional likelihoods in the two worlds are $l/16,s/16$. Its probability is $(ql+(1-q)s)/16$ and the new belief is $ql/(ql+(1-q)s)$. The sign orientations within a row have identical likelihood ratios.

| Read | Event | $l$ | $s$ |
|---|---|---:|---:|
| X | match Y | 14 | 8 |
| X | miss Y | 2 | 8 |
| Z | match Y | 8 | 14 |
| Z | miss Y | 8 | 2 |
| Both | agree | 8 | 8 |
| Both | differ, X matches | 7 | 1 |
| Both | differ, Z matches | 1 | 7 |

## Separate values and fixed dates

Use $t=0,\ldots,63$ for completed requests. Write $S(V)$ for the better single read including its loss and expected next value. Let $T_p(V)$ also allow the pair at use price $p$. With zero terminal values define

$$
\begin{aligned}
N_t &= S(N_{t+1}), & L_t &= T_{5/32}(L_{t+1}),\\
R_t &= T_{9/32}(R_{t+1}), & A_t &= \min\{1/2+L_t,S(A_{t+1})\}.
\end{aligned}
$$

These values apply respectively to never buying without membership, an active port, rental without purchase before adding entry, and a nonmember with a conditional order option. The minimum of $1/2+L_t-R_t$ exceeds 0.136660201814 over all 262,144 single decision nodes. Thus a member facing no competition strictly prefers a feasible rental-only continuation to buying now. This holds at every future node and excludes all optimal purchases in that setting.

When the legal action set is a product for all remaining dates, additive costs and the factored transition imply an additive optimum. Induct from zero terminal cost. For any joint action the next expected sum is the sum of its marginal expectations. Minimizing over a product then gives the sum of minima, even with the whole joint past available. This argument also works with local date commitments included in each state. It applies after the limit expires, after either purchase and from the start with at most one member.

For each **binding finite date**, move it to request one. Pay the same fee, copy the old reads until that date and follow the original rule thereafter. An installed second read can replace any earlier rental at lower cost and frees that capacity. Simulate the original joint choices from the same delivered observations, including any unused entitlement. This transformation works on either coordinate without hurting the other. Drop any membership attached to a port installed at the start. All remaining fixed commitments are immediate or never. There is no unaccounted future order after the split. A pre-service lottery averages its component bills and cannot beat their minimum.

## Joint optimization

Write $e=1/16$ and, at the starting belief 9/16, set $m=e+R_0$, $f=\min(N_0,1/2+L_0)$ and $a=A_0$. The single bills satisfy $m<a<f<N_0$. In particular the best fixed nonmember buys on request one. With zero memberships the class totals are $2f,2a$. With one membership they are $m+f,m+a$. Interchanging A and B preserves total cost.

With two memberships, start with neither port installed. For each $h$ and each class let $J_t(i,j)$ be its continuation excluding the two sunk entry fees. The terminal boundary is $J_h(i,j)=R_h(i)+R_h(j)$ for the respective beliefs. At $t<h$ evaluate all eight read pairs from X, Z, both, omitting only simultaneous rentals. With local read costs $c_i(u)$ including risk and rental charge, and local transitions $P_i^u$, the best wait costs

$$
\min_{u,v}\left[c_i(u)+c_j(v)+
\sum_{k,l}P_i^u(k)P_j^v(l)J_{t+1}(k,l)\right].
$$

The fixed two-member plan after the date reduction always waits. The adaptive plan also considers $1/2+L_t(i)+R_t(j)$ and $1/2+R_t(i)+L_t(j)$. These include immediate read decisions. A double order is strictly dominated by either single order followed by independent rental on the other side. Add $2e$ at the root and minimize over enrollment counts. Each window is solved separately.

Even under **compulsory** double enrollment, the fixed solution above beats the finite-date alternatives. After moving finite dates to the start but retaining the entry charges, the alternatives cost $m+e+f$ or $2(e+f)$. [checks.py](checks.py) compares both with every fixed two-member bill.

## A short certificate for the first gain

At $h=0$ both classes attain $2m$. At $h=1$ an enrolled learner who cannot rent on request one and waits must start with X or Z. Its optimized bill including entry and future rental is

$$
d=e+S(R_1)=\min(30.465343570018,\ 30.537992149993)
$$

to displayed precision. Ordering now as a member would cost $e+f>d$. With two memberships at least one learner cannot rent on request one. That learner costs at least $d$ and the other at least $m$. These bounds apply conditionally on the initial allocation and hence under randomization. They are attained together by giving the first rental to one learner and X to the other, with unrestricted continuation.

Thus $m<a<f<d$. Two members cost at least $m+d$ for every $1\le h\le8$ because additional constrained requests only remove feasible policies. One member attains $m+f$ or $m+a$ for the entire range, since it never competes. Zero members cost more. This proves the strict gain $f-a$ at every positive tested window without assuming monotonicity of the difference of optimal bills. The independent joint optimizations give the same answer.

## What changes inside the losing two-member comparison

[checks.py](checks.py) follows the common actions up to the first differing decision, summing probabilities as exact fractions. For $h\le7$ there is no reachable difference under the frozen tie rules. Thus the fixed two-member policy itself attains the adaptive two-member value. Differences at unreachable nodes do not imply a saving.

For $h=8$ the first difference occurs only before request five, with both posterior odds equal to $63/64$. One possible path has A rent on request one, observe disagreement favoring X, then read X alone with miss, match, miss. B reads X alone with match, match, miss, then rents on request four and sees agreement. All histories reaching this decision together have probability $790321/1073741824$. The fixed rule rents for A and reads Z for B. The adaptive rule installs A and lets B rent. Symmetry permits exchanging their roles at equal beliefs.

The fixed continuation from that state exceeds the order continuation by about 0.001044334414. Multiplying by its exact probability explains the whole conditional comparison, 0.000000768675859 to displayed precision. The conditional comparison holds both enrollments fixed. It does not determine the optimal enrollment pair.

## Sealing, replay and numerical bounds

[plan.py](plan.py) represents posterior odds by $(9/7)7^i4^j$. Each transition adds integer exponents from the table, with agreement retaining the node. The ordered graph includes every belief reachable under any read sequence. The joint tables include the full Cartesian product at each constrained depth, a superset of feasible histories.

The [seal](seal.json) binds the protocol, solver, graph, live fit triples $(3u,3v,4(u+v))$ for posterior weights $u,v$, starting choices and policy bytes. The four single maps are Never, Active, Rent and Conditional. Codes 0, 1 and 2 mean X, Z and both. Adding 4 orders before reading. Joint codes $3x+z$ through 7 give the two read sets. Codes 8 and 9 order for A and B respectively and directly invoke the Active and Rent maps. The digest order is request then node, with B varying fastest. The enrollment count picks the starting pair as above, assigning A the single membership.

With $Q=2^{240}$, each local risk and each expected continuation is floored separately. Every charge is exact. A single step adds less than two units of downward error, a joint step less than three. A sum of two separate values has error below four units per remaining request. Expectations and minima preserve a uniform bound, so all candidate bills at positive horizons lie in intervals of width at most $256/Q$. The planner stops on overlapping decision intervals except exact swaps at identical beliefs, justified by exchange symmetry. Strict root comparisons and the member premium clear this bound. No small rounded difference certifies equality.

[replay.py](replay.py) verifies the seal before scoring. It enumerates the eight sign triples for each learner, masks unread inputs and groups the observations by their raw likelihoods, 7 or 1 out of 32 per world. The joint replay uses four world weights starting at $(81,63,63,49)32^{128}$ over $256\cdot32^{128}$. Before the split it checks conditional odds, world mass, exact capacity and activation at each step. It keeps any installed learner active when processing later constrained requests. At the cut it sums out the other learner and checks each marginal tail separately against the boundary cost. The per-date digest binds order, rental and installed-read numerators in learner order for the four solo and eighteen two-member replays. The zero- and one-member pairs reuse the separate ledgers by additivity.

Residuals use live inputs only. The replay floors conditional expected risk at scale $2^{232}$, giving total error below $128/2^{232}$. All unformatted bills agree with their backward values within $10^{-65}$. [checks.py](checks.py) also expands all nine unconstrained read pairs under raw transition weights at every cut from 0 through 8. Across Rent/Rent and Active/Rent it checks 211,122 product minima against the sums of the corresponding local values within $4/2^{232}$. The check uses the separately computed next-step continuations. The induction above explains why this one-step identity suffices.
