# What the delayed two-expert mixture guarantees

On the valid rows of every issue prefix, the registered lane mixture loses at most **\(dM\log 2\) nats above the better of the original reference and proposal streams**. For 64-row panels this is 44.36142 nats with one-block release and 88.72284 with two-block release. With the public cap of 1,488 it is 1,031.40300 and 2,062.80601 nats. The primary reservation wrapper makes a different commitment, 3.2 or 74.4 nats above the reference for every completion at its primary allowance. [Registration](../BRIEF.md) · [Reproducible finite checks](check_mixture.py)

## A bound for the forecast issued to each row

Let \(j\in\{r,p\}\) index the two original expert streams. Their corrections and bases can change using the information available at each issue. Panel \(t\) has \(m_t\le M\) valid rows, and \(L_{jt}\) is expert \(j\)'s summed natural-log loss on its original probabilities for these rows. For \(t\) in lane \(l=t\bmod d\), write \(S_{jl}\) for that expert's cumulative valid loss on prior issues in the lane. The previous issue in that lane reaches first release before the next issue. Thus issue weights are
\[
 w_{jl}=\frac{\pi_j\exp(-S_{jl}/M)}{Z_l},\qquad
 Z_l=\sum_j\pi_j\exp(-S_{jl}/M),\qquad \pi_r=\pi_p=1/2.
\]
The probability sent on each row is \(w_{rl}r_i+w_{pl}p_i\). The reference and proposal are each evaluated on the same issue and features. Updated weights apply only to subsequent issues on the appropriate lane.

For each valid row let \(a_{ij}\) be expert \(j\)'s assigned probability of its realized binary label. Add \(M-m_t\) unit factors. Generalized Hölder gives
\[
 \sum_j w_{jl}\Big(\prod_i a_{ij}\Big)^{1/M}
    \le \prod_i\Big(\sum_jw_{jl}a_{ij}\Big)^{1/M}.
\]
After taking logs, the mixture's actual summed row loss obeys
\[
 L_{{\rm mix},t}\le-M\log\sum_jw_{jl}e^{-L_{jt}/M}
             =-M\log(Z_l^{\rm after}/Z_l^{\rm before}).
\]
An empty release changes neither loss nor weights. With \(S_{jl}\) now extended to the end of the prefix, summation within each lane yields the sharper bound
\[
 \sum_tL_{{\rm mix},t}\le
 \sum_l\bigg[\min(S_{rl},S_{pl})+
 M\log\frac{2}{1+\exp(-|S_{rl}-S_{pl}|/M)}\bigg]
 \le \min_j\sum_l S_{jl}+dM\log2.
\]
The first expression also compares with a different best expert on each lane. A lane whose two cumulative losses tie has zero allowance above that tied loss. Dividing throughout by \(M\) gives the guarantee in units of fixed-cap averaged panel loss. Dividing by the number of actual valid rows instead gives a per-valid-row bound for the whole prefix whenever that total is positive. Reweighting by a different reciprocal valid count at each release would change the cumulative objective.

The inequality is deterministic in the original scores and validity masks. It allows correlated rows or directions and does not require either expert to be calibrated. In a stochastic interpretation, if a comparator gives the true conditional Bernoulli probability on every valid row given issue information and validity, the mixture’s expected loss above that comparator equals the sum of expected valid-row Bernoulli KL divergences. This sum is bounded by the comparator allowance. For a general data-generating law, each comparator has its own conditional excess over Bayes. The guarantee prices the additional loss over an available comparator. The weights use fractional likelihoods of the realized labels and need no latent assumption that one expert generated the data.

The same algebra prices a different prior without fitting an additional study arm. To obtain a valid-row allowance of \(B\) against the reference, a sufficient reference prior is \(\pi_r=\exp[-B/(dM)]\). At \(B=.05M,d=2\) this leaves the proposal only .0246901 prior mass. For \(M=64\) its allowance against the proposal becomes \(128\log(1/.0246901)=473.77\) nats. This calculation describes the tradeoff in the batch comparator. The registered comparator uses equal priors, and permanently missing outcomes still have the scope described below.

**Pending and permanently missing outcomes.** At a prefix, its last issue on each lane may still be unresolved. Its eventual score can be appended to the proof because no subsequent issue in that lane has used a weight based on it. The bound holds on the final eligible rows of the prefix. If that last panel has not influenced a later issue on the lane, it may also be scored at arbitrary hypothetical labels for the purpose of that prefix. In contrast, once a permanently missing row has contributed zero to an actual update, filling it later would produce a different weight path. As an example, fix two success probabilities \(2/3,1/3\) and give the mixture five 64-row panels with no valid labels, starting from equal weights. Actual weights stay equal. Filling every unobserved outcome with a success while holding the issued probabilities fixed gives excess \(320\log(4/3)=92.05826\) nats above the first expert, already exceeding the delay-two allowance of 88.72284. This example concerns the scope of the mixture rule. [Comparison with other batch updates](../../round_05/theory/DELAYED_COMPARATOR.md)

## Tightness and what breaks the bound

Take two fixed success probabilities \(a=2/3\), \(b=1/3\). They can be formed from opposite bounded logits \(\pm\log2\). The following examples test the aggregation rule on specified expert streams. Any common initial prefix can precede the examples without changing the odds or their excesses.

* **The constant is sharp.** Give each lane \(k\) full panels of successes. Identical rows make Hölder an equality. Excess above the first expert is exactly \(dM\log[2/(1+2^{-k})]\). With \(k=20,d=2,M=64\) it is 88.72272 nats. Increasing \(k\) approaches the full allowance using interior probabilities.
* **The update exponent matters.** On each lane repeat a full panel of successes followed by a full panel of failures. For likelihood exponent \(\eta\) on summed panel loss, the odds favoring the first expert after the successes are \(K=(a/b)^{\eta M}\), and return to one after the failures. The mixture's excess over either expert for each pair of panels is
  \[
  M\log\frac{2ab(1+K)}{a+Kb}.
  \]
  For \(a+b=1\) and \(a>b\), this is positive exactly when \(\eta M>1\). At \(M=64\), ordinary summed likelihood (\(\eta=1\)) loses **18.41165 nats every two panels per lane**, whereas \(\eta=1/M\) has zero excess over either expert on each complete cycle. Any larger exponent can incur linear regret. Smaller exponents give the Hölder bound as well, with an allowance of \(d\log2/\eta\), by concavity of the fractional power.
* **The delay matters even with the correct exponent.** At delay two, run a single shared posterior using all outcomes that have arrived, still dividing by \(M\). Repeat three full success panels followed by three full failure panels. From the second cycle on, the six assigned realized-label probabilities per row are \(5/9,1/2,5/9,2/5,10/27,2/5\). Either fixed expert assigns product \((2/9)^3\) per cycle, which exceeds the mixture’s product by a factor \(6/5\). Excess grows by **\(M\log(6/5)=11.66858\) nats** every six 64-row panels. Keeping the two prescribed lanes restores telescoping.

**Worst case for any forecaster with batch feedback.** The same constant is minimax if arbitrary within-panel and cross-panel dependence is permitted. Choose one of the two probabilities \(2/3,1/3\) by fair coin. For each group of \(d\) consecutive full panels draw one Bernoulli bit from the chosen expert and repeat it across all \(dM\) rows. Use fixed inputs throughout. The current bit first arrives after the group’s last issue. Even a forecaster given all previous groups and the two possible laws must pay at least \(dM\) times the predictive entropy per new bit in expected marginal log loss. Relative to the true fixed expert, summing the excess for \(k\) groups gives \(dM I(J;Y_1,\ldots,Y_k)\), where \(J\) is the hidden expert. The chain rule gives this identity, and the sample mean distinguishes the two expert probabilities as \(k\) grows. The information tends to \(\log2\). The best fixed expert in hindsight can only lower the comparator loss, so the prior average also lower-bounds worst-case regret against it. At \(M=64,d=2,k=96\) an exact binomial sum gives **88.58101 nats** versus the upper bound of 88.72284. This lower bound uses repeated outcomes and a hidden-expert experiment distinct from the registered IID streams.

The fair implementation keeps both complete predictors running and uses their original outputs, including the proposal's unblended ranking, shadows and decisions. The mixing layer needs one log-odds value per lane. At issue it converts that value to one panel-wide weight and forms one weighted probability per intended row. At release it adds \((L_{rt}-L_{pt})/M\) to the original lane's proposal log odds. Scoring requires the two original assigned probabilities on each valid row, or sufficient original data to reconstruct them. Pending storage or reconstruction and both experts' costs remain part of the comparison. Independent evaluators can reuse identical expert streams across wrappers while charging each standalone predictor for both ingredients. [Controlled comparison protocol](../prototype/PROTOCOL.md)

~~~sh
python3 -B research/growth_coordination_20261120/round_18/theory/check_mixture.py
~~~
