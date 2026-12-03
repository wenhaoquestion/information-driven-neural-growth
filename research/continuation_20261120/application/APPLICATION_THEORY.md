# When an hourly demand predictor earns a new branch

The model forecasts the probability of **at least 200 rentals in the coming recorded hour**. One leaf predicts one Bernoulli probability. A leaf grows when a pair of candidate child predictors has saved enough cumulative log loss to pay for estimating two rates, trying several predicates, and monitoring the stream repeatedly. The resulting tree has at most 32 leaves. Its statistical guarantee concerns splitting leaves with a truly constant conditional event rate. Its predictive performance on demand data is measured separately. [Benchmark design](DESIGN.md) · [Model](model.py) · [Forecast-time predicates](features.py)

## What the tree learns on each hour

Before outcome \(Y_t\in\{0,1\}\) is revealed, the available covariates determine the active leaf and all \(J\) binary candidate predicates there. The benchmark has \(J=45\) fixed predicates. The latest count can be used only when the preceding hour has finished and its total is available. Each hour follows forecast, reveal, update, then possible promotion. Calculations below use natural logarithms.

A leaf with \(k\) positives in \(n\) prediction observations issues the Jeffreys, or Krichevsky–Trofimov (KT), probability \((k+1/2)/(n+1)\). Each candidate \(j\) also maintains two **fresh** KT predictors, one on each side of its predicate, from the first visit after this leaf's birth. If \(k_b\) positives occur in \(n_b\) visits on side \(b\), the sequential probability assigned to that side's observed ordered labels is

\[
 Q(k_b,n_b)=\frac{\mathrm B(k_b+1/2,n_b-k_b+1/2)}{\mathrm B(1/2,1/2)}.
\]

The product of successive KT predictions equals this integral. It includes no binomial coefficient since the data consist of an ordered sequence of labels. The two sides use independent beta priors in this calculation. Their visit counts or branches need no independence assumption. This use of a universal binary sequence predictor follows classical KT coding. [Willems, Shtarkov and Tjalkens, *The Context-Tree Weighting Method*, §III](https://www.cs.cmu.edu/~aarti/Class/10704_Fall16/CTW.pdf)

With \(k=k_0+k_1,\ n=n_0+n_1\), define the best retrospective constant likelihood on these same fresh visits by \(L^*(k,n)=(k/n)^k(1-k/n)^{n-k}\), with \(0^0=1\) and \(L^*(0,0)=1\). The candidate's split statistic and threshold are

\[
 E_{v,j}=\frac{Q(k_0,n_0)Q(k_1,n_1)}{L^*(k,n)},\qquad
 \log E_{v,j}\ \ge\ \log(J/\alpha_v),\qquad
 \alpha_v=\frac{0.05}{2^d(d+1)(d+2)}
\]

for a leaf at depth \(d\). With fewer than 32 live leaves and at least 16 visits on each side, the largest eligible score can trigger promotion. The two new leaves inherit the winning shadows' counts **for the predictions they issue**. Both start their own tests at zero, so a label used to select a parent split is never reused as post-birth evidence for a child split. A newly born parent's operational probability can therefore differ from the fitted constant used in its own split test. [Update and state initialization](model.py)

## An infinite-horizon guarantee for false splits

**Theorem.** With probability at least \(0.95\), no truly constant leaf is ever split, over the entire growth history, under the following definition of constancy. Conditional on the history at a leaf's birth, suppose a number \(p_v\in[0,1]\) exists such that at every subsequent active visit the probability of a positive outcome, given the full past **and all current forecast-time information**, equals \(p_v\). The claim applies to addresses and birth histories satisfying that conditional null. Other parts of the tree may have different and time-varying rates. A node is created at most once at its binary address.

**Proof.** Fix a birth history satisfying this null, one candidate and its constant \(p_v\). On active visits, divide the shadow's sequential predictive probability of the observed label by its probability under \(p_v\). The product \(M_t\) starts at 1. Before the response, its next shadow distribution and visit indicator are known. For \(0<p_v<1\), the conditional expectation of each factor equals the sum of the shadow probabilities, hence 1. For \(p_v=0,1\), define the ratio on the null's support, where the corresponding sum is at most 1. At other hours, and after that leaf ceases to test, use factor 1. Thus \(M_t\) is a nonnegative supermartingale under that conditional law. The denominator \(L^*\) dominates the likelihood at \(p_v\) at every prefix, so \(E_{v,j}\le M_t\) on the null support. This domination is sufficient even though \(E_{v,j}\) itself need not be a martingale. Ville's maximal inequality bounds the probability of ever crossing \(J/\alpha_v\) by \(\alpha_v/J\). [Ramdas, Ruf, Larsson and Koolen, *Admissible Anytime-Valid Sequential Inference*](https://arxiv.org/abs/2009.03167)

A union bound covers all \(J\) candidates, including future choice of the largest eligible score, at cost \(\alpha_v\). Integrate the conditional bound over birth histories on which the null holds, treating uncreated addresses as having no split event. There are at most \(2^d\) addresses at depth \(d\), even though their eventual predicates are selected from data. Consequently the probability of any false split is at most

\[
 \sum_{d\ge0}2^d\alpha_v
 =0.05\sum_{d\ge0}\left(\frac1{d+1}-\frac1{d+2}\right)=0.05.
\]

The allocation covers adaptive birth times, choice of feature order along a path, arbitrarily many checks, and candidate correlations. The support minimum and leaf cap can only reduce promotions. This is a guarantee on genuinely constant conditional laws. A flat annual average can coexist with strongly time-varying conditional risks. On a nonconstant leaf the theorem gives no bound on the chance of choosing a suboptimal predicate, or on whether the improvement persists after a distribution shift. Searching new thresholds against the same labels or restarting tests at an address would require accounting for those additional tests. The proof uses exact scores. The implementation evaluates logs in floating point.

## How much predictive information pays for a split?

Let \(B\) be the candidate's binary routing decision on the leaf visits. Write \(\widehat I(B;Y)\) for empirical mutual information from its \(2\times2\) table, with \(h\) denoting binary entropy. For every observed sequence,

\[
\log E_{v,j}
 = n\widehat I(B;Y)-\sum_{b=0}^1 R(k_b,n_b),
\qquad R(k,n)=\log\!\frac{L^*(k,n)}{Q(k,n)}\ge0.
\]

Indeed the two fitted child constants gain exactly \(n\widehat I\) nats over one fitted constant. Using their sequential KT probabilities charges the two observed redundancies. When both branches have observations,

\[
0\le R(k_0,n_0)+R(k_1,n_1)\le \log(4\sqrt{n_0n_1})\le\log(2n).
\]

For a proof of the uniform redundancy bound, let \(A_m(k)=L^*(k,m)/Q(k,m)\). The beta recurrence gives \(A_m(k+1)/A_m(k)=f(k)/f(m-k-1)\), where \(f(x)=(1+1/x)^x(x+1)/(x+1/2)\), \(f(0)=2\). Its logarithmic derivative on \(x>0\) is \(\log(1+1/x)-1/(x+1/2)>0\), by strict convexity of \(1/u\) integrated over \([x,x+1]\). Symmetry now puts the maximum at \(k=0,m\). There \(A_m=4^m/\binom{2m}{m}\le2\sqrt m\) for \(m\ge1\), as follows by induction. The reciprocal starts at \(1/2\) for \(m=1\), and its successive ratio \((2m+1)/(2m+2)\) is at least \(\sqrt{m/(m+1)}\). An empty child has zero redundancy.

Thus a crossing requires \(n\widehat I\ge\log(J/\alpha_v)\), and \(n\widehat I\ge\log(J/\alpha_v)+\log(2n)\) suffices for a candidate with enough visits while growth is allowed. At the root the benchmark threshold is \(\ln(1800)\approx7.50\) nats. For an illustrative table, suppose one side has 10 positive outcomes in 50 visits and the other has 40 in 50. The fitted gain is \(100[\ln2-h(0.2)]\approx19.27\) nats and the total KT charge is at most \(\ln200\approx5.30\). That table clears the root threshold. These are hypothetical counts. They show how the decision can be checked using one logged contingency table.

### Power, visit frequency and an interaction the model misses

If a still-eligible leaf receives arbitrarily many visits, both branch proportions converge to positive limits, and the four empirical cell frequencies converge to a law with \(I(B;Y)>0\), its log evidence grows as \(nI(B;Y)+o(n)\). Its threshold is fixed at birth, so some promotion must occur eventually if a growth slot remains available and checking continues. This reasoning needs convergence only along visits to that leaf. A rare context may receive too few visits, and another candidate can win first.

A finite-sample version is available for a prospective IID stream of visits to a fixed leaf. Let \(\pi_{\min}\) be the smaller branch probability and \(I>0\) its population information. Choose \(0<\varepsilon<\min(1/2,\pi_{\min}/2)\) such that \(3h(\varepsilon)+\varepsilon\ln3\le I/2\). At a fixed \(n\), the empirical four-cell law is within total variation \(\varepsilon\) of its target with probability at least \(1-8e^{-n\varepsilon^2/2}\), by scalar Hoeffding bounds on the four coordinates. On this event, the changes in both marginal entropies and joint entropy total at most \(3h(\varepsilon)+\varepsilon\ln3\). To see the entropy bound, couple two categorical variables with mismatch probability equal to their total variation. Each conditional entropy is bounded by the entropy of the mismatch indicator plus its probability times the log of the number of alternative symbols. Thus \(\widehat I\ge I/2\). If \(n\ge32/\pi_{\min}\) and \(nI/2\ge\log(J/\alpha_v)+\log(2n)\), the support and evidence gates are satisfied on this event. This bounds the chance of a promotion by \(n\) eligible visits assuming continuous access to a growth slot. The IID calculation is a power result for that hypothetical stream. Hourly demand may be serially dependent, and visits to adaptively selected leaves can be biased.

There is an exact failure mode for interactions. Suppose inputs are two independent fair bits, outcomes are their XOR, and the only candidates are the two individual bits. Either bit by itself is independent of the outcome. Together they determine it exactly. For each candidate the unlimited unsplit root stream in its own bit and \(Y\) has the IID independent fair-coin law. Its crossing probability is therefore at most \(\alpha_{\rm root}/2\) using that reduced stream. A union bound shows that the probability of **ever producing the first split is at most \(0.025\)**. An interaction predicate could reveal this signal. This calculation concerns the specified two-predicate menu. The joint-covariate constant null in the earlier theorem is false for XOR.

## A pathwise log-loss guard and the cost of running it

For each scored segment, give the adaptive tree \(T\) and a supplied online baseline \(L\) initial weights \(1/2\) each. Issue the weighted probability, then multiply each current weight by that model's probability of the revealed outcome and renormalize. The component forecasts can change after every outcome. Writing \(Q_T(y_{1:n})\) and \(Q_L(y_{1:n})\) for the products of their causal probabilities along the realized covariate path, sequential cancellation gives

\[
 Q_{\rm mix}(y_{1:n})=\tfrac12Q_T(y_{1:n})+\tfrac12Q_L(y_{1:n}),
 \qquad
 L_{\rm mix}(1:n)\le\min\{L_T(1:n),L_L(1:n)\}+\ln2 .
\]

This holds on every prefix, for every realized outcome stream, without any stationarity or constant-leaf assumption. The weights start equal and update after every scored observation. If weights are reset at \(S\) segment starts, add \(\ln2\) separately for each segment. The benchmark resets them once at the beginning of its scored year. The comparison is to the exact forecast paths used by the mixture, and covers cumulative binary log loss. Accuracy at a probability cutoff, calibration, counts of rentals, and month-by-month regret with no monthly weight reset have separate interpretations. [Evaluation protocol](DESIGN.md)

On one routed visit before the cap, growth maintains four counters and one log probability per predicate at that leaf, updating a single child of each shadow. Inference traverses one path and reads one leaf prediction. Updating shadows costs \(O(J)\) count/log operations in addition to routing and feature processing. At most 32 leaves hold shadows. Counters grow in bit length with the number of visits. The guard additionally requires the baseline's forecast and update, while the evidence score prices log loss and multiple testing. Actual work, runtime, and forecasting gains are measured by the benchmark.
