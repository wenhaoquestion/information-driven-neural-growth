# How much evidence survives a one-meter outage?

On the registered heterogeneous law, 64 fully observed post-change hours supply **3.35604 expected nats** for the correct directional split against the unchanged base. Under the primary outage, the complete pairs alone supply **0.83901**. Adding the singleton readings recovers **1.38840**, bringing the total to **2.22741**, or 66.37% of the full information. This is a population comparison of two specified forecasts with a common original base. The deployed trees must first nominate, fit, confirm and serve their own predictions. [Finite calculation](check_information.py) · [Round 19 baseline calculation](../../round_19/theory/EVIDENCE.md)

## What a reading contributes

Fix the issue information and a latent state \(Y\in\{00,10,01,11\}\). A candidate with north share \(s\) assigns \(q=(1-c-d,ds,d(1-s),c)\), with \(c\) the both-busy mass and \(d\) the total exclusive mass. The registered score for observation \(o\) is \(-\log q(F_o)\), where \(F_o\) comprises the compatible latent states. A complete pair costs its four-state loss. A north reading costs its Bernoulli loss at \(m_N=c+ds\), and a south reading uses \(m_S=c+d(1-s)\). No bits gives \(q(F_o)=1\). A recorded zero gives the probability of the corresponding quiet marginal. For two forecasts sharing \(c,d\), the complete-pair difference vanishes on 00 and 11 and equals the directional log ratio on 10 and 01. Subtracting the common aggregate loss before a search preserves every difference. [Native scoring contract](../prototype/API.md)

For any comparison \(T\) against \(S\), the multiplicative change in compatible mass is

\[
 {q_T(F_o)\over q_S(F_o)}
 =\sum_{y\in F_o}q_S(y\mid F_o)\,{q_T(y)\over q_S(y)}.
\]

Thus an observed bit averages the latent likelihood **ratios** before taking a logarithm. There is no pathwise ordering between a particular singleton log gain and the gain of the unobserved full outcome. For a common reporting kernel \(K(o\mid y)\), the actual probability of the report is \((qK)_o=\sum_y q_y K(o\mid y)\). When \(K(o\mid y)=k_o\) throughout each compatible set, \(k_o\) cancels in every ratio. Independent sensor outage and selection by always-observed north have this property. Selection by withheld south generally fails it. The tables below integrate over an independent random mask draw. Conditioning on the hash input and its resulting draw yields a different information set when the mask depends on the hidden value. [Identification with a known or unknown mechanism](IDENTIFICATION.md) · [Coarsening at random in finite spaces](https://arxiv.org/abs/0811.0683)

## A sharp comparison in expectation

Take two interior latent laws \(p,q\) and generate outcomes under \(p\). For a common reporting channel, expansion of the joint KL of \((Y,O)\) in both orders gives

\[
 D(p\Vert q)=D(pK\Vert qK)
 +\sum_o(pK)_oD\!\left(p(Y\mid o)\Vert q(Y\mid o)\right).
\]

The expected log gain for a correctly specified nominee on reports is bounded between zero and the full KL. Equality on the upper end requires equal posteriors on every positive-mass report, equivalently a constant latent likelihood ratio over the supported states for that report. The missing term is recoverable by a second meter only in expectation under this comparison. For two misspecified candidates the gain is a *difference* of divergences. Coarsening can reverse its sign. [Misspecified base and decision example](PROJECTION.md)

For the independent design write \(D_F=D(p\Vert q)\) and \(D_N,D_S\) for KL of the two original Bernoulli marginals. Mask probabilities \(\pi_F,\pi_N,\pi_S,\pi_0\) are independent of the pair given the issue information. The received KL is exactly \(\pi_FD_F+\pi_ND_N+\pi_SD_S\). A complete-only procedure gets \(\pi_FD_F\). Conditional on a fixed, outcome-independent mask schedule one instead sums each hour's assigned information. Day-level masks can correlate availability across hours. Unknown natural outages still govern which inputs exist before the public administrative suppression.

| Reporting rule | Complete-only expected log gain | Registered compatible-mass gain | Correct channel KL | Information lost from full pair |
|---|---:|---:|---:|---:|
| Both always | 3.35604 | 3.35604 | 3.35604 | 0 |
| Independent outage | 0.83901 | 2.22741 | 2.22741 | 1.12862 |
| Reveal south according to observed north | 1.74152 | 2.57105 | 2.57105 | 0.78499 |
| Reveal south according to hidden south | 1.61452 | 2.59278 | 2.98400 | 0.37204 |

All values are nats per 64 independent post-change hours. The two endogenous masks retain either both or north only. The first numeric column scores the complete subset and assigns zero to every incomplete row. For these masks that score need not be a normalized likelihood ratio on the observed record. The known-kernel column includes any information carried by the choice of reported bits. A single fixed working sensor throughout would supply 1.86377 (north) or 1.83864 (south) nats per panel. The checker enumerates every feature, latent state and relevant report, and verifies the posterior identity separately in each feature cell.

## Local information and a finite power limit

For an offset \(b\) of the directional logit write \(v=s(1-s)\). The full-data Fisher information is \(I_F=dv\), obtained by squaring and averaging the discordant-direction score. With just north or just south, differentiating the Bernoulli marginal gives

\[
 I_N={(dv)^2\over m_N(1-m_N)},\qquad
 I_S={(dv)^2\over m_S(1-m_S)}.
\]

Here the aggregate model \(c,d\) is taken as known. A parameter-independent reporting kernel gives observed score \(E[\partial_b\log q(Y)\mid O]\) by differentiating the finite sum. Its variance cannot exceed that of the full score. The difference is the mean conditional score variance. With interior concordant masses, single-meter information vanishes quadratically in rare discordance \(d\), while paired information vanishes linearly. Under the primary outage the retained local fraction tends to \(1/4\). At symmetric concordances and \(s=.5\) it equals \(1/4+3d/4\) exactly. These expressions build on the averaged marginal-score curvature in Round 19. [Earlier derivation](../../round_19/theory/SCORES.md) · [Missing-information identity](https://rss.onlinelibrary.wiley.com/doi/abs/10.1111/j.2517-6161.1982.tb01203.x)

Use the finite Round 19 example with offsets \(-.5,+.5\), base share .5, and equal concordant masses. At \(d=1/8\), a test based on four 64-hour panels under the primary outage has total observed KL **1.33970 nats**. It has 0.97967 from complete rows alone and would have 3.91870 with full telemetry. Any decision with false upper probability at most .1 and power at least .8 requires at least \({\rm kl}(.8\Vert .1)=1.36274\) nats by coarsening the full transcript to the decision. Thus even an optimal test needs at least **261 independent hours** in this design. At \(d=1/32\) the necessary number is 1,305. Seeing the entire four-release transcript can only increase the available information over stopping early. These are necessary sample sizes for the two simple laws, independent of how an edit was nominated. [Actual finite H4 hitting probabilities](EVIDENCE.md)
