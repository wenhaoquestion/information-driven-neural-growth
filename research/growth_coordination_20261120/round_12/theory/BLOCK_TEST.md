# What a fresh block can certify

One challenger chosen before issue has at most a **10% chance of qualifying on that block** when the incumbent gives the conditional outcome law specified below. Calibrating each hour separately can leave that chance above **94%** on a 64-row block. These statements apply to the stored incumbent and challenger forecasts, including a challenge by the empty correction. [Round contract](../BRIEF.md) · [Release and issue order](../prototype/INTERFACE.md)

## The single-block guarantee

Probabilities in the proof are the real Bernoulli probabilities implied by the **stored logits**. The engine computes each loss directly from its logit. Two distinct finite logits can round to the same binary64 probability at the public API and still give different losses on a failure. Threshold and likelihood-ratio statements below use exact arithmetic on those logit laws. [Native release calculation](../prototype/panel_head.py)

Condition on the information \(\mathcal F\) available at the issue of an opened review. This includes the historical search scores, their selection and tie-breaking, the issuer's randomness, all current covariates, the issued bases and both sealed trajectories. Write \(p_i\) for the incumbent probability and \(a_i\) for the nominated entry's probability. If \(V\) is the set of valid labels at first release, the qualifying gain and evidence are
\[
 G=\sum_{i\in V}\log R_i,\qquad
 R_i=\left(\frac{a_i}{p_i}\right)^{Y_i}
     \left(\frac{1-a_i}{1-p_i}\right)^{1-Y_i},\qquad R=e^G.
\]
Qualification requires \(|V|>0\) and \(R\ge10\). There is one specified challenger and one terminal test. The EWMA, its strict comparison after 12-decimal rounding and the dictionary tie order govern **opening**. They introduce no mixture weights or multiple-candidate charge into this fresh test. Re-ranking using the validation labels would change the calculation. A score tie with the incumbent skips the opening. Distinct IDs issuing identical trajectories on the valid rows have \(G=0\). [Issued marginal and joint scores](../../round_05/theory/MARGINALS.md)

For example, condition also on \(V\) and the receipt time \(T\). Suppose that on the selected rows the incumbent law is the product of its issued Bernoulli probabilities given \((\mathcal F,V,T)\). The normalized product challenger then has likelihood ratio \(R\) against that law and \(E[R\mid\mathcal F,V,T]=1\), including \(R=1\) for an empty mask. Markov's inequality gives a conditional probability at most \(1/10\) for qualifying. Averaging gives the same bound at issue. For an occupied \(+1\) entry with constant pair sign \(+1\) and base \(1/2\), for example, a challenge by empty on four IID rows qualifies exactly on four failures. Under the incumbent its probability is \((1-\sigma(1))^4=0.005231555\).

The required condition for the usual e-value argument is \(E[R\mid\mathcal F]\le1\). A second sufficient model allows predictable row inclusion without conditioning on the eventual complete mask. Reveal the inclusion decision before each row's label on a conceptual validation clock, and let \(\mu_i\) be the conditional success probability given everything revealed up to that point. For an included row,
\[
 E[R_i\mid\text{past and inclusion}]
 =1+\frac{(\mu_i-p_i)(a_i-p_i)}{p_i(1-p_i)}.
\]
If \((\mu_i-p_i)(a_i-p_i)\le0\) conditionally throughout, the partial products are nonnegative supermartingales. Skipped rows have multiplier one. A bounded stopping time in that clock preserves the issue-time expectation bound, by iterating conditional expectations. This is a directional sufficient null for **this** challenger, allowing some dependent outcomes. Conditional equality \(\mu_i=p_i\) gives mean-one increments. The issuer need only open the two forecasts once and can perform all scoring at settlement.

Random wall-clock delay alone does not change a sealed complete-block decision. Even an outcome-dependent announcement time gives \(\Pr(\text{pass and received by }h\mid\mathcal F)\le\Pr(\text{pass}\mid\mathcal F)\) when the same complete test would eventually be scored. A claim **conditional on early receipt** requires more. If passing blocks alone arrive early, every early receipt passes. Outcome-dependent row removal is more serious because it changes the statistic. Take 64 IID fair labels, \(p_i=1/2\), \(a_i=\sigma(1)\). All 64 valid gives pass probability 0.008429095. Marking only successes valid turns the event into at least seven successes and raises the probability to **0.99999999999549**. A quality rule specified before issue can still depend on future outcomes. Its probabilistic relationship with the scored labels matters. The Seattle registration fixes future quality as a scoring rule. [Seattle eligibility](../evaluation/source/PROTOCOL.md)

## A sharp ceiling using the actual logit shifts

Now fix a nonempty set of \(n\) valid rows at issue, or condition on validity provided the stated marginal probabilities hold after conditioning. Assume only \(P(Y_i=1\mid\mathcal F)=p_i\). Let \(d_i=|\operatorname{logit}a_i-\operatorname{logit}p_i|\). The shifts are bounded by one for a fill or deletion and two for a swap. When \(\sum_i d_i\le\log10\), passing is impossible with interior forecasts. Otherwise, over all marginally calibrated incumbent probabilities and within-block dependence with these fixed shifts, the **sharp maximum** pass probability is the unique \(s\in(0,1)\) satisfying
\[
 -\sum_{i=1}^n\log\!\left(s+(1-s)e^{-d_i}\right)=\log10 .
\]
For the proof let \(A=\{R\ge10\}\) have probability \(u>0\). Each row satisfies \(E[R_i]=1\), and the ratio between its largest and smallest possible \(R_i\) is \(e^{d_i}\). Thus \(E[R_i\mid A]\le 1/(u+(1-u)e^{-d_i})\), by bounding the mean off \(A\) below by \(e^{-d_i}E[R_i\mid A]\). If \(u=1\), \(E\log R\le\sum_i\log ER_i=0\) rules it out. For \(u<1\), Jensen's inequality on \(A\) gives
\(\log10\le\sum_i E[\log R_i\mid A]\le-\sum_i\log(u+(1-u)e^{-d_i})\).
The right side decreases strictly to zero. This also gives the impossibility statement, since every row's maximum gain is strictly less than \(d_i\) when \(d_i>0\).

For equality, give one latent favorable event probability \(s\). On it every label takes its challenger-favorable value, and off it every label takes the opposite one. Set the incumbent's marginal probability of the favorable outcome to \(s\) on each informative row, orienting successes or failures according to the signed shift. Choose its issued base to realize that incumbent. Each favorable likelihood ratio is \(1/(s+(1-s)e^{-d_i})\). On the favorable event the product reaches 10 exactly, while off it the product is below one. Taking a slightly smaller event probability gives a strict crossing arbitrarily close to the ceiling. Rows with \(d_i=0\) can be included unchanged.

For constant \(d>0\) and \(nd>\log10\), the ceiling is \((10^{-1/n}-e^{-d})/(1-e^{-d})\). On 64 rows it is **0.944095506** for an empty-to-\(+1\) fill and **0.959130540** for a \(-1\)-to-\(+1\) swap with a constant positive pair product. The hourly marginals are exactly calibrated in both cases. The construction varies the base probabilities to show sharpness over bases. Fixing the incumbent throughout at \(1/2\) reduces the sharp fill ceiling to \(16/21\). Even with dependent labels, the mean gain under marginal calibration is \(-\sum_iD_{\rm KL}(\mathrm{Ber}(p_i)\Vert\mathrm{Ber}(a_i))\). A negative expected gain places little restriction on how often the threshold is crossed. [Fixed-forecast bounds with and without pairwise independence](DEPENDENCE.md)

## Repeated reviews and subsequent forecasts

A fresh conditional null bound survives adaptation of the issue time and entry to past receipts. For at most \(K\) successive openings under a valid conditional incumbent null, the probability of at least one qualification is at most \(1-0.9^K\). Condition on survival through each preceding review and iterate. One pending review at a time ensures its outcome is known before opening another. With a random count, the expected number of false passes is at most \(0.1\) times the expected number of opened null reviews when their null status is known conditionally at issue. This expectation statement does not condition on their realized final count. A fixed threshold of ten has no permanent 10% familywise guarantee.

The registered opening rule itself can eventually make a false first installation with probability one. Use one constant-positive pair, all four offsets, base \(1/2\), IID fair labels and 64 valid rows per block forever. Until the first fill, empty is correct. Write \(\gamma=2^{-1/4}\). Every pair of entries' single-row log scores differs by at most one. On a success the \(+1\) entry leads every competitor by at least \(\delta=\log[\sigma(1)/\sigma(0.5)]\). After 12 consecutive all-success releases, its historical lead over every competitor is at least
\[
 \frac{64}{1-\gamma}\big[(1-\gamma^{12})\delta-\gamma^{12}\big]>6.32 .
\]
This bound allows the worst prior score difference under the decay from zero. Further all-success releases maintain the lead. On either registered delay, 18 consecutive all-success blocks suffice to release the first 12, close any earlier pending test, open the \(+1\) challenger and settle it. That validation gain is \(64\log(2\sigma(1))=24.3127>\log10\). Disjoint 18-block windows are independent and each has positive probability \(2^{-1152}\), so such a run occurs almost surely on an infinite stream. This example establishes the horizon distinction, without estimating finite-study frequencies.

A passing block records a realized reduction of at least \(\log10\) nats on its own valid rows. The incumbent served those forecasts already. Installation takes effect only on subsequent issues, whose conditions can change; a terminal qualification may never serve. A joint likelihood-ratio interpretation concerns the product models above, while the operational loss is the sum of issued hourly marginal log losses. A validation win alone cannot establish a future loss reduction or the effect of acting on a forecast. [Downstream comparison](../checks/repair_attribution.md) · [Executable examples](check_block_test.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_12/theory/check_block_test.py
~~~
