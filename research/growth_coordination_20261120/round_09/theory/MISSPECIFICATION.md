# A true product can be abandoned and an absent product can be admitted

The abandonment bound for a represented offset assumes that the *whole conditional law* equals the served parent logit plus that offset times the candidate product. The null bound assumes that the served probability equals the conditional label probability given the information available before the label. A numerical coefficient in the generating law, or exact calibration of the parent’s overall mean, establishes neither premise.

## An omitted intercept hides a genuine coefficient of +2

Draw two independent fair signs on each visit and write $v=z_1z_2$. The true probability is $\sigma(5+2v)$. An underfit parent issues $1/2$. Both product signs usually produce label one, with probabilities $\sigma(7)=0.999089$ and $\sigma(3)=0.952574$. The five expert laws used by the test have logits $dv$; none includes the intercept five.

With a fair parent, each likelihood ratio depends only on agreements between the label and the positive sign. These agreements are independent with probability $r=[\sigma(7)+1-\sigma(3)]/2=0.52325741$. Hence this gate has the same path distribution as a fair-parent match process with $g=\operatorname{logit}(r)=0.09309683$. The exact early-abandonment probability is **94.1794%** despite the generator’s coefficient of +2. The fixed-duration test also has little power on this parent. Restoring the intercept makes $d=+2$ a genuine member of the tested alternatives. In that case no possible path reaches the early boundary before age 64, and the endpoint admits about 19.05% of the time.

## A purely additive law supplies strong evidence for a product correction

Take true logit $-5+5z_1+5z_2$, with the same fair independent inputs and independent label draws. There is no product coefficient. A parent that ignores the signs can still issue the correct overall mean, $p=0.25167329$. Conditional on $v=+1$ the success probability is $[\sigma(5)+\sigma(-15)]/2=0.49665373$; conditional on $v=-1$ it is $\sigma(-5)=0.00669285$. The proposed product can predict systematic residuals of this parent. The early rule admits it on **97.7602%** of independent 64-visit opportunities. The fixed result reproduces the round-eight additive counterexample. [Round-eight calculation](../../round_08/theory/EVIDENCE.md)

| Generating logit | Served $p$ | Abandon | Fixed admission | Early admission | Mean probe visits |
|---|---:|---:|---:|---:|---:|
| $5+2v$ | 0.5 | 0.941794 | 0.006163 | 0.005521 | 28.5323 |
| $5+2v$ | $\sigma(5)$ | 0 | 0.190481 | 0.190481 | 64 |
| $-5+5z_1+5z_2$ | Exact marginal | 0.004081 | 0.979513 | 0.977602 | 63.8533 |

## Finite enumeration

At visit $t$ let $n_+$ count positive signs and $s=\sum_{i=1}^t v_i y_i$. For any constant parent $p$ the component log likelihood ratio is

$$
\log R_d=ds-n_+\log(1+p(e^d-1))-(t-n_+)\log(1+p(e^{-d}-1)).
$$

The script evolves cell probabilities on $(n_+,s)$ using the four possible sign/label outcomes. One distribution retains every prefix. The other absorbs the first crossing of $E_4\le1/16$ at ages 8–63. At age 64 it integrates $E_4\ge49/4$ for both distributions, which is equivalent to $E_5\ge10$. This finite sum has no Monte Carlo sampling error. A second calculation using the one-dimensional agreement process verifies the first row. These examples examine cold probes at fixed parents. The registered experiments train their parent on preceding labels and schedule multiple probes. [Agreement process](PATHS.md) · [Reproducible calculation](check_misspecification.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_misspecification.py
~~~
