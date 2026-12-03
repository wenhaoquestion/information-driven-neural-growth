# Lifting a direct meter forecast into a paired distribution

For two Round 21 trees issued on the same common base, **the full-pair log-loss gain is exactly observable whenever meter A is known**, even if meter B is never measured. Both trees use the same conditional distribution of B given A, which cancels separately on every physical state. This identifies a comparison of forecasts while leaving the accuracy of their shared B conditional open. [Finite checks against the public calendar](check_lift.py) · [Prototype registration](../prototype/PROTOCOL.md)

## Meter and feature conventions

\(A,B\) are meter indicators. In the field study A is westbound and B eastbound; 1 means at least 25 passages within that hour. \(H,X,Z\) are distinct simulated predicate signs and \(V\) is the exogenous sign. The native state order is \(00,10,01,11\). Write \(q\) for the original positive auxiliary pair table, \(h_a=q(B=1\mid A=a)\), and \(m\) for the separate direct A prediction. In simulation \(m=q_{10}+q_{11}\). The field calendar estimates \(m\) using released west readings and estimates \(h_0,h_1\) from released complete pairs. On its leaf with offset \(b\), the model issues \(u=\sigma(\operatorname{logit}m+b)\). A known zero means \(A=0\). A missing A contributes zero to the registered A objective, including when B is known. [Direct calendar implementation](../evaluation/direct_calendar.py) · [Public outcome definitions](../evaluation/OUTCOMES_PROTOCOL.md)

## The unique projection

For any \(0<u<1\), let \(t=(1-u,u)\). Minimize \(D(r\Vert q)\) over all four-state \(r\) with \(r_A=t\). The chain rule gives

\[
 D(r\Vert q)=D(t\Vert q_A)+\sum_{a=0}^1t_a D(r(B\mid a)\Vert q(B\mid a)).
\]

Both weights are positive. The unique minimizer is \(L_q(u)_{ab}=t_a q(b\mid a)\), equivalently \(q_{ab}t_a/q_A(a)\). Its state vector is \(((1-u)(1-h_0),u(1-h_1),(1-u)h_0,u h_1)\). The attained value is \(D(t\Vert q_A)\). For any feasible \(r\), the excess above this minimum is exactly \(D(r\Vert L_q(u))\). This is the relative-entropy projection onto a linear marginal constraint. [Csiszár, 1975](https://doi.org/10.1214/aop/1176996454)

Reversing the optimization to \(D(q\Vert r)\) happens to give the same optimizer for this single marginal constraint: its conditional KL terms have weights \(q_A(a)\) and are also uniquely minimized by copying \(q(B\mid a)\). Its attained value is \(D(q_A\Vert t)\), which generally differs from the registered projection value. Endpoints \(u=0,1\) still determine a unique projected joint under \(D(r\Vert q)\); the unused conditional can be defined arbitrarily. With positive \(q\), reversing KL at those endpoints gives infinite divergence throughout. Native forecasts lie in the interior.

## Which log gains survive missing B?

For any original hourly readings \((a,b)\) and two candidate A probabilities \(u,v\), put \(t_u(a)=u^a(1-u)^{1-a}\). Then

\[
 \log{L_q(u)_{ab}\over L_q(v)_{ab}}
 =\log{t_u(a)\over t_v(a)}
 =a\log(u/v)+(1-a)\log[(1-u)/(1-v)].
\]

Summing gives exactly the reported positive-target and negative-target contributions. With \(u\) from A-support and \(v\) from legacy, the gain is **legacy loss minus A-support loss**. Apply the identity to the same original hours and forecasts before normalizing. Directly comparing either tree to a baseline with a different conditional law adds a B-given-A log-ratio term. On a B-only row, the marginalized report likelihood could also differ if \(h_0\ne h_1\), since \(P(B=1)=(1-u)h_0+u h_1\). The registered A-only learner never uses that B reading as an A observation. A set of B-only or fully absent rows is not part of the observed A endpoint.

Under any true law \(P\), the full excess risk of the lift is

\[
 D(P\Vert L_q(u))=
 {\rm kl}(P(A=1)\Vert u)+\sum_aP(A=a)D(P(B\mid a)\Vert q(B\mid a)).
\]

Thus incorrect frozen conditional probabilities do not corrupt the comparison of two lifted A predictions. They can dominate both absolute joint risks and change the expected value of exclusive assignments. When an assessment A indicator is known and B is missing, the sharp full-loss *contrast* between the lifts is still its observed A gain. The absolute full losses separately have an unidentified conditional term. [Missing-partner identification](IDENTIFICATION.md)

## Comparison with changing direction given discordance

Round 20 held the quiet, both-busy and total discordant masses fixed. Writing \(d=q_{10}+q_{01}\) and \(c=q_{11}\), a discordance-direction share \(s'\) can reach A marginal \(c+ds'\), confined to \((c,c+d)\) under finite offsets. Prescribing a feasible target \(u\) determines \(s'=(u-c)/d\). The new lift permits every \(0<u<1\) before applying offset-grid limits and preserves the two B conditionals. With interior \(q\) and a changed A marginal, the two constructions differ on the joint distribution. [Round 20 projection](../../round_20/theory/PROJECTION.md)

*Same measured probability, opposite full-data comparison.* Use \(q=(.23500371,.26499629,.26499629,.23500371)\), with exact entries defined in the checker. The lift at offset \(+.5\) and the old direction adjustment at \(+1\) both give \(P(A=1)=.62245933\). All A scores tie on every possible A record. If the lift generates the physical pair, it saves .029057 full nats/hour. If the old adjustment generates it, the lift loses .028500 full nats/hour. Either joint law can produce the observed A distribution indefinitely.

*Strict reversal.* Start from uniform \(q\). Use the new A lift with \(+.125\) and the old direction adjustment with \(+1.5\). Take the true A marginal from the new lift and take the true B conditionals from the old adjustment. The resulting truth is approximately \((.343474,.329623,.125317,.201586)\). The new lift saves **.034572 expected A nats/hour** and loses **.033785 expected full nats/hour** against the old adjustment. The reversal requires different B conditionals across predictors; it cannot occur for a comparison between two Round 21 trees on identical hours and common conditionals. All offsets in these examples belong to the registered grid.
