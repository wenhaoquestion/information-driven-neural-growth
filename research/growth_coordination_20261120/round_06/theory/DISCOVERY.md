# Paying for discovery under the four-candidate cap

**Finite result.** On the one-route source below, in 4,096 labeled deployment visits, the implemented three-resident/one-probe rule has at least **249.36 nats lower expected loss** than any precommitted four-feature subset with access only to those feature values and the common baseline. Yet its expected loss is at least **4.81 nats higher** than the actual 16-feature fixed bank. This latter gap is at least 0.001174 nats per visit, above the lead's descriptive 0.001 tolerance. Both conclusions charge every discovery visit. The first concerns an equal candidate-work budget. The second measures the cost in predictions of using less candidate work. [Contract and counters](COST_CONTRACT.md) · [Algorithm](../prototype/cost_bank.py) · [Numerical certificate](check_guarantee.py)

## Assumptions and comparators

* Use the original five-offset heads, baseline 0.5, one fixed route, \(J=16\) candidate bits, \(B=4\) slots, blocks of \(m=64\), margin \(\log10\), and \(N=4096\). The warm joint history is fixed, independent of the future signal identity, with 256 balanced labels and exactly 128 balanced labels on each side of every candidate. All policies start with the same warm input. The implementation ranks from those data. The proof works with any such warm ranking.
* At the start of deployment pick \(H\) uniformly from the 16 indices. On every fresh visit generate 16 independent fair bits. The label matches bit \(H\) with probability \(p=\sigma(2)\), independently across visits. Given the past it is marginally fair. With \(h\) denoting binary entropy in nats, knowing the signal yields \(I=\log2-h(p)=0.3278133255\) nats of information per visit.
* The fixed subset selects up to four features using warm information and independent randomness. It can continuously learn and use arbitrary forecasts on their current values. There is no informative side channel in its baseline, router or uncharged current features. The theorem averages over \(H\) and the deployment draws. A fixed choice that already knows \(H\), or the best four features selected after observing deployment labels, has a different comparator class.
* The adaptive algorithm follows its actual block rule. The initial fourth slot uses its warm state. Subsequent challengers start with uniform side priors. In particular, a probe's prediction never enters the served mixture during its trial. Admission **replaces** one of the three residents. The partition and number of residents stay fixed. Accepted side weights are carried over. On each admission the outer mixture restarts at \(1/2\) on the continuously trained incumbent and \(1/6\) on each of the three residents.

## A benchmark that the mixture really tracks

Divide each route into nonempty scoring segments at deployment and just after each admission. Let \(L_{sj}\) be the prequential loss of a resident trajectory, or of the incumbent \(j=0\), on segment \(s\). Its starting five-offset weights include exactly the observations that this policy trained on. With mixture prior \(\pi\) at the restart, the served segment loss is

\[
 L_{A,s}=-\log\sum_{j\ {\rm served}}\pi_j e^{-L_{sj}}.
\]

The equality follows by multiplying the pre-label mixture forecasts and canceling successive posterior normalizers. It holds for realized segments ending at a data-dependent review. Thus choosing one available component per segment costs at most \(-\log\pi_j\) relative to its own segment trajectory. The initial priors recur on actual admissions only. Failed reviews still spend probe work and a serving slot. This comparator cannot use an untried candidate, a shadow's predictions before admission, or updates from a dense bank that was learning in the background.

For an exact retrospective accounting write \(a_s=\min_jL_{sj}\) and \(c_s=-\log\sum_j\pi_j\exp[-(L_{sj}-a_s)]\). Then \(L_A=\sum_s(a_s+c_s)\). Do the same once per original route for fixed selection, with its four residents, yielding \(L_F=\sum_r(f_r+c^F_r)\). The observed improvement is positive precisely if \(\sum_r f_r-\sum_s a_s>\sum_s c_s-\sum_r c^F_r\). This identity includes early delays and the cost of restarting mixture weights. Proving a small price against the segment comparator alone would not prove improvement over the genuine fixed subset.

## How many useful visits are earned?

The following deliberately conservative argument earns no credit if \(H\) is in the warm top four, an event of probability \(4/16\). Otherwise \(H\)'s first trial is fresh. The cyclic cursor moves forward, skipping residents, so that first trial completes by visit \(D=(J+1)m=1088\), even if nuisance candidates are admitted first. Condition on \(H\) and on the pre-trial history. If \(K\sim{\rm Bin}(m,p)\) is the number of matches in a fresh block, the true model's likelihood \(Q_*\), relative to the fair forecast \(Q_0=2^{-m}\), has log ratio

\[
 Z=K\log(2p)+(m-K)\log[2(1-p)], \qquad
 b(x)=\mathbb E\min(1,x e^{-Z}).
\]

A fresh signal head assigns joint prior mass \(1/25\) to its correct offset pair, so \(Q_H\ge Q_*/25\). Conditional on the entire future match-indicator vector and the past, the label sequence and any designated nuisance bit form a stream of independent, fair pairs. That nuisance head's predictable, normalized block likelihood \(Q_j\) satisfies \(\mathbb E[Q_j/Q_0\mid{\rm matches,past},H]=1\). If \(H\) fails to beat the weakest resident by a factor ten, then any one prespecified nuisance resident has \(Q_j>Q_*/250\). Markov's inequality gives a missed-admission probability at most \(b(250)=0.005944149\).

There is also a tenure cost. Let \(\eta_k\) be the signal head's posterior mass on the true pair after \(k\) complete blocks of a **prospective** run from its fresh trial. Keep that mathematical copy training on every subsequent visit, even if the real policy rejects or evicts it. Under the truth,

\[
 1/\eta_k=25\,Q_{H,1:km}/Q_{*,1:km},\qquad \mathbb E[1/\eta_k]=25 .
\]

This is a normalized likelihood ratio at a fixed number of blocks since the trial start. If \(H\) was admitted and is still resident, the actual head agrees with this copy. For the next review to evict it, the nuisance challenger must get at least \(10\eta_kQ_*\) on that block. The same conditional Markov argument gives a bound \(b(1/(10\eta_k))\) on that state's eviction probability. Drop the indicator of being admitted and still resident when taking expectations. Since \(b\) is concave and increasing, the probability of a first eviction in that specified later block, measured **from the trial start**, is at most \(b(25/10)=0.000646659\). Conditioning just on successful admission would invalidate the unadjusted mean-25 calculation. [Block proof and limits of retention](BLOCK_BOUND.md)

Let \(A\) count visits on which a comparator uses \(H\) after its first fresh successful trial and before its first eviction. It uses the incumbent at all other times, including all visits when \(H\) was in the warm top four. With \(R=\lfloor N/m\rfloor\), a union bound on the missed trial and at most \(R\) possible first evictions gives

\[
 \mathbb EA\ \ge\ (1-B/J)(N-D)_+
                    [1-b(250)-R\,b(25/10)]_+
                =2149.222774 .
\]

The bound concerns a finite tenure on a persistent signal. Fixed-size repeated reviews allow mistaken admissions and eventual eviction. The \(\log10\) margin is a block comparison, with no lifetime false-admission guarantee.

## Translating occupancy into full-deployment log loss

Comparator switches into and out of \(H\) align with mixture restarts. The remaining segment boundaries can simply repeat its choice. There are at most \(S=1+\lfloor(N-1)/64\rfloor=64\) nonempty segments. Thus the total mixture overhead against this comparator is at most \(S\log6\), on every path.

The continuing shared-offset incumbent has warm posterior mass at least \(1/5\) on zero because the warm labels are balanced. On all \(N\) visits its loss exceeds a fair coin by at most \(\log5\). For its use on just the comparator's incumbent visits, the same additive bound holds **in expectation**. Given the past and \(H\), the label is fair for the incumbent, so its conditional expected excess is a nonnegative Bernoulli divergence. The indicator selecting the incumbent depends only on the past and \(H\). Discarding the other visits cannot increase the sum of these expected excesses.

Similarly, over the fresh trial of \(H\) and its first contiguous tenure, the signal head's loss exceeds the true-pair loss by at most \(\log25\) on any stopped prefix. Conditional expected excess over the correctly specified true pair is nonnegative on every head evaluation. This bounds expected excess on the subset of visits on which the comparator actually serves \(H\), including the effect of the selection based on the trial labels. Membership is decided before the current observation and the true model has conditional expected loss \(h(p)\) per visit. Combining the two charges,

\[
 \mathbb E L_A\le N\log2-I\,\mathbb EA+\log5+\log25+S\log6
            \le2254.087907 .
\]

For any four precommitted bits, \(H\) belongs to them with probability \(4/16\). If excluded, even a forecaster told the identity after selecting the subset still sees a fair label conditional on the current accessible bits and its past. If included, even the oracle pays \(h(p)\). Therefore

\[
 \mathbb E L_F\ge N(\log2-BI/J)=2503.450006,\qquad
 \boxed{\mathbb E[L_A-L_F]\le-249.362099\ {\rm nats}.}
\]

Here adaptive and fixed each use \(4N\) candidate forecasts and \(4N\) candidate updates, in addition to their common incumbent. The bound includes the first scan, lost serving opportunity, estimation in a cold head, false replacement risk and repeated mixture priors. It does not assign a common cost to all other operations.

## Why the same policy still falls short of dense loss

On a visit where \(H\) is absent from the three residents, the actual served forecast has expected loss at least \(\log2\). Querying \(H\) as a shadow on that row cannot help the issued probability. Before the first opportunity to serve \(H\), couple the discovery history to a fair-null stream. The null search path is independent of the uniform hidden identity. At visit \(t\) only the initial three residents and at most \(\lfloor(t-1)/64\rfloor\) completed challenger trials could have put \(H\) in service. The probability that \(H\) is resident is consequently at most \(\min(1,[3+\lfloor(t-1)/64\rfloor]/16)\). This permits arbitrary evidence-dependent acceptances and counts a failed trial as an opportunity. Summing the complement forces at least 364 expected missed-signal visits, hence \(\mathbb E L_A\ge Nh(p)+364I\). [Coupling proof and feature-access assumptions](OBSTRUCTION.md)

The *actual* full bank assigns component prior \(1/(2J)\) to \(H\). With 128 balanced warm labels per side, the posterior mass on the required offset on each side is

\[
 w=\frac{\exp[-128\log\cosh(1)]}{\sum_{g=-2}^2\exp[-128\log\cosh(g/2)]}.
\]

Its true pair has mass \(w^2/(2J)\). On every deployment sequence the full bank's loss is at most oracle loss plus \(\log(2J)-2\log w=114.513629\) nats. This charges the dense arm for relearning after the same warm history. Therefore

\[
 \boxed{\mathbb E[L_A-L_{\rm full}]
       \ge364I-114.513629=4.810421\ {\rm nats}.}
\]

The sparse arm still saves \(12N=49{,}152\) candidate forecasts **and** the same number of updates. Equal work with a fixed subset and equal loss with a full dictionary are distinct questions. The figures apply to this specified source, horizon and warm history. Full-vector feature engineering, a historical subset already containing the signal, multiple predictive coordinates or a transient association can change either comparison. [Finite check](CHECK_PROTOCOL.md) · [Arithmetic reproduction](check_guarantee.py)
