# What sparse exploration can miss

The registered ceiling charges a five-offset prediction and a selected-side update separately. The feature vector and label are available to the program. An information lower bound that charges for *seeing each coordinate* needs an additional access assumption. The resident/challenger schedule itself also implies a concrete obstruction, even when all bits are supplied to its API. [Resource contract](../BRIEF.md) · [Model interface](../prototype/API.md)

## A hidden coordinate

Use a single fixed route and base \(1/2\). Choose \(H\) uniformly among \(J\) features, independently of the common warm history. On each deployment visit draw \(J\) independent fair bits. The label equals \(X_H\) with probability \(r>1/2\), and equals its opposite otherwise, with independent noise across visits. The oracle knows \(H,r\) and reads \(X_H\) before prediction. Its expected loss is \(h(r)\), with \(h\) binary entropy in nats. The cost of lacking the informative current bit is \(I=\log2-h(r)>0\).

**Ex ante coordinate access.** Suppose a learner reads at most \(k\) coordinates per visit, selected before the current inputs or label are observed using only its warm state, past queried bits, past labels and private randomness. It may store and compute arbitrarily on those observations. All labels arrive after forecasting. Unqueried coordinates and informative side channels are inaccessible. Let \(\tau\) be the first visit on which it requests \(H\). Couple to a null stream with independent fair labels. Until the first request for \(H\), the entire observed transcript has its null law. If \(U_t\) is the set of distinct features requested by the null policy through \(t\), averaging over \(H\) gives

\[
 \Pr(\tau>t)=1-\mathbb E_0|U_t|/J\ \ge (1-kt/J)_+ .
\]

Nonrepeating blocks of coordinates achieve equality in this **coverage** bound. On \(\tau>t\) the unobserved \(X_H\) is still a fair independent current bit, so predicting \(Y\) costs at least \(\log2\) in conditional expectation. On other visits expected excess against the oracle is nonnegative by propriety of log loss. Consequently

\[
 \mathbb E[L_{\rm sparse}(T)-L_{\rm oracle}(T)]
 \ \ge\ I\sum_{t=1}^T (1-kt/J)_+ .
\]

The average is over the hidden index, stream and policy randomness, so some index incurs at least this much expected loss. First contact need not reveal which feature matters.

**Signal strength and reliable discovery.** For \(1/2<r<1\), let \(N_h\) count queries of feature \(h\). By the conditional KL chain rule, the null-to-alternative divergence of the entire transcript through \(T\) is \(\mathbb E_0 N_h\,D(1/2\Vert r)\). Conditional on the query set and observed bits, only a request for \(h\) changes the label distribution under alternative \(h\). A discovery declaration with null probability at most \(\alpha\) and probability at least \(1-\beta>\alpha\) for every hidden index must therefore satisfy

\[
 T\ \ge\ \frac{J}{k}\,\frac{D(\alpha\Vert1-\beta)}{D(1/2\Vert r)} .
\]

Apply data processing to the declaration event for each alternative and sum \(\sum_h\mathbb E_0 N_h\le kT\). This is a testing lower bound under the stated access rule. The registered review margin \(\log10\) by itself supplies no such false-declaration guarantee.

## A bound for the four-slot schedule

Assume \(k=4<J\). The registered adaptive policy serves three residents and spends its fourth candidate evaluation/update on a challenger outside the forecast mixture. On a given route residents can change only after each block of \(B=64\) labeled visits. At visit \(t\), membership in the served set requires initial residency or selection from a *completed* challenger block. Before the first such contact with \(H\), the resident and reviewed-challenger predictions, scores and choices have their null law in this example. A challenger can first affect residency on the next visit after its review. Thus the probability that \(H\) is resident at \(t\) is at most

\[
 \min\{1,(3+\lfloor(t-1)/B\rfloor)/J\}.
\]

When \(H\) is absent from the resident mixture, its fresh bit is independent of the served forecast given the past and \(H\), even if an unserved challenger evaluates it. The expected excess loss is bounded below by \(I\sum_{t=1}^T[1-(3+\lfloor(t-1)/B\rfloor)/J]_+\). This second proof uses the implemented forecast, which excludes the last component, and the review, which can admit that challenger after the block. The single route and constant base convey no information about the hidden bit. [Sparse forecast and review](../prototype/cost_bank.py)

For \(J=16,\ r=\sigma(1)\), and \(T=3072\), the sum is \(64(13+\cdots+1)/16=364\), giving **40.38364 expected nats over the oracle**. To compare with the actual full-bank predictor, take a four-row warm history in which every feature has values \(0,0,1,1\) and the labels are \(0,1,0,1\). Every side sees one failure and one success. Its warmed mass on each of the offsets \(+1,-1\) is \(w=\cosh(1/2)^{-2}/\sum_{g=-2}^2\cosh(g/2)^{-2}=0.23043763\). The correct candidate and its signed offset pair retain mass \(w^2/(2J)\) at commissioning. The full-bank Bayesian mixture therefore incurs at most \(\log(2J/w^2)=6.40129\) extra nats against the oracle on **every prefix**. The adaptive policy's expected excess over the full bank is at least **33.98236 nats**, or **0.01106 per visit**, on this construction. This is a distinct source from the registered 384-warm-visit simulation. [Full-bank prior and updates](../../round_03/checks/fixed_bank.py)

## Which fixed comparison is fair?

The fixed top-four comparator can spend all four evaluations and updates on served candidates learned from the same warm data. For any fixed subset \(S\) of size \(k\) chosen independently of \(H\), \(\Pr(H\notin S)=1-k/J\) and its expected oracle excess is at least \(TI(1-k/J)\). A fixed subset that already knows \(H\) gets a different information budget. If warm evidence identifies \(H\) probabilistically, use its actual posterior mass outside \(S\). A fixed architecture with a changing query schedule can explore; the static-subset bound concerns fixed membership. Matching forecast and update units does not equalize retained state, ranking, baseline feature computation, review arithmetic, latency or mixture work.

If an unrestricted learner sees every coordinate and label, it can calculate \(J\) running correlations at a cost of \(J\) scalar updates per labeled row without calling a five-offset expert update. It can also evaluate a Bayesian mixture over the \(J\) known-\(r\) single-feature laws for a pathwise oracle overhead of at most \(\log J\), paying to score and retain those hypotheses. Applying the hidden-read lower bound to those learners would charge for a resource the observations do not withhold. The registered sparse policy can be assessed by its actual dependencies and measured costs.
