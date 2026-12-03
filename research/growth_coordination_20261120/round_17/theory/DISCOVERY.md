# Finding the physical triple and estimating its coefficient

With four 64-row blocks from the persistent weak law, a correct warm anchor and an empty incumbent, full continuous search nominated the true triple in **480 of 4,096** independent histories (11.72%). Knowing the tuple in advance changed the fraction of histories that both nominated and passed it at eight fresh releases from **5.91% to 53.83%**. These are single-review experiments. The registered policy can open again and keep serving an earlier approval. [Experiment and information bounds](check_discovery.py) · [Registered design](../BRIEF.md)

## An information bound before nomination

Condition on the correct commissioned pair and let \(J\) be the unknown physical triple. To bound identification in a specified class, choose \(J\) uniformly among its \(M\) members and give the observer the true magnitude, sign, base and onset. Let \(X\) include the twelve signs and the independent exogenous sign. With \(\eta=.4E+.65H+AB\), the conditional success probability is \(p_j(X)=\sigma(\eta+b_*W_j)\). The signs have the same distribution under each hypothesis. Write \(h\) for binary entropy in nats. Information in one case is exactly

\[
I_1=E_X\left[h\left(M^{-1}\sum_jp_j(X)\right)-M^{-1}\sum_jh(p_j(X))\right].
\]

Given \(J\), distinct cases are independent. For \(n\) cases, the conditional entropy of their labels given the inputs is at most the sum of their individual conditional entropies. Conditional on \(J\) as well, their entropy equals the sum. Subtracting gives \(I(J;X^n,Y^n)\le nI_1\). Earlier unchanged blocks carry zero additional information about \(J\) in this construction. For any estimate of the physical identity with average error \(e\), first encode its error indicator, then the index among the other \(M-1\) possibilities on an error. This gives

\[
h(e)+e\log(M-1)\ \ge\ \log M-nI_1.
\]

Allowing a learner to return empty cannot make the identification problem easier. Mapping empty to a guessed index only reduces physical-identity error. Under \(b_*=-.25\), exact averaging over all 8,192 inputs gives the following floors at \(n=256\).

| Information given to the learner | \(M\) | \(I_1\), nats per row | Lower bound on average identification error |
|---|---:|---:|---:|
| Correct \(A,B,H\), with \(C\) among the remaining nine coordinates | 9 | .00512145 | ≥19.13% |
| Known warm correction, with the target uniformly anywhere in the flat dictionary | 220 | .00573360 | ≥60.38% |

The nine-target experiment follows the registered shared-parent geometry. The 220-target experiment enlarges the possible generating laws to the entire search class. Its floor describes that larger class. The inequalities average over each stated prior. They give no pointwise lower bound for a privileged identity. At the medium and strong magnitudes these bounds at 256 rows are zero.

## Estimating a named coefficient

For a known physical triple fold the signed outcomes as in the convex fit. Conditional on the offsets \(u_i=W_i\eta_i\), the folded outcomes are independent Bernoulli with \(p_i=\sigma(u_i+b_*)\). Consider the exact constrained minimizer of the unrounded loss, before comparing it with an incumbent at ten decimal places. For an interior threshold \(b'=b_*+d\), this estimate at or above \(b'\) when \(d>0\) implies that the folded success total exceeds or equals \(\sum_i q_i\), with \(q_i=\sigma(u_i+b')\). Apply exponential Markov with tilt \(d\). When \(d<0\), use the lower tail with the same negative tilt. In either case the conditional one-sided probability is bounded by

\[
\exp\left\{-\sum_i D_{\rm KL}(\mathrm{Bern}(q_i)\Vert\mathrm{Bern}(p_i))\right\}.
\]

Indeed the log moment generating function of each folded outcome at \(d\) is \(\psi(u_i+b')-\psi(u_i+b_*)\), where \(\psi(v)=\log(1+e^v)\). Subtracting \(d q_i\) gives the negative divergence. For independent random offsets the unconditional bound becomes \([E_u\exp(-D_{\rm KL})]^n\). With 256 weak-law rows the probabilities of underestimating or overestimating the signed coefficient by at least 0.5 are bounded by .003321 and .002697 respectively. For an error of 0.25 the bounds are .233275 and .227243. The local information is .184237 nat of log-loss curvature per row, corresponding to a large-sample coefficient standard error of about .146 at 256 rows. Conditioning on winning a 220-tuple search changes the distribution of this estimate. [Convex fit and secant proof](FIT.md)

## Nominate once, confirm prospectively

The checker draws four fully changed training blocks, eight independent validation blocks, 64 independent cases per block, with all twelve physical coordinates eligible. Each episode begins at \(+AB\) with empty residual. The 4,096 episodes use a separate fixed random seed. Across laws, arms and horizons they share inputs and label uniforms. Each search uses rounded original loss. The full fitted arm uses an independently solved bounded score equation, checked against direct original-row bisection and direct training loss on all 220 triples in test histories. The named arm fits only \(ABC\). Once nominated, the correction stays frozen through the first crossing or expiration. The true identity label in this table records a physical match, irrespective of sign or coefficient error. Rates use all episodes as denominator.

| True coefficient and search | Nominated \(ABC\) | \(ABC\) approved by H=1 | \(ABC\) approved by H=8 | Other tuple approved by H=8 | Next block expected gain after H=8, nats ± MC SE |
|---|---:|---:|---:|---:|---:|
| −.25, fitted flat | 11.72% | 1.15% | 5.91% | 3.47% | −.0363 ± .0034 |
| −.25, coarse flat | 11.72% | 1.17% | 5.64% | 3.12% | −.0460 ± .0040 |
| −.25, fine flat | 11.72% | 1.15% | 5.76% | 3.27% | −.0427 ± .0039 |
| −.25, named fitted | 100% | 2.86% | 53.83% | 0% | +.1576 ± .0027 |
| −.625, fitted flat | 88.57% | 41.63% | 84.11% | 0.42% | +1.8271 ± .0128 |
| −1, fitted flat | 99.98% | 85.79% | 99.34% | 0% | +5.5325 ± .0073 |

The last column includes zero for every rejection or timeout. For an approval, it integrates expected log-loss saving over the full design and a new Bernoulli outcome under the same law. If \(m=E[p_*ABC]\) and \(K(b)=E[(\psi(\eta+b)+\psi(\eta-b))/2-\psi(\eta)]\), that saving is \(64[b\,m\,1_{\{J=ABC\}}-K(b)]\). This uses the cube identities in the fitting proof. The table averages those exact conditional gains over random episodes. Individual reported rates have a Monte Carlo standard error of at most 0.79 percentage points. The checker also prints lower crossings, timeouts, historical improvements, selected magnitudes and stationary controls. The fine H=1 comparison in its console output is an ancillary one-review calculation.

On the weak law the flat fitted nominee gained **4.742 observed nats on its 256 training rows**, then had **−1.027 expected nats per fresh 64 rows** before confirmation. When the full search selected \(ABC\), its mean fitted magnitude was .483. When given that tuple in advance, the mean fitted magnitude was .257 and its unconditional fresh gain before gating was +.244 nat. Confirming on new evidence screens many wrong choices. It can also approve a correct physical identity with an excessively large coefficient. Under stationary truth the flat fitted H=8 search approved a nonzero residual in 4.25% of episodes and its average next-block gain was −.0486 nat. None of these isolated comparisons accounts for repeated search, changes during reviews, or the duration of service on the issued policy paths. [Frozen-coefficient validation](POWER.md)
