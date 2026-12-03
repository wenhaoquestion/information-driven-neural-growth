# When two calibration offsets earn a split

A node can correct a common bias in the incoming forecast while remaining a single leaf. The proposed split test asks whether two branch-specific corrections have earned their complexity allowance against the strongest common correction in the null model.

### Predict and test

At each visit, record the incoming probability \(0<b_t<1\) and every candidate branch bit before observing \(Y_t\). For \(g\in G=\{-2,-1,0,1,2\}\), let \(q_t(g)=\operatorname{logistic}(\operatorname{logit}b_t+g)\) and \(f_t(g)=q_t(g)^{Y_t}[1-q_t(g)]^{1-Y_t}\). With uniform prior weights on \(G\), the unsplit leaf forecasts \(\sum_g w_{t-1}(g)q_t(g)\) and, after the outcome, updates \(w_t(g)\propto w_{t-1}(g)f_t(g)\). Use the recorded **incoming** \(b_t\) for both sides of every comparison. The served probability includes this node's own calibration step.

For candidate \(j\), side \(u\in\{0,1\}\), let \(\ell_{j,u}(g)=\sum_{t:B_{tj}=u}\ln f_t(g)\) accumulate over visits since birth, and \(\ell(g)=\sum_u\ell_{j,u}(g)\). Define

\[
 S_j=\sum_{u=0}^1\ln\left(\tfrac15\sum_{g\in G} e^{\ell_{j,u}(g)}\right)
       -\max_{g\in G}\ell(g).
\]

Promote the largest eligible score if \(S_j\ge\ln(J/\alpha_v)\), both sides have at least 16 observations, and a slot is available under the 32-leaf cap. At depth \(d\), set \(\alpha_v=0.05/[2^d(d+1)(d+2)]\). Begin each new node's tests with fresh data and uniform shadow weights. The branch memories used to issue forecasts may be inherited. The common Bayesian predictor's own cumulative log loss exceeds the best common grid member's by at most \(\ln5\) on a fresh sequence. The **test denominator** uses the best common likelihood itself.

### False splits and their interpretation

Suppose that on a leaf's eligible visits the true conditional success probability, given the full past and the current covariates, is \(q_t(g_*)\) for some single \(g_*\in G\) fixed at birth. Conditional on the birth history, the product of the two sides' Bayesian marginal likelihoods is the product of successive normalized predictable probabilities. Dividing it by \(\prod_t f_t(g_*)\) produces a nonnegative unit-initial martingale, with factor 1 outside active visits. The denominator used in \(S_j\) dominates \(\prod_t f_t(g_*)\) at every prefix. Ville's inequality therefore gives \(\Pr\{\sup_t S_j\ge\ln(J/\alpha_v)\}\le\alpha_v/J\) on that null. Summing over candidates, then over at most \(2^d\) binary addresses at each depth, costs \(\sum_d2^d\alpha_v=0.05\). Thus the chance of **ever** promoting any truly shared-offset leaf is at most 5%, including adaptively chosen node births, winners and monitoring times. The root alone receives 2.5%. This statement concerns a fixed conditional calibration law on a node's visits. Time-varying common bias can still correlate with routing bits. [Background on the sequential testing argument](../APPLICATION_THEORY.md)

Let \(D_j=\sum_u\max_g\ell_{j,u}(g)-\max_g\ell(g)\), the observed gain from fitting two grid offsets. Each uniform five-point mixture lies between its maximum likelihood divided by five and that maximum. Hence

\[
 D_j-2\ln5\le S_j\le D_j .
\]

A crossing certifies realized log-likelihood gain \(D_j\ge\ln(J/\alpha_v)\) over the best common grid correction. A gain of \(\ln(J/\alpha_v)+2\ln5\) suffices on an eligible candidate. On a non-null leaf the winning split's future value and the source of the association require forecast evaluation.

The earlier residual test compares against the incoming forecast with offset zero. For example, take \(b_t=1/2\), independent Bernoulli outcomes with probability \(\operatorname{logistic}(1)\), and an alternating branch bit. Both sides share exactly the same correction \(+1\). The two-branch mixture assigns the shared pair \((1,1)\) prior mass \(1/25\). Against the zero-offset denominator its log evidence therefore grows at least as \(n\,\mathrm{kl}(\operatorname{logistic}(1)\|1/2)+o(n)\) almost surely. A promotion under that earlier rule can be explained entirely by common miscalibration. [Earlier residual design](../residual/DESIGN.md)

### Covering a continuum of shared offsets

For a null \(g_*\in[-2,2]\), retain the same five-point alternatives and use a separate null grid \(H\) containing both endpoints with maximum adjacent spacing \(h\). Replace the subtracted denominator term by \(\max_{g\in H}\ell(g)+nh^2/32\). Indeed \(\ell'(\theta)=\sum_t(Y_t-q_t(\theta))\) and \(-n/4\le\ell''(\theta)=-\sum_t q_t(\theta)[1-q_t(\theta)]\le0\). A boundary maximum is on the grid. An interior maximum has zero derivative and a grid point within \(h/2\), so its loss on rounding is at most \((n/8)(h/2)^2=nh^2/32\). This upper envelope dominates every true null likelihood on the interval in log units, preserving the same anytime 5% guarantee. Include \(G\) in \(H\) to ensure the enlarged denominator always dominates the original grid maximum. A fixed spacing incurs an explicit \(h^2/32\) allowance per visit. Calibration offsets outside the interval or varying during a leaf's life require a different null model. The five alternative offsets also limit which branch corrections can accumulate evidence.
