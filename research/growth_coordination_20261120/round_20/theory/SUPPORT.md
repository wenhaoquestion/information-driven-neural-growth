# When one working meter can teach a leaf

A single working meter identifies a direction correction on an existing leaf when the shared aggregate probabilities are correct and discordance has positive probability. The registered learner still needs a complete discordant pair on **both** sides to create that leaf by splitting. In the four-block independent-outage design, a specified split at the root misses this requirement with probability \(2.36\times10^{-7}\) on the heterogeneous law. For a specified split within a half-cube node, that probability rises to \(7.77\times10^{-4}\). [Registered support rule](../prototype/API.md) · [Executable checks](check_support.py)

## Identification versus eligibility

For base \(Q\), let \(d=q_{10}+q_{01}\), \(z=\log(q_{10}/q_{01})\) and \(s_c=\sigma(z+c)\). The north and south busy probabilities of grid correction \(c\) are \(p_N(c)=q_{11}+d s_c\) and \(p_S(c)=q_{11}+d(1-s_c)\). Where \(d>0\) and \(z\) is finite, the first is strictly increasing and the second strictly decreasing in \(c\). For example, the population north busy rate \(p\) in a fixed stratum identifies the correction as \(\operatorname{logit}[(p-q_{11})/d]-z\) under the registered model.

More generally suppose a known leaf really has offset \(c_*\) in the grid, original bases are available row by row, and sensor availability depends only on issue covariates or external randomness. For each measured side the expected excess log loss of \(c\) is its Bernoulli KL from \(p_N(c_*)\) or \(p_S(c_*)\), averaged over that side’s measurement opportunities. Any positive mass of such opportunities with \(d>0\) makes the excess strictly positive for every \(c\ne c_*\). This proves identification even with varying \(Q\), one surviving side throughout, or different surviving sides in different children. The empirical grid minimizer recovers \(c_*\) with probability tending to one on an increasing IID sample from that leaf, by the law of large numbers and the finite positive risk gaps. A fixed four-release history does not grow with the number of elapsed issues. Off-grid, the fitting objective selects a grid projection and ties can occur.

This inference applies separately to a root, a pre-existing leaf and the two putative children of a *fixed* partition. If every new row has only one bit, four entirely post-outage releases give no eligible split anywhere. Leaf refits can still use those readings. During transition, complete pairs in retained warm releases can continue to supply eligibility. If both children are constrained to share one root correction, positive informative exposure in either child can identify it. If separate offsets are allowed, a child with no informative exposure has no identified offset from its own observations, and its contrast with the sibling is also unidentified.

The fixed aggregate law matters. With only north observed, four-state laws \((.15,.45,.15,.25)\) and \((.02,.18,.28,.52)\), in order \(00,10,01,11\), both show north busy with probability .70 but prefer opposite exclusive directions. If both marginal rates are identifiable across comparable strata, their difference identifies the sign of \(P(10)-P(01)\). Recovering the conditional direction probability \(P(10)/P(D)\) from this difference also requires the discordance mass. These facts constrain what a fitted correction can mean when the common aggregate base is wrong.

## How often does a given split have support?

Under the independent row-outage design let \(\alpha=1/4\) be the complete probability, \(\bar d=P(D)\) the actual discordance probability, and \(p\) the mass of a fixed node. The synthetic \(D\) depends only on \(V\), independently of the twelve predicate signs. A fresh complete discordance goes to either proposed child with probability \(r/2\), \(r=\alpha\bar d p\). With \(n\) independent rows in a fixed pure-regime window, inclusion–exclusion gives split failure \(2(1-r/2)^n-(1-r)^n\). Use \(p=1\) at the root and \(p=1/2\) at a specified depth-one node. Expected complete discordances per four full blocks are 30.93 on heterogeneity or stationarity and 23.46 after the volume change.

| Pure law | Rows | Fixed root predicate blocked | Any of 12 at root blocked | Fixed depth-one predicate blocked | Any of 11 at that node blocked |
|---|---:|---:|---:|---:|---:|
| Heterogeneous or stationary | 64 | .0367964 | .231682 | .262309 | .719366 |
| Heterogeneous or stationary | 256 | .000000236 | .000002823 | .00077745 | .00756626 |
| Shared volume after change | 64 | .0973107 | .442162 | .404161 | .848418 |
| Shared volume after change | 256 | .000012224 | .000144017 | .00529886 | .04385904 |

For the multiple-predicate columns, condition on the count \(K\sim\mathrm{Binomial}(n,r)\) in the specified node. Each unused sign independently varies across these \(K\) complete discordant rows with probability \(1-2^{1-K}\) for \(K\ge1\), and with probability zero at \(K=0\). Thus the chance all \(m\) legal predicates pass is the expectation of this probability to the power \(m\). The 64-row cases explain what support one release alone supplies. The registered search ordinarily sees four releases.

An adaptively chosen node need not follow the fixed-node rate. For a bound covering *all* possible depth-one nodes, condition instead on the count \(K\) at the root. All ordered second splits are eligible precisely when the \(K\) rows contain all four sign combinations for every pair of coordinates. For one fixed pair the failure chance is \(u_K=4(3/4)^K-6(1/2)^K+4(1/4)^K\) for \(K>0\) and one at zero. Six disjoint coordinate pairs give independent events conditional on \(K\). A union bound covers all 66 pairs. Therefore the chance some second split is unavailable lies between \(E[1-(1-u_K)^6]\) and \(E[\min(1,66u_K)]\). At \(n=256\) these bounds are [.00912, .09557] for heterogeneous/stationary and [.05770, .44011] for shared volume. They cover an entire potential tree dictionary at a fixed window. Actual search considers only open leaves and respects the edit cap.

The registered synthetic hash fixes the number \(m\) of complete rows in each particular window. Conditional on those mask positions the first formula uses \(n=m,\ r=\bar d p\), with no random-mask approximation. In mixed-regime windows, replace powers by products of the corresponding per-row no-hit probabilities. The public design masks by day and its predicates partition hours unevenly. Its support must be counted on the actual released rows. [Controlled mask specification](../prototype/STUDY_API.md)

## A finite positive result against every refitted root

Take a *preselected* window of four homogeneous post-change blocks on the heterogeneous law. Consider the true stump \(A\mapsto(-1,+1)\) and all eleven constant roots. Given a mask channel \(m\) (both, north, south), let \(P_*\) and \(P_c\) denote the corresponding outcome laws conditional on the original covariates. Write \(a_{m,c}=E_X\sum_o\sqrt{P_*(o\mid X,m)P_c(o\mid X,m)}\). Eight equally weighted \((H,A,V)\) cells evaluate these affinities exactly up to arithmetic precision. The unused signs integrate out.

For independent channel probabilities \(w_m\), Markov’s inequality on the square root of the root-to-stump likelihood ratio gives

\[
P\{\exists c:\ L_c-L_*\le 10^{-10}\}
\ \le\ e^{10^{-10}/2}\sum_c\left(\sum_m w_m a_{m,c}\right)^{256}.
\]

Include a channel of affinity one for rows discarded by complete-only scoring. Subtract also the probability that \(A\) fails the ordinary complete-discordant support rule. The margin covers the registered ten-decimal rounding of the total historical loss.

* On primary independent outages, the **eligible true stump beats every grid root** in observed-reading training loss with probability **at least .38933**. With complete telemetry the same certificate exceeds .83555. The best root is \(c=0\) in population, and the observed-reading gap is .03480336 nats per intended hour. Complete-only scoring under the *same outage* gets .01310953 nats/hour. The union bound for the latter is vacuous, so it gives no comparative probability of successful selection.
* For the actual hash masks replace the power with \(\prod_m a_{m,c}^{n_m}\). Across the 3,720 pre-indexed, pure-change four-release histories on the two-block clock, complete counts range from 39 to 90, with median 64. The per-window lower certificates range from .27373 to .49068, with median .39034. The one-block clock has 3,744 histories, the same extrema, and median .39027. These are conditional-on-mask bounds over independent case draws, not observed frequencies. Overlapping histories share data.
* At an available root-only search, this event implies some split outranks every unsplit correction. Other predicates can win the search. The probability statement concerns a predetermined history and cannot be conditioned again on the algorithm happening to be at a free root. It does not imply a fresh crossing, installation, better schedules or a uniform advantage over complete-only training.

## Two finite examples using the registered probabilities

**Partial data can identify the signs before a split is legal.** Fix \(H=+1,V=-1\) and prespecify two children \(A=-1,+1\). Take 64 independent north-only readings per child under the heterogeneous law. The north busy rates are .31729170 and .62452803. Exact binomial sums over all 65 possible success counts give probabilities .996106 and .984530 of recovering the correct coefficient signs by observed-reading grid MLE. Exact coefficient recovery is harder, .407068 and .390066. The optimum equals \(-1\) at 19–22 north successes in the first child and \(+1\) at 38–41 successes in the second. With zero complete pairs neither child supplies registered split eligibility. These rates quantify a hypothetical fit on a fixed partition, or a refit if that partition already exists.

**Partial training can choose a worse split.** At the same \(H,V\) stratum, use the stationary law. Put one complete north-only event and one complete south-only event in each \(A\) child. Both children pass the support rule, and complete-only fitting picks the same \(-.25\) correction in each child and at the common root. Add ten north-meter-only records in each child, all busy on \(A=+1\) and all quiet on \(A=-1\). Observed fitting now picks root 0 and child corrections \((-1.5,+1.5)\). It gains **6.03154 training nats over its refitted root**. On a fresh stationary hour in the same design stratum, with fair \(A\), this split costs **.166505 more conditional nats** than the complete-only refit. Integrating instead over the entire registered stationary cube gives an excess of .118020 nats/hour. The pattern has positive probability under independent outages. Other features may stay constant and remaining history rows may be complete concordances. The same failure can be constructed with the *exact* registered mask for seed 92000, blocks 56–59: 62 complete, 100 north-only and 94 south-only. Use the same four complete discordances and make the other complete rows concordant. Split each singleton channel equally across the two children, taking the readings that favor north in the positive child and south in the negative child. These alternative case draws give a historical improvement of 68.11838 nats over root −.25, with the same two fitted offsets and fresh excess. This uses the archived design’s mask only, with counterfactual features and outcomes. Both examples concern ranking and immediate service. A prospective review can reject the edit.

## What the actual search histories excluded

For each original scored search, we routed the available history through the incumbent, enumerated every allowed predicate at every splittable leaf and counted the complete discordances on both sides. Each blocked node–predicate combination removes 121 possible child-offset pairs. Repeated checks on overlapping histories count again. A blocked combination with informative readings on both sides means that each side had a complete discordance or a singleton, while at least one side lacked a complete discordance. This records the openings a relaxed support rule *could consider*. It does not establish which opening such a rule would select or confirm.

**Controlled primary outage.** Across all three laws, both clocks and both growing policies, every root predicate examined had support. Every blocked depth-one combination still had informative readings on both sides. No synthetic free search with at least one structurally available predicate lost every such predicate to this support rule. The denominators below count only the depth-one node–predicate combinations actually examined, over all 192 scored issues and 24 seeds. The growing policies can occupy different topologies and have different free-search times. [Hash-registered controlled ledgers](../prototype/results/controlled.json)

| Law | Feedback delay | Complete-only blocked / examined at depth one | Observed-reading blocked / examined at depth one |
|---|---:|---:|---:|
| Heterogeneous | 2 | 7 / 13,816 | 6 / 10,560 |
| Heterogeneous | 1 | 8 / 18,612 | 6 / 15,664 |
| Stationary | 2 | 3 / 8,404 | 8 / 8,459 |
| Stationary | 1 | 2 / 8,822 | 14 / 10,065 |
| Shared volume | 2 | 66 / 9,812 | 53 / 7,744 |
| Shared volume | 1 | 37 / 8,668 | 62 / 11,418 |

**Elliott Bay.** Every actual search in both public arms and both telemetry scenarios encountered at least one unsupported predicate. In the delayed primary masked scenario, the observed-reading arm lost 93 of 154 candidate combinations. In two of its five searches every structurally available predicate was blocked. Complete-only growth lost every predicate in three of its four searches. Of the observed arm’s 93 excluded combinations, 84 had informative readings in both children. Two placed no historical hour at all in one of the children. The last group can arise because local hour thresholds are nested or day-type flags are mutually exclusive. These groups are disjoint. The remaining excluded combinations had physical hours on both sides but lacked any informative reading on at least one. The audit recreated all 26 feature predicates from local timestamps, used only the released learner bits and matched the original registered counts. [Public execution receipt](../evaluation/execution_receipt.json) · [Masked and natural source tapes](../evaluation/source/README.md)

| Telemetry | Clock | Growing policy | Actual searches | Blocked / examined, all legal nodes | Blocked with both sides informative | Blocked with empty feature side |
|---|---|---|---:|---:|---:|---:|
| Masked | Delayed | Observed | 5 | 93 / 154 | 84 | 2 |
| Masked | Delayed | Complete | 4 | 85 / 104 | 78 | 0 |
| Masked | Prompt | Observed | 7 | 201 / 277 | 185 | 8 |
| Masked | Prompt | Complete | 5 | 112 / 130 | 104 | 0 |
| Natural | Delayed | Observed | 5 | 100 / 154 | 71 | 22 |
| Natural | Delayed | Complete | 4 | 85 / 104 | 78 | 0 |
| Natural | Prompt | Observed | 7 | 152 / 206 | 122 | 22 |
| Natural | Prompt | Complete | 5 | 112 / 130 | 104 | 0 |

Run the checker from the repository root with the project Python. It recomputes branch support, the fixed-hash window certificates, the finite single-meter MLE and the adverse history. Affinities and root KL gaps use 45-decimal outward interval arithmetic. Add `--archives --public` to verify both sets of original support counts from the visible bits, feature predicates and issued search histories. [Checker](check_support.py)
