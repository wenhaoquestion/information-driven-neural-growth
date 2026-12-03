# What the paired scores measure

A direction leaf can change which side is busy in a one-sided hour. It cannot change that hour's chance of being one-sided. On a complete paired record, its four-state log-loss saving over another direction tree is **exactly the conditional direction log-loss saving**. A both-busy or both-quiet hour contributes zero to this contrast. The marginal objective can prefer a different tree. On the registered volume-only law, its best split on \(H\) gains .00566 marginal nats per 64 hours while **losing .02212 joint nats** relative to its refitted root. [Registered model and outcomes](../BRIEF.md) · [Executable score checks](check_scores.py)

## Decomposition on an original hour

Let \(J\) be the aggregate state (quiet, one-sided or both), \(D=1\) the one-sided indicator, and \(Y=1\) north conditional on \(D=1\). Write \(a,d,c\) for the common forecast masses of quiet, one-sided and both. A tree produces \(u=\sigma(\operatorname{logit}s+b)\) from the original base and gives the four states probabilities \((a,du,d(1-u),c)\). On a complete pair the negative log score is

\[
 -\log q_J + D[-Y\log u-(1-Y)\log(1-u)] .
\]

On concordant pairs the second term is defined to be zero. Between any two trees with the same original \(q_J\), the first term cancels on every pair, before taking an expectation. Both arms must use the same complete-pair mask. Conditional loss **per discordant pair** divides the conditional sum by the number of discordant complete pairs, when positive. Joint gain **per intended hour** divides the same numerator by the full intended grid. The two units can differ markedly. With no discordant pairs the first denominator vanishes and the unnormalized direction gain is exactly zero.

At inputs \(x\), let the true aggregate be \(t_J\), let \(d_*=t_D\), and let \(u_*\) be the true north probability on discordance. Subtracting the Bayes joint risk gives

\[
 D_{\rm KL}(t_{\rm joint}\Vert q_{\rm tree})
 =D_{\rm KL}(t_J\Vert q_J)+d_*D_{\rm KL}(\mathrm{Bern}(u_*)\Vert\mathrm{Bern}(u)).
\]

The weight is the **true** discordance probability, even if the model's \(d\) is wrong. A learner given additional leaf information can reduce only the second term. In the unrestricted conditional class its maximum entropy reduction is the probability of discordance times the conditional mutual information between that new information and the side, given the old information and discordance. On a variable-offset base and finite grid the realizable improvement includes differences in approximation error. [Finite-grid gain and hidden-interaction proof](SPLITS.md)

On the registered volume shift the aggregate term is **5.97540 nats per 64 hours**. The unchanged direction at the unedited root already minimizes conditional loss. A fully informed direction tree alone therefore leaves that aggregate excess. This reasoning also applies to the fixed stump bank: mixing joint probabilities with a common aggregate preserves that aggregate.

## Marginal scoring gives discordance a different weight

For north and south let the forecasts be \(m_N=c+du,\ m_S=c+d(1-u)\) with true marginal probabilities \(t_N,t_S\). The composite criterion averages their two Bernoulli log losses. Its excess over predicting the true marginal pair is half the sum of the two corresponding Bernoulli KL divergences, requiring only the two true conditional marginals. Coarsening a four-state law to either binary outcome cannot increase KL. This follows by applying the log-sum inequality to the two disjoint state sets for each binary value. Averaging therefore bounds composite excess by joint excess when both use the same true joint comparator. This inequality does not order arbitrary competing forecasts.

The derivative of expected composite loss with respect to \(u\) is

\[
 \frac d2\left[\frac{m_N-t_N}{m_N(1-m_N)}
             -\frac{m_S-t_S}{m_S(1-m_S)}\right].
\]

With the correct aggregate, both joint and marginal scores minimize at \(u_*\) for an unrestricted predictor at a single input. At this optimum their local curvatures in the leaf's logit offset have ratio

\[
 \frac{I_{\rm marg}}{I_{\rm joint}}
  =\frac{d\,u_*(1-u_*)}{2}
     \left[\frac{1}{m_N(1-m_N)}+\frac{1}{m_S(1-m_S)}\right],\qquad
 I_{\rm joint}=d\,u_*(1-u_*).
\]

To obtain the ratio, use \(du/db=u(1-u)\) and the usual Bernoulli curvature in each marginal probability at truth. Coarsening gives a ratio at most one. If \(c\) and \(a\) stay bounded away from zero while \(d\) shrinks, joint curvature is of order \(d\) and marginal curvature is of order \(d^2\) for interior \(u_*\). At \(c=.495,d=.01,u_*=.6\) the two curvatures are .0024 and .00002304 per hour. These are local expected log-score curvatures; the marginal score's variance under paired dependence is a separate quantity.

Even with the correct aggregate, two restricted forecasts can reverse order. Take two equally frequent cells with \((c,d,u_*)=(.475,.05,.55)\) and \((.1,.8,.65)\). The common base is true. Predictor 1 adds a +1 logit error in the first cell only. Predictor 2 adds +.125 in the second cell only. Their per-hour excesses are respectively **.0028823 versus .0007017** on joint loss and **.0001196 versus .0005365** on average marginal loss. The two comparisons pay different prices for directional error in a rarely discordant cell.

With a misspecified aggregate, setting \(u=u_*\) need not zero the marginal derivative even pointwise. In the controlled volume-only example, an \(H\) split with offsets \(+.125\) on \(H=-1\) and zero on \(H=+1\) improves average marginal loss, while the conditional objective stays at offset zero in both leaves. Correlated direction outcomes and incomplete pairs add further conditions for interpreting a marginal-score threshold probabilistically. [Fresh validation proof and scarcity fixtures](EVIDENCE.md)

## What an accepted split has beaten

Fix the other leaves. On the ranking history let \(P\) be the old parent coefficient, \(R\) the best refit of that unsplit parent, and \(S\) the two fitted children. The current coefficient is available to \(R\), and both children can copy any single coefficient. On raw fitting loss this yields \(L(S)\le L(R)\le L(P)\) when both children are eligible. The observed improvement over the old parent separates into \(L(P)-L(R)\) from recalibration and \(L(R)-L(S)\) from allowing different children. Rounded ranking can discard a strict raw improvement. The four fresh releases test \(S\) against the actual \(P\). A comparison with the frozen \(R\) on those same original panels measures how the split performed beyond recalibration.

For an explicit case, use \(s=.5\), an old zero offset, one eligible predicate, and 16 discordant training pairs per child. North occurs on 14 left and 10 right pairs. The fitted parent offset is +1 and the children fit +1.5 and +.5 on the registered grid. Splitting saves **1.21653 historical nats** beyond refitting. On the fresh 64-hour panel let 32 right-child hours be discordant, with 24 north-only and eight south-only, and let the other 32 hours be concordant. The split beats the old root by **3.01025 nats**, crossing \(\log 10\). It loses **1.14609 nats** to the independently frozen refitted parent. The same first service panel could repeat these counts. [Direct finite example](check_scores.py)
