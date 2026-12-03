# What can one observed meter identify?

**Two populations can produce the same complete pairs, the same north-only readings and the same missingness frequencies, while giving opposite signs for the full-data gain of the same legal tree edit.** This ambiguity arises when the mechanism selecting south readings is unknown. With either of the two registered mechanisms specified, the full joint law is recoverable at the population level. A learner that ignores the known hidden-south mechanism can still prefer the wrong coefficient even when its incumbent is exactly true. [Registered masks and policy inputs](../BRIEF.md) · [Finite checks](check_identification.py)

## The observable record

Condition on pre-outcome features and available history. Write $p_{ns}=P(N=n,S=s)$ and $k_{ns}=P(R=1\mid n,s)$, where north is always observed and $R=1$ reveals south. The observed law consists of six probabilities

$$
C_{ns}=p_{ns}k_{ns},\qquad M_n=\sum_s p_{ns}(1-k_{ns}),\qquad
h_n=P(N=n)=M_n+\sum_s C_{ns}.
$$

For two forecasts under the same observation mechanism, the full-row log ratio on a complete record is unchanged. On a north-only record the correct likelihood ratio is
$\sum_s p_{ns}(1-k_{ns})/\sum_s q_{ns}(1-k_{ns})$. The registered head instead uses the ratio of the two north marginals. When revealing south depends only on observed north, $k_{ns}=e_n$, the common $(1-e_n)$ cancels. Unknown $e_n$ also cancels. Weighting only the complete records by their original unadjusted log ratios, however, can overrepresent hours with one value of north.

For hidden-south selection, $k_{ns}=k_s$, the complete rows still cancel their common reveal factors; the singleton mixture generally changes. The full-data gain for a fixed issue-time pair of forecasts $P,Q$ is $G=\sum_{ns}p_{ns}\log(P_{ns}/Q_{ns})$. A correctly normalized likelihood on the six observed records is a proper score for their distribution. Its numerical gain can differ from $G$.

## Inversion and positivity

- **Unknown north-specific rates.** For $h_n>0$ and $\sum_s C_{ns}>0$, the complete readings within that north stratum identify $P(S=s\mid N=n)=C_{ns}/\sum_t C_{nt}$. Multiply by $h_n$ to recover each full cell. If a positive-mass north stratum never reveals south, its conditional south distribution is free without further assumptions.
- **Known state-specific rates.** At each cell with $k_{ns}>0$, $p_{ns}=C_{ns}/k_{ns}$. With all rates positive, the inverse-probability weighted statistic $\mathbf1_{\{R=1\}}\log(P_{NS}/Q_{NS})/k_{NS}$ has full-data expectation $G$. This is a population identity for a specified kernel and fixed or predictable forecasts. An exposure of $1/8$ can make an individual weight eight. For identification, even one known positive reveal rate in each north stratum suffices: obtain that cell by division and the other by subtracting it from the always-known north marginal. A stratum with both rates zero lacks this information.
- **Unknown rates depending only on south.** With positive $k_0,k_1$, let $x_s=1/k_s$. The two north marginals supply $Cx=h$, with rows indexed by north and columns by south. If $\det C\ne0$, the only compatible solution is $C^{-1}h$ and it must have $x_s\ge1$. Thus unknown nonignorable rates can themselves be identified. For example, full cells $(.4,.1,.1,.4)$ in order $(00,10,01,11)$ under the registered hidden-south rule give $\det C=21/1280$ and recover exactly $(1/8,7/8)$. Near a singular matrix the inverse is sensitive to sampling error.
- **Rank deficiency.** When each south category has positive complete mass, the feasible set $\{x\ge1:Cx=h\}$ gives sharp bounds on $G$ by minimizing and maximizing $\sum_s x_s\sum_n C_{ns}\log(P_{ns}/Q_{ns})$. Each feasible $x$ defines a compatible law by $p_{ns}=C_{ns}x_s$. If reveal rates are known to be nondecreasing in south, add $x_1\le x_0$. Such constraints need not identify even the sign.

The two *specified* registered north- and south-driven rules are observationally equivalent only in the special case $S=N$ almost surely. Under the north rule, the reveal rate conditional on north equals the lower or upper endpoint, $1/8$ or $7/8$. Under the south rule it is $1/8+(3/4)P(S=1\mid N=n)$. Each endpoint forces the corresponding conditional south bit. This argument applies on north strata of positive probability.

## An indistinguishable sign reversal

Make north a fair bit independent of south. Use one of two strictly positive south-specific kernels, both revealing busy south more often than quiet south.

| Population | $P(S=1)$ | Reveal if $S=0$ | Reveal if $S=1$ | Full cells $(00,10,01,11)$ |
|---|---:|---:|---:|---|
| A | 0.4 | 1/8 | 7/8 | (0.30, 0.30, 0.20, 0.20) |
| B | 0.7 | 1/4 | 1/2 | (0.15, 0.15, 0.35, 0.35) |

For each value of north the unconditional masses for complete south quiet, complete south busy and north only are **3/80, 14/80 and 23/80** in both worlds. Independent repetitions have the same observed distribution at every sample size. A third population with $P(S=1)=14/17$ independent of north and constant reveal rate $17/40$ yields the same law. Even restricting to monotone hidden-south selection, the possible $P(S=1)$ range is $[.35,14/17]$: set $k_1=.35/P(S=1)$ and $k_0=.075/(1-P(S=1))$.

Compare root offsets $+0.5$ and $-0.5$ at $q_{00}=q_{11}=.25$, $d=.5$ and initial direction share $.5$. The full gain of the north-favoring forecast equals $0.5(p_{10}-p_{01})$. It is **+0.050 nat/hour in A and −0.100 in B**. On six homogeneous assignments the corresponding expected north-versus-south exclusive hit contrasts are +0.6 and −1.2. The learner's unadjusted expected observed gain is **−0.06875 in both worlds**. The correct kernel gives observed gains +0.038806 and −0.040149. Without the kernel, no forced sign decision can have success probability greater than $1/2$ in both worlds.

Both populations even have $d=.5$. They differ in their true concordant masses. Assuming the forecasts' $q_{11}$ is known to equal the true both-busy probability would identify $p_{10}=h_1-q_{11}$ directly; also fixing $d$ then identifies $p_{01}$. Sharing aggregate probabilities across *forecasting arms* does not establish those facts about the physical population.

## A correctly specified incumbent can appear to lose

Let each true joint cell equal $.25$, so offset zero is exactly correct in the model family. Apply the registered hidden-south reveal probabilities. Against this true incumbent, the unadjusted observed objective's unique population winner on the eleven-offset grid is **−1**. Per intended hour its apparent expected gain is **+0.050005 nat**, while the correctly weighted observed gain is **−0.051766** and the full-data gain is **−0.060057**. The mean of the unadjusted likelihood ratio under this true incumbent is **1.086647**.

For a fixed $-1$ challenger and 64 independent hours under that stochastic kernel, the probabilities at the **first** fresh look are:

| Event on the same 64 readings | Probability |
|---|---:|
| Unadjusted gain reaches $+\log 10$ | 0.667790 |
| Correct-channel gain reaches $+\log 10$ | 0.015418 |
| Unadjusted gain reaches $+\log 10$ and correct-channel gain reaches $-\log 10$ or below | 0.314591 |

These are finite multinomial sums, conditional on testing this fixed edit. The five categories (complete north only, complete south only, lone north quiet, lone north busy, complete concordance) have masses $(1,7,8,8,8)/32$. The checker sums integer weights with denominator $32^{64}$ and verifies every classified total is at least $2.59\times10^{-6}$ nat from its boundary. The native stateless coefficient and scoring kernels reproduce the grid winner and the apparent expected gain. [Executable checker](check_identification.py) · [Native objectives](../prototype/meter_head.py)

Changing only the mask to the registered *observed-north* rule on the same uniform truth gives the opposite fitting pressure on complete pairs. A $+1$ challenger has expected complete-only gain **+0.063721 nat per intended hour** and full gain **−0.060057**. Including the north-only observations gives **−0.038235**, exactly the correct observed-channel gain. Ignorability licenses the full observed likelihood in this setting; it does not make the selected complete cases representative.

## The hash and the information actually supplied

The probability calculations average over an independent mask draw and, in the first-look example, independent hours. The registered SHA thresholds assign reproducible draws to particular cases. Conditioning on the *exact* draw $u$ gives additional information if the hidden-south rule is also known. Below $1/8$ south is reported for either bit; for $1/8\le u<7/8$ it is reported exactly when south is busy; at and above $7/8$ the rule suppresses both values. In the middle band the flag itself identifies the withheld bit. The indistinguishability construction concerns the record $(N,R,S\ {\rm if}\ R=1)$ with unknown selection rates. The registered head receives the released readings and scores compatible states. The finite probabilities here describe the stated stochastic experiment. They do not estimate crossings in the deterministic registered seeds or the public day-level schedule. [Native input contract](../prototype/API.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_20/theory/check_identification.py --native
~~~
