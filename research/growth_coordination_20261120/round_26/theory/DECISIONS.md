# Loss protection and the hours selected

A loss cap applies when both forecasts are scored on the **same hours**. It can coexist with a completely different top-$K$ schedule, zero change in hits, or a loss of all $K$ hits. There is a narrower decision guarantee under a calibrated bank. If an hourly-protected forecast replaces $d$ selected hours, its **expected** busy-hit loss is at most $0.05d$. The subset cap can exceed that per-replacement figure. [Registration](../BRIEF.md) · [Executable synthetic examples](check_decisions.py)

## When scores and hits have different signs

Write $q_i$ for the bank probability, $g_i$ for grown probability and $p_i$ for the protected issue. If the actual conditional rate is $q_i$, any move to $p_i\ne q_i$ costs an expected $\mathrm{KL}(q_i\Vert p_i)>0$ on that hour. If instead the rate is $g_i$, moving a positive distance from $q_i$ toward $g_i$ improves expected log loss. A maximum feasible exposure resolves neither of those two possible laws.

For a single shared scalar $u$, the expected loss is convex in $u$. Its derivative is the sum of $(p_i-r_i)(g_i-q_i)/(p_i(1-p_i))$, where $r_i$ is the true rate. A zero adjustment ties exactly on all outcomes when $g=q$. Other adjustments can change the total score while leaving the entire schedule unchanged.

For example, take 20 hours with $q=0.5$ throughout and let the grown correction move the first two logits by +1.5 and +0.25. All other hours stay fixed. With fixed tie priority by ascending index, every rule selects those same first two hours. The common hourly and common subset weights are **0.074973** and **0.124009**, respectively.

| Rule | Issued probabilities on the two moved hours | Loss minus subset when labels are (1,0) | Loss minus subset when labels are (0,1) |
|---|---|---:|---:|
| Common hourly | (0.523810, 0.504662) | +0.023122 | −0.027226 |
| Casewise | (0.523810, 0.523810) | +0.062545 | −0.064466 |
| Common subset | (0.539382, 0.507710) | 0 | 0 |

The common subset beats both alternatives on the first outcome and loses to both on the second. Both signs persist in expectation for interior generating rates of (0.9, 0.1) and (0.1, 0.9). On the first of these laws the expected advantages are 0.018087 and 0.049844 nats over hourly and casewise. On the second they become −0.022191 and −0.051765. The subset cap permits a larger movement on the first hour and stops short of the casewise move on the second. [Native transformer](../prototype/transform.py)

## Which hours can cross the schedule cutoff?

Let $B$ be the bank's chosen indices with a fixed, outcome-free tie order. Write $v_i=g_i-q_i$. For a common mixing coefficient the score difference of any two hours is affine:

$$
p_i(u)-p_j(u)=q_i-q_j+u(v_i-v_j).
$$

The bank schedule persists exactly while each $i\in B$ outranks every $j\notin B$. For a pair with $v_j>v_i$, the candidate crossing is $(q_i-q_j)/(v_j-v_i)$. Take the earliest such crossing in $[0,1]$ over the boundary pairs. At equality the tie key decides. Without a crossing the schedule persists. More generally, a fixed schedule that wins at both ends of an interval wins throughout the interval, since each pair difference is affine and ties have fixed priorities. In particular a common interpolation cannot overturn a strict boundary ordering shared by $q$ and $g$. Casewise clipping also preserves strict pairwise dominance in both inputs, since its lower endpoint, upper endpoint and unclipped input are all strictly higher on the dominating row. Near a machine tie, rank the emitted binary64 numbers. The native common coefficient can require row-level rounding guards. [Emission and tie contract](../prototype/API.md)

Two concrete cutoffs illustrate the differences between the registered rules.

* With one high fixed hour at 0.9, the next two bank probabilities are 0.525 and 0.5, with logit shifts −0.5 and +0.5. Seventeen fixed hours at 0.1 complete the issue. The competing scores cross at $u=0.101574$. Uniform keeps the bank's second choice. Both common capped rules and casewise switch it.
* With fixed scores 0.9 and 0.535, one 0.5 hour growing by +1.5 and one 0.1 hour growing by +0.25, fill the remaining 16 hours at 0.1. The second-place cutoff is $u=0.110210$. Only common subset, at $u=0.140801$, selects the former 0.5 hour. Uniform, common hourly and casewise retain 0.535.

Exact ties also matter. Two bank scores $63/128$ and $65/128$, with grown scores $21/32$ and $11/32$, both become exactly 0.5 under the registered uniform weight. If the first row has priority it displaces the previously higher bank row. The checker places these two beside one fixed leading hour. Its synthetic row indices represent a predetermined priority order.

**Sharp robustness certificate.** Suppose hour $i$ can take any value in $[l_i,h_i]$ independently. The top-$K$ set $B$ is protected against every such perturbation exactly when $(l_i,\mathrm{priority}_i)$ outranks $(h_j,\mathrm{priority}_j)$ for every inside/outside pair. Necessity follows by making a failing pair take its two endpoints simultaneously. With known growth direction, take the endpoints to be $q_i$ and its attainable casewise projection. With only the hourly allowance known, the widest endpoints are $(1-a)q_i$ and $a+(1-a)q_i$. Thus a strict bank cutoff gap larger than $a/(1-a)=0.05$ is sufficient. A smaller gap can be overturned, and at exactly 0.05 tie priority resolves the extremal comparison. This sharpness is over all hourly-admissible forecasts. A specified candidate or shared scalar can have a smaller attainable range.

## What can be guaranteed about hits?

Let $A$ be the protected top $K$ and put $d=|A\setminus B|=|B\setminus A|$. The realized hit difference is the busy count in $A\setminus B$ minus the busy count in $B\setminus A$. Its feasible range is $[-d,d]$, sharp without outcome restrictions. Common selected hours cancel. With partial observations, let $h$ be the known difference and $m_A,m_B$ the missing counts on those respective disjoint sets. The sharp range is $[h-m_B,h+m_A]$.

If the bank gives the actual conditional probabilities, the expected busy-hit regret $R=\sum_{B\setminus A}q_i-\sum_{A\setminus B}q_i$ is nonnegative. Since $A$ maximizes the sum of $p_i$, every hourly-protected issuance satisfies

$$
R\le\sum_{B\setminus A}(q_i-p_i)+\sum_{A\setminus B}(p_i-q_i)
\le a\left(\sum_{B\setminus A}q_i+\sum_{A\setminus B}(1-q_i)\right)
=a(d+R).
$$

It follows that $R\le 0.05d$. The constant is sharp as a supremum. Give the inside hours bank probabilities just below 0.55, the competing outside hours 0.5, and move the two groups to opposite hourly endpoints. The casewise rule with opposing logit corrections ±1.5 realizes the switch, with regret approaching 0.05 per exchanged hour. This expected bound needs calibration conditional on the information used to choose the schedules. It imposes no smaller pathwise hit range. It also need not hold for common subset. In 100 hours, nine fixed at 0.9 and one at 0.65 occupy the bank's ten slots. A 0.5 hour grows by +1.5, and the other 89 remain at 0.1. Common subset alone promotes the 0.5 hour, issuing **0.693043** and losing **0.15 expected hits** on that one replacement under true $q$.

## Pricing different selected sets can exceed the entire budget

Take $N=20,K=2$. Give bank hours 0 and 1 probabilities $1-\delta$, and hours 2 and 3 probabilities $1-1.01\delta$. The other 16 hours stay at 0.1. Apply a +1.5 logit offset only to hours 2 and 3. All four rules switch both scheduled hours for the listed values of $\delta$. For small $\delta$ even the uniform mixture's tail on the promoted hour is asymptotic to $1.01[1-a+a\exp(-1.5)]\delta<\delta$. The other three rules move these two equally severe corrections at least as far.

Set both bank selections busy and both protected selections quiet. Every protected schedule loses its two hits. Making all four busy instead gives equal hits, and reversing the two pairs of labels gives a gain of two. At $\delta=10^{-4}$, evaluating both the hourly-common forecast and the bank on the **same protected two hours** gives an excess of **0.0975803 nats**, equal to $2\log(1.05)$ to the shown precision. Comparing losses on their **respective selected hours** gives **18.4981604 nats**. This latter quantity grows as $2\log(1/\delta)+O(1)$ in the mathematical interior model. The finite binary64 witness alone exceeds the claimed same-hours budget by more than 18 nats.

Even scoring the entire same issue need not agree in sign with the change in hits. In the preceding $\delta=10^{-4}$ example, also apply +1.5 to each low 0.1 hour. If those 16 hours are all busy, all four protected forecasts improve total log loss while losing two selected hits. The common-subset gain is **2.0335 nats**. With the low hours all quiet and the two selected-pair labels reversed, common subset **loses 0.2553 nats** while gaining two hits. These examples use the registered $K$ and grid corrections and price only deterministic synthetic inputs.

For the auxiliary joint lift, a complete outcome’s log-loss difference equals its A-marginal difference on that same hour, because the bank’s conditional B likelihood cancels. Exclusive-hit schedules have separate ordering. Writing $b_a=P(B=1\mid A=a)$, the two exclusive directional scores are $p(1-b_1)$ and $(1-p)b_0$. At $b_0=b_1=0.8$, increasing an A rate from 0.5 increases the A score while decreasing the probability of exactly one busy meter. The checker verifies this using the native four-state lift.

Run `.venv/bin/python -B research/growth_coordination_20261120/round_26/theory/check_decisions.py` from the repository root. It independently computes the analytic coefficients, checks the emitted numbers against the native transformer, and scores the native outputs. No labels enter issuance. [Checker](check_decisions.py)
