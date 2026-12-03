# When small observed-law error guarantees useful exclusive shifts

With at least one working sensor per hour and correct shared aggregate probabilities, **absolute KL error on the observed reports bounds exclusive-hit regret**, even if the second sensor never returns. Without those aggregate restrictions, two laws can agree exactly on every north reading and differ by **0.989 expected hit per assigned hour** when used to choose a direction. These statements concern the distance from truth; an observed score difference between two fitted trees can improve while their exclusive scheduling deteriorates. [Numerical check](check_decision_bound.py) · [Explicit misspecification example](PROJECTION.md)

## Screening by complete-report probability

Fix all intended hours, their issue-time information, full true laws \(p_i\), forecasts \(q_i\), and the common reporting kernels \(K_i\). Let \(D_i^{O}=D(p_iK_i\Vert q_iK_i)\). Suppose a complete report has probability at least \(\lambda_i>0\) under every latent state of hour \(i\). On receiving a complete report of state \(y\), keep it with probability \(\lambda_i/P(\text{complete}\mid y,i)\). Otherwise discard it, together with every original singleton. The resulting channel outputs truth with probability \(\lambda_i\) and a blank otherwise, independently of \(y\). Data processing yields

\[
D_i^{O}\ge \lambda_iD(p_i\Vert q_i).
\]

For the synthetic design the floors are \(1,1/4,1/8,1/8\) for full telemetry, random outage, observed-north selection and hidden-south selection. These are mask-averaged design floors. A particular hash-conditioned stratum can have zero chance of a full report. The hidden-south bound uses the correct observed-law distribution in \(D_i^O\). The native compatible-set expression can differ from it. [Information and conditioning](INFORMATION.md)

Assign at most one direction per physical hour, with \(k\) assignments in total. The oracle chooses the largest true singleton masses and the forecast chooses the largest predicted ones, using the prescribed tie rule. Let \(R\) be their gap in expected true hits on this issue. For either direction the squared probability error is at most \(D(p_i\Vert q_i)/2\), by coarsening to that event and the binary KL lower bound \(2(p-q)^2\). In the symmetric difference of the two assignments, each hour occurs at most twice and there are at most \(2k\) entries. Predicted-score optimality, cancellation on shared slots, and Cauchy–Schwarz now give

\[
 0\le R\le \min\!\left(k,\sqrt{2k\sum_i D_i^O/\lambda_i}\right).
\]

The expected hit count adds over hours without requiring independence of traffic outcomes. The bound does require valid per-hour *conditional* laws for the decision information used. [Full-data proof and tight example](../../round_19/theory/REGRET.md)

## A tighter bound when the aggregate is right

Suppose each \(q_i\) has the correct both-busy mass \(c_i\) and discordant mass \(d_i\). Then the absolute error \(\epsilon_i=d_i|s_i-\widehat s_i|\) is identical for either exclusive event and either busy-direction marginal. Suppose further that the mask is conditionally independent of the pair and at least one bit is seen with probability \(\beta_i>0\). Each available singleton distribution has binary KL at least \(2\epsilon_i^2\). The complete distribution satisfies the same bound. Averaging over mask types gives \(D_i^O\ge2\beta_i\epsilon_i^2\), so the previous decision inequality holds with \(\beta_i\) in place of \(\lambda_i\). For the primary synthetic outage \(\beta_i=1\). The same result applies to a single working side throughout provided the frozen aggregate is right.

The square-root factor is attained in a limit. For one north-only observation let \(d=1-e^2\), split concordant masses equally, and put true and forecast conditional north shares at \(.5+e\) and \(.5-e^2\). The direction flips and costs \(2de\) expected hits. The north-marginal KL is \(2e^2+o(e^2)\). The ratio of actual regret to the bound is 0.9990 at \(e=.001\).

## What a single uncalibrated meter leaves unresolved

Give the true and forecast north direction the same busy probability .99. Within each law let north and south be independent, with true south busy probability .001 and forecast south probability .999. The two north-only report distributions coincide. The truth selects north and the forecast selects south; their true exclusive probabilities differ by .989. Making the north probability and the high south probability approach one, and the low south probability approach zero, makes the lost hit probability approach one. More observations from that one meter cannot remove this ambiguity without another constraint on the joint law. The finite checker also verifies the complete-report thinning identity and both decision bounds over 180 synthetic law, mask, forecast and assignment-budget comparisons.
