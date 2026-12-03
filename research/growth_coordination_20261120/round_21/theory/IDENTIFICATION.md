# What the surviving west meter identifies

**Holding the west marginal fixed can reverse the best exclusive direction and the best hour, while leaving the optimal west-busy schedule unchanged.** On the registered synthetic design, the stationary and second-meter-only drift laws give exactly the same west readings under the common draws. Under permanent B outage the two worlds therefore induce the same forecasts and west scores for every deployed arm. The best attainable joint forecast and exclusive schedule can still differ. [Registered design](../BRIEF.md) · [Finite checker](check_identification.py)

## Identification at one hour

Condition on the available features and history. Write $m=P(A=1)$ and $r_a=P(B=1\mid A=a)$, with $0<m<1$. The possible true pair distributions in $(00,10,01,11)$ order are
$$
((1-m)(1-r_0),\ m(1-r_1),\ (1-m)r_0,\ m r_1).
$$
Every $(r_0,r_1)\in[0,1]^2$ is compatible with the same observed A law when no scored B values are revealed. A fully observed warm period fixes neither post-change conditional without an assumption linking the periods. Under a conditional stability assumption the warm $r_a$ applies at the relevant features; representative later pairs with support for both A values can inform that assumption. In an unseen covariate stratum or a finite warm sample the two conditionals can remain uncertain.

The true west-only and east-only probabilities range independently over $[0,m]\times[0,1-m]$. These bounds are sharp by solving for $r_1,r_0$ in the displayed table. Their sum can range from 0 to 1. If total discordance $d$ is separately known, west-only ranges from $\max(0,d-(1-m))$ to $\min(m,d)$ and east-only equals $d$ minus west-only. If the B marginal is known, the difference of the two exclusive probabilities is simply $m-P(B=1)$, sufficient to choose a direction at a fixed hour. Ranking exclusive opportunities *across* hours additionally requires the probability of both being busy or equivalent information. If only $m$ is known at each hour, the optimal expected west-busy schedule takes the largest $m$ values.

After A is observed, a lone busy west reading permits either a west-only hit or both busy, and rules out an east-only hit. A lone quiet west reading permits either an east-only hit or both quiet, and rules out a west-only hit. On a fixed set of hours with A known and B missing, the sharp number of exclusive hits ranges from zero to the number of assignments whose chosen direction is compatible with that A reading. Independent choices for the missing bits attain both endpoints.

Before the reading, at one hour with marginal $m$ and no conditional restriction, the worst expected regret of assigning west with probability $\pi$ is exactly $\max((1-\pi)m,\ \pi(1-m))$. Either extreme of the rectangle can be attained. Among deterministic decisions the minimax rule chooses west when $m\ge1/2$ and has regret $\min(m,1-m)$. With randomization, choosing west with probability $m$ lowers the sharp worst regret to $m(1-m)$.

For comparison, two joint forecasts $P,Q$ using a shared $r_a$ satisfy $\log[P(a,b)/Q(a,b)]=\log[P_A(a)/Q_A(a)]$ on either B outcome. Thus a known A resolves this pairwise joint gain exactly even with latent B. For forecasts with *different* B conditionals the sharp conditional-on-A gain range has endpoints
$$
\log\frac{P_A(a)}{Q_A(a)}+
\min_{b}\log\frac{P(b\mid a)}{Q(b\mid a)},\qquad
\log\frac{P_A(a)}{Q_A(a)}+
\max_{b}\log\frac{P(b\mid a)}{Q(b\mid a)} .
$$
Given $m$, weight the two strata's bounds by $1-m,m$. Concentrating each true conditional on its adverse or favorable B value attains the population endpoints. For strictly interior truths the same endpoints are infimum and supremum. This identification concerns the law of A or its recorded values; a missing west assessment is not a west observation.

## Two finite reversals

**One assignment in ten hours.** Hours 1 and 2 have busy-west probabilities $.8,.6$. The other eight have $m=.1$, $r_0=.01,r_1=.99$ in both worlds. The true west-busy rule always chooses hour 1. The following two post-outage laws give the same entire A distribution with independent hours and identical warm history.

| World | $(r_0,r_1)$, hour 1 | $(r_0,r_1)$, hour 2 | Best exclusive shift | Expected gain, hour 1 west minus hour 2 east |
|---|---|---|---|---:|
| I | (.20, .10) | (.30, .70) | Hour 1 west, probability .72 | +.600 |
| II | (.20, .96) | (.95, .95) | Hour 2 east, probability .38 | −.348 |

**A better west forecast can have either joint ordering across different partner assumptions.** One forecast gives $P(A=1)=.6$, $P(B=1\mid a)=.2$ for either $a$. Another gives $.5,.8$. When the true west rate is $.6$, the first forecast saves $.020136$ nat per hour on A. Under true independent east rates $.2$ and $.8$ the full-joint savings are respectively **+.851912** and **−.811641**. This reversal contrasts different B assumptions. For A-support against legacy on the same issued conditionals, the score identity above applies.

## The registered B-only drift under shared uniforms

Under stationarity and second-meter-only drift, the first uniform meets the identical west threshold $m$ hour by hour. Hence latent A, its audit mask and every released A label coincide, including during warm-up. Warm B coincides as well. During permanent B outage the second uniform can change a scored latent B, but it cannot change an input, an available label or a legacy-support check. Induction over release-before-issue and terminal steps gives identical histories, gates, functions, emitted probabilities and west schedules on the two laws, for the same seed, clock and deterministic implementation. This is an equality of realized observable paths, not only of their distributions. It also holds for west assessment labels. Under recovery the argument for all arms ends at the first release of a potentially different B. In the controlled design q is supplied externally, so an A-only arm whose eligibility and fitting use only A remains coupled even then.

The latent difference is already visible at one feature point. With $V=-1,H=X=+1$, the true west marginal is $.479738$ in both worlds. The stationary west-only/east-only probabilities are $(.378377,.294680)$, favoring west. Adding $X$ to both east-given-west logits changes them to $(.277597,.405942)$, favoring east. The hidden change costs the unchanged native q **.096786 nat/hour in expected full-joint loss**, averaged over the eight equally likely $(V,H,X)$ patterns, while its west KL divergence is zero.

For 64 independent feature rows and six assignments, exact expected hits per changed panel are:

| Schedule and target | Stationarity | Second-meter-only drift |
|---|---:|---:|
| Native q, west busy | 4.000062 | 4.000062 |
| Native q, exclusive | 2.465955 | 2.355238 |
| True oracle, exclusive | 2.465955 | 3.149557 |

To calculate the table, order the distinct score levels. If the cumulative fraction of feature patterns through level $j$ is $p_j$, the expected slots allocated to that level are $F(p_j)-F(p_{j-1})$, where $F(p)=E[\min(6,\mathrm{Binomial}(64,p))]$. Multiply by its mean true reward in the predicted direction. Here tied native score levels carry the same predicted direction and the hash tie order is independent of the hidden sign variation within that level. This prices the fixed native q and oracles, without estimating any registered policy's performance.

**The original paired streams confirm the coupling.** Across all 24 registered seeds under permanent outage, all **82,944** scored issue commitments agreed for the nine native arms, two clocks and 192 scored blocks. The original west labels, input, release, fit-history, shadow and bank-weight commitments also agreed across the two laws. The post-change east labels differed on **48,783 of 245,760 hours**. Over the original delayed-clock schedules' 23,040 post-change assignments, the native base recorded **15,314 west-busy hits in both worlds**; its exclusive hits fell from 9,585 to 9,142. The A-support tree recorded **15,142 west-busy hits in both worlds**, with exclusive hits falling from 9,348 to 8,927. These are realized totals on the same forecasts and latent uniforms. The checker verifies the published manifest digest against the run receipt as well as the hashes of the two compressed source ledgers and the arrays read. [Controlled manifest](../prototype/results/controlled.json) · [Original run receipt](../prototype/results/runtime.json)

The native schedule's **.794318** expected exclusive-hit shortfall under B drift is specific to that schedule. An information lower bound follows by giving the two indistinguishable worlds equal prior probability. After the known change time their posterior probabilities remain equal on every permanently masked history. Let $P_0,P_1$ be their true tables at the current feature pattern and $M=(P_0+P_1)/2$. For any forecast $R$, the prior-average full-joint regret equals the Jensen–Shannon divergence of $P_0,P_1$ plus $\mathrm{KL}(M\|R)$. The minimum is **.0243871 nat/hour**, or **249.724 nats over all 160 changed panels**. This bound applies even if the learner may choose any B conditional. The optimal exclusive decision for this prior ranks the mixture's opportunities, giving 2.802787 expected hits per panel. The prior-average oracle achieves 2.807756, so at least one world incurs an expected shortfall of at least **.004969 hit per panel on average**. All these comparisons allow a policy to know the two candidate laws and the change time. The unknown item is which law generated the deployment.

## What the archived east meter shows

On the Mountains to Sound Trail in 2018–21, 31,385 of 35,056 intended hours had valid assessment readings on both meters. The other 3,671 had neither. The assessor therefore knows east whenever it knows west, even in the scenario that never released scored east readings to the learners. The table evaluates the originally issued auxiliary east-busy probabilities *conditional on the assessed west value*. The first count column contains east-only hours; the second contains both-busy hours. [Assessment archive](../evaluation/source/assessment.csv.gz) · [Original auxiliary probabilities](../evaluation/bases.csv.gz)

| East feedback | Clock | Predicted east-busy count among 30,821 west-quiet hours | Predicted east-busy count among 564 west-busy hours | Conditional east log loss, nats |
|---|---|---:|---:|---:|
| Permanent outage | Delayed | 236.19 | 91.15 | 1,657.687 |
| Natural | Delayed | 197.30 | 88.09 | 1,683.542 |
| Permanent outage | Prompt | 236.16 | 91.12 | 1,657.628 |
| Natural | Prompt | 195.83 | 88.93 | 1,638.466 |
| Recorded east-busy count | Either | **191** | **155** | |

The permanent-delayed auxiliary model assigned a total of 472.85 west-only events on the 564 observed west-busy hours, against 409 recorded. Updating the conditional with available east readings moved the delayed east-only count closer to 191; its overall conditional log loss rose by 25.855 nats. Under prompt releases, using naturally available east readings lowered conditional log loss by 19.162 nats. The count columns condition on the assessed west outcomes and do not estimate operational hits before west is known.

All 12 served arms preserved the auxiliary conditional at every issued hour under both scenarios and clocks. The greatest absolute conditional probability discrepancy was below $2.23\times10^{-16}$; the greatest per-complete-hour discrepancy between four-state loss and the sum of west and conditional-east losses was below $3.56\times10^{-15}$ nat. Against the updating direct quarter baseline, the A-support tree saved **210.081** nats over all known west assessments under delayed feedback and **428.394** under prompt feedback, in either east scenario. The fixed A bank saved **367.751** and **433.295**, respectively. The complete-pair joint savings matched those west savings because the conditional contribution cancelled and the assessment rows coincided. The absolute conditional-east losses above were still paid by each arm. [Original forecast rows](../evaluation/panels.csv.gz) · [Numerical receipt](../evaluation/execution_receipt.json)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_21/theory/check_identification.py --controlled --public
~~~

The checked SHA-256 values are `ea2c2786209eca12afbf756087e7ca6ac2d828ed532459600e88602c0b7a2386` for the controlled manifest and `9f2ba3d66c5cd7b5f811e22ea060d1d617bb4b981ce0d1d2a343c705be5b6798` for the public execution receipt.
