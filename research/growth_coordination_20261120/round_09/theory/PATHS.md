# Which discarded probes would have recovered?

Under a fixed fair parent, a signal of strength 0.75 is discarded on **28.74%** of cold probes. In **10.73% of those discarded probes**, the original rule would have admitted the pair at visit 64. At strength 1.8 the corresponding conditional recovery probability rises to **96.22%**, but only **0.0854%** of probes are discarded in the first place. Single-probe decisions and deployment-wide acquisition have different denominators.

## Exact path count for a fixed fair parent

Let an agreement mean that the label is one when the signed product is positive, or zero when it is negative. Each visit independently agrees with probability $p=\sigma(g)$. The parent serves $1/2$ throughout. For $k$ agreements in $t$ observations, an offset $d$ has likelihood ratio

$$
R_d(t,k)=\exp\{d(k-t/2)-t\log\cosh(d/2)\}.
$$

Average the four ratios for $d\in\{-2,-1,1,2\}$ to obtain $E_4$, and set $E_5=(1+4E_4)/5$. The code begins with one empty path. Each surviving path at $(t,k)$ contributes its integer multiplicity to both $(t+1,k)$ and $(t+1,k+1)$. It removes paths at their first crossing of $E_4\le1/16$ at ages 8 through 63. At age 64 it compares $E_5$ to 10. The integer counts, extended to length 64, exhaust all $2^{64}$ alignment sequences. Weighting each first-passage state by $p^k(1-p)^{t-k}$ gives the probabilities below.

Let $D$ denote early abandonment and $F$ denote the outcome that the original 64-visit test would pass on the *same pair and same subsequent observations*. For each absorbed prefix the script integrates the independent $\mathrm{Binomial}(64-t,p)$ continuation to calculate $P(D\cap F)$. The latter equals the full rule’s admission probability minus the early rule’s admission probability.

| $g$ | $P(D)$ | Full admission | Early admission | $P(D\cap F)$ | $P(F\mid D)$ | $P(D\mid F)$ |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.954338 | 0.003690 | 0.003295 | 0.000395 | 0.000414 | 0.107010 |
| 0.75 | 0.287356 | 0.502958 | 0.472125 | 0.030833 | 0.107298 | 0.061303 |
| 1 | 0.099907 | 0.823889 | 0.793019 | 0.030870 | 0.308991 | 0.037469 |
| 1.8 | 0.000854 | 0.999871 | 0.999049 | 0.000822 | 0.962242 | 0.000822 |
| 2 | 0.000209 | 0.999991 | 0.999783 | 0.000207 | 0.989191 | 0.000207 |

The two represented positive alternatives, 1 and 2, obey the 1/4 upper bound on abandonment. The 0.75 row violates an attempted extension of that bound to an off-grid alternative even with a perfectly fair parent. The 1.8 row is also off grid. Under the fair null the stopped expectation of $E_4$ equals one, verified by summing over the absorbing states. Conditioning on survival changes the interpretation of the terminal test; for example, a surviving null probe passes with probability 0.07216.

| $g$ | Mean visits spent | Mean visits freed from this pair | Mean early checks | Mean age-64 reviews | Mean five-component updates |
|---:|---:|---:|---:|---:|---:|
| 0 | 27.921 | 36.079 | 20.875 | 0.04566 | 139.604 |
| 0.75 | 53.533 | 10.467 | 45.821 | 0.71264 | 267.667 |
| 1 | 60.167 | 3.833 | 52.267 | 0.90009 | 300.834 |
| 1.8 | 63.963 | 0.037 | 55.964 | 0.99915 | 319.815 |
| 2 | 63.991 | 0.009 | 55.991 | 0.99979 | 319.954 |

The fixed rule spends 64 visits, performs one age-64 review and updates five component scores on each visit. Each freed visit may immediately incur fresh work on the next eligible pair. These rows describe a single cold probe. The actual controlled and archive runs use an adaptive parent and a sequence of candidate opportunities.

## A probe dismissed before a terminal pass

The earliest possible fair-parent dismissal occurs with 9 agreements in 18 visits. Alternate disagreements and agreements for those visits, then agree throughout the remaining 46. The first crossing has $E_4=0.0577471$. Finishing the window yields 55 agreements and $E_5=17{,}554{,}925.5$. Every such finite binary sequence has positive probability at every finite $g$ used here.

For a changing-parent witness use a fresh route with three binary inputs, baseline $1/2$ and the deployed scalar AdaGrad update. Let input $j$ on zero-based visit $i$ be bit $j$ of $i$. On the first 24 visits the label agrees with the sign of pair (0,1) exactly when $\lfloor i/8\rfloor+\lfloor i/2\rfloor$ is odd. It agrees thereafter. The early rule abandons (0,1) at label 19, then abandons (0,2) at 38 and (1,2) at 56. Its new attempt at (0,1) has age ten at the 66-visit horizon. The fixed rule follows the first candidate through label 64 and admits it at log $E_5=12.24783504$.

On visit 65 the zero-initialized coefficient preserves the common forecast 0.44793894. After its first update, the fixed and early rules issue 0.55580669 and 0.56215657 on visit 66. Both paths pay for **330 component updates** over the same horizon. The early path also performs 38 early checks and reaches zero terminal reviews. The fixed path reaches one terminal review.

The scalar replay reproduced every production candidate ID, closure time, decision and work counter checked on these rows. The largest absolute discrepancy across served probabilities and closing log evidence values was 5.33 × 10⁻¹⁵.

## Reproduce

From the project root run the command below. The optional full output gives the first-stopping-time probability at every age and the probability of first abandonment at that age followed by a counterfactual terminal pass.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_paths.py --prototype --by-visit
~~~

The finite enumeration runs in standard Python without either option. The prototype option verifies the changing-parent path against both deployed policies on the same 66 rows. [Check](check_paths.py) · [Policy contract](../BRIEF.md)
