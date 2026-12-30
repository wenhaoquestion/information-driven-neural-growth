# Delayed information and the order decision

[Protocol](PROTOCOL.md) · [Results](README.md) · [Checks](results.txt)

## The experiment revealed by an order

Let $p$ be the posterior probability that X is the source. After a live read of X the conditional mean of Y is $3pX/4$. With Z alone it is $3(1-p)Z/4$, and with both it is $3[pX+(1-p)Z]/4$. These means minimize expected squared loss because the excess for a different prediction is the squared difference from the conditional mean. The prediction cannot affect the law of the next observation. Integrating the independent fair signs gives current risks

$$
R_X=1-9p^2/16,\quad R_Z=1-9(1-p)^2/16,\quad
R_B=1-9[p^2+(1-p)^2]/16.
$$

Write $q$ for the probability that the chosen live sign is the source. A match means this sign equals Y, regardless of the skipped sign. Each column gives probabilities in sixteenths.

| Live sign versus Y | Skipped sign versus Y | Live sign is source | Skipped sign is source |
|---|---|---:|---:|
| Match | Match | 7 | 7 |
| Match | Miss | 7 | 1 |
| Miss | Match | 1 | 7 |
| Miss | Miss | 1 | 1 |

The true source matches Y with probability 7/8. The other sign matches independently with probability 1/2. Absolute sign orientation is a fair coin independent of the source given either event, so optimal costs depend only on match status. Marginalize any skipped entry.

For row weights $(l,r)$ put $w=ql+(1-q)r$. The event has probability $w/16$ and the posterior probability of the live source is $ql/w$. Without an order, combine the two match rows into $(14,8)$ or the two miss rows into $(2,8)$ **before** this update. The decision to buy after an observed event supplies no additional evidence. With an order, update from the full row. Thus the posterior odds of X stay of the form $7^i4^j$ from unit prior odds. A single X match multiplies the odds by 7/4 and a miss by 1/4. Reading Z instead inverts those factors. When both signs are disclosed, agreements leave the odds unchanged. Disagreements multiply by 7 or 1/7.

## Reoptimization

For each arm let $V_n$ denote its minimum future operating cost with $n$ requests left. Set $V_0=0$. When using live sign $s$, take $q=p$ for X and $q=1-p$ for Z. Let $J_s(l,r)$ be $w/16$ times $V_{n-1}$ at the updated probability of **X**, namely $ql/w$ for X and $1-ql/w$ for Z. Write $M$ for match, $D$ for miss and $P_e$ for the probability of event $e$. The unnormalized continuation contributions without and with an audit are

$$
N_M=J_s(14,8),\quad A_M=J_s(7,7)+J_s(7,1)+cP_M,
$$

$$
N_D=J_s(2,8),\quad A_D=J_s(1,7)+J_s(1,1)+cP_D.
$$

For a single live sign the current risk is always $R_s$. Add the following continuation and minimize the result over **both** choices of $s$.

| Policy | Continuation |
|---|---|
| One | $N_M+N_D$ |
| Commit | $\min(N_M+N_D,A_M+A_D)$ |
| Select | $\min(N_M,A_M)+\min(N_D,A_D)$ |

For Live compare the two unaudited singles with the third choice $R_B+A_M+A_D$ at $c=5/32$. The full-disclosure continuation is invariant to which sign is listed first. Use the corresponding arm's value function throughout, so every continuation is optimized. Add the flat access fee once at the root.

All past information about future requests is summarized by the posterior of the fixed source. The independent starts and known horizon make the conditional recursion exact by induction. Absolute sign choices or private randomization could mix actions with identical continuation opportunities but cannot reduce the minimum. The planner chooses fewer reads on an order tie and X on remaining source ties. On the last request a delayed read cannot improve anything, so it is skipped even at zero price.

## Two requests by hand

By symmetry start with X. A match has probability 11/16 and leaves $p=7/11$. A miss has probability 5/16 and leaves $p=1/5$. The final error is $1-(9/16)\max(p,1-p)^2$. If an audit reveals agreement the maximum posterior is 1/2, otherwise it is 7/8. Conditional agreement probabilities from the table are 7/11 on a match and 1/5 on a miss. The two gross reductions in final error are

$$
g_M=\frac9{16}\left[\frac7{11}\left(\frac12\right)^2+
\frac4{11}\left(\frac78\right)^2-\left(\frac7{11}\right)^2\right]
=\frac{567}{30976},
$$

$$
g_D=\frac9{16}\left[\frac15\left(\frac12\right)^2+
\frac45\left(\frac78\right)^2-\left(\frac45\right)^2\right]
=\frac{81}{6400}.
$$

Commit's gross cutoff is their weighted mean $g=1863/112640$. With $[x]_+=\max(x,0)$, the selection saving is

$$
(11/16)[g_M-c]_+ + (5/16)[g_D-c]_+ - [g-c]_+.
$$

Since $g_D<g<g_M$, this is positive exactly on $g_D<c<g_M$. It vanishes at both endpoints. At 1/64 Commit orders, Select orders only on a match and saves $19/20480$. [example.py](example.py) checks the [sealed predictions](two.json) by enumerating both requests under each world. A separate isolated calculation on the public question matched both conditional fractions and the decision.

## Separating delivery from selection

Select can always copy Commit, so its optimized cost cannot be higher. A delayed policy can also skip every audit. Its operating cost is at most One's. That guarantee excludes the access charge.

An advance order reveals both signs before the next request under either delivery rule. At any such belief the best single live input therefore uses the more likely source. Receiving both immediately reduces current risk by

$$
h(p)=\min(R_X,R_Z)-R_B=\frac9{16}\min(p,1-p)^2.
$$

For an advance-order schedule $P$, let $H(P)$ be the expected sum of $h(p)$ over its paid requests. Giving Commit its sign immediately on the same orders can save $H(\mathrm{Commit})$. Conversely, delaying Live's second sign on the same orders and predicting from the better single incurs $H(\mathrm{Live})$. Both comparisons preserve the released histories used for later decisions. Optimality at the two delivery times therefore gives, for equal use and access fees,

$$
H(\mathrm{Commit})\ \le\ B_{\mathrm{Commit}}-B_{\mathrm{Live}}\ \le\ H(\mathrm{Live}),
$$

where $B$ denotes the installed bill. At 5/32, [timing.py](timing.py) integrates this extra statistic on the two existing seals. The lower and upper values are 0.358379590014 and 0.358429761044. The observed gap is 0.358410698378. Its excess over the lower value is the saving from reoptimizing the order schedule once immediate prediction is possible. This supplementary decomposition uses no new tuned policies. A Select order cannot in general be moved earlier this way because its trigger can depend on Y.

## Why each crossing is unique

With a fixed policy map and conditional means the installed bill is affine in the audit price with slope equal to the expected number of purchases. The observation tree is finite. There are finitely many deterministic order and source maps. The optimal bill, their pointwise minimum, is continuous, concave and nondecreasing. At a price of 64 even the largest possible saving from the remaining 63 requests cannot justify an order, since zero predictions on the remaining requests cost at most 63. Thus both delayed policies then cost One plus 1/2. With free use both beat both benchmarks.

At either benchmark tie every optimal delayed policy must purchase with positive probability. A zero-purchase policy costs at least One plus 1/2. If the same benchmark value held at two distinct prices, an optimizer at the higher price would strictly beat it at the lower price, a contradiction. There is exactly one crossing for each comparison.

Each low and high endpoint in [results.txt](results.txt) is independently repriced. The closest endpoint to a tie still misses by more than $10^{-10}$. The two endpoints of each bracket have identical optimal decision bytes. That common affine policy line is minimal throughout, since its difference from every competitor is affine and nonpositive at both ends. With $L$ the low price, $B(L)$ its installed bill, $N$ its expected audit count and $b$ the benchmark, the tie occurs at $L+(b-B(L))/N$. This interpolation is justified by the policies themselves. The displayed decimals are rounded.

## Implementation and error bounds

- [locate.py](locate.py) bisects in floating point to propose neighboring multiples of $10^{-8}$. [plan.py](plan.py) reoptimizes at every proposed endpoint with integers. The locator does not decide a sign or a tie.
- For scale $U=10^8\,2^{384}$ all tested prices are integral in scaled units. After combining exact risk and probability-weighted continuations, floor once. With $n$ requests left, the true scaled value lies in $[v,v+n)$ for lower endpoint $v$. The claim follows by induction since averaging preserves the previous bound, minimization preserves it and one floor loses less than one unit. For conditional comparisons before flooring, multiply the preceding width by the integer mass of that event. Overlap stops the calculation, except for the analytic source symmetry at equal odds and the exact terminal audit comparison. At the root the checked intervals for each endpoint and benchmark are disjoint.
- Reflect states with X probability below 1/2 by exchanging source names. The [seal](seal.json) binds model coefficients, successor indices, layer sizes and source files. There are 131,104 time and belief pairs after reflection. Each table is hashed as chronological bytes in state-index order. Codes 0–3 take X and 4–7 take Z. The two low bits order on match and miss respectively. Code 8 reads both live. The prediction uses only live terms from the common coefficient vector $(3a,3b)/(4a+4b)$ at odds $a/b$. Commit allows only masks zero and three.
- [replay.py](replay.py) propagates both unreflected worlds separately. Each raw triple has weight 7/32 or 1/32 conditional on the world. The live sign mask is fixed before Y, and the audit decision controls only the subsequent disclosure. The program obtains each odds increment by grouping the actually visible tuples. It checks mass conservation and posterior calibration, computes residuals from the live mask and accumulates integer purchase counts in units of $32^{-64}$. Linearity of expectation gives the paired contrast on the common deployment even when histories differ.
- Each world-specific weighted error contribution is rounded down at scale $2^{256}$. The checked number of visited states divided by this scale is less than $10^{-60}$ per conditional bill. Forward and backward bills agree to that tolerance. The same scale bounds the supplementary statistic. Each interpolation divisor exceeds one. Decimal output is checked under perturbations of $10^{-59}$. The two benchmark bills also match the released rounding within $10^{-12}$.

The [protocol](PROTOCOL.md) was pushed at `40a655d36288380140478fce51633a9bc91b6efb`, the short seal at `d22d3bc0e3c4c4dfc183887d8a03318e8e07b73b` and the 64-request seal at `f8951e29f47067ebd771af5f12e6a2df109b8d58` before their respective replays.

## Relation to previous work

Melville, Saar-Tsechansky, Provost and Mooney, [§2 and Algorithm 1](https://www.prem-melville.com/publications/afa-icdm-05.pdf#page=2), already acquire missing features of labeled examples based on estimated benefit per unit cost. Rahbar, Ye, Chen and Chehreghani, [§4.1 and Algorithm 2](https://ijcai.org/proceedings/2023/0463.pdf#page=3), plan feature queries before classification and update the posterior after seeing the label. Here the target is the finite price range in which **ordering after the label** changes the purchase decision even though delivery occurs at the same time. The thresholds are specific to the persistent source, audit law, horizon and costs.
