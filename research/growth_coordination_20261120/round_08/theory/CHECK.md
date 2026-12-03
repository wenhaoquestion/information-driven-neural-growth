# What one interaction buys, and when the search misses it

The official persistent interaction has an exact population advantage of **0.26394016 nats per visit** over the best additive correction with the supplied baseline logit. Admission and learning are separate events. On a controlled trace the detector admits the correct pair at visit 64, its coefficient first moves after label 65, and the first changed prediction is on visit 66. A different 256-label prefix can fill all four slots before the informative pair is ever tested.

## Population check

Write the exogenous logit as $u\in\{-0.4,0.4\}$. The independent, uniformly signed anchor and two interaction bits are $z,a,b$. The new label probability is $p=\sigma(u+0.65z+1.8ab)$. All 16 cells have equal weight. All other signed inputs are independent noise. We keep the coefficient on $u$ fixed at one, as in the deployed correction.

The script evaluates all 16 cells. At zero intercept and zero slopes on $a,b$ and the noise bits, it solves the remaining anchor moment equation $\mathbb E[z(\sigma(u+\theta z)-p)]=0$. The optimum is $\theta=0.3433877494$. Every coordinate gradient vanishes there, including the independent noise coordinates by symmetry. Convexity of logistic cross-entropy certifies a global optimum.

| Population forecast | Expected nats per visit |
|---|---:|
| Best additive correction to the specified baseline | 0.678521888 |
| Exact conditional mean given $u,z$ | 0.674292497 |
| Exact conditional law with the product $ab$ | 0.414581732 |

The first gap to the oracle includes 0.259710765 nats of conditional information and 0.004229390 nats from restricting the baseline correction. A fixed model preallocated with the right product also attains the oracle loss in parameter space. These are population optima before acquisition cost and finite-sample training loss. [Controlled law](../BRIEF.md)

## Exact power in one calibrated special case

Hold the served parent at $1/2$. Let $k$ count the 64 labels agreeing with the positive sign of the candidate product. A branch with coefficient $d$ assigns likelihood ratio $[2\sigma(d)]^k[2\sigma(-d)]^{64-k}$. The implemented five-offset uniform mixture averages these ratios. Enumerating $k=0,\ldots,64$ gives a crossing of the threshold 10 exactly at $k\le20$ or $k\ge44$. Binomial weighting gives admission probability **0.0036899643** for independent fair labels and **0.9998713840** for agreement probability $\sigma(1.8)$. The mean likelihood ratio under fair labels is one. The probability calculation assumes a fixed calibrated parent and one full fresh block. The controlled study has a changing served logit.

## A changing parent and the first coefficient update

Use an empty warm route, four inputs, baseline $1/2$, and the deployed learning-rate rule. With zero-based row index $n$, bit $j$ is bit $j$ of $n\bmod16$. Supply label one exactly when bits 0 and 1 agree. The code computes every main-effect update independently and checks the Bayesian block score two ways. One calculation integrates five full-block likelihoods against the sequence of issued parent logits. The other scores each pre-label shadow prediction on the corresponding label and sums its log advantage.

The first review score is **37.04247262 nats**. The closing label on visit 64 leaves the route accumulator at 18.59742257 and the new coefficient at zero. Both the enlarged model and a copy of its continuing additive parent issue 0.4962903692 on visit 65. That label raises the new coefficient to 0.0232028521. On visit 66 the enlarged forecast is 0.5038678825 and the additive copy issues 0.5096674677. Both copies used the same first post-admission gradient on their overlapping coordinates.

## A permanently excluded true pair

Keep the same input order and a true noisy interaction on pair $(2,3)$ with agreement probability $\sigma(1.8)$. Consider a particular possible prefix. During each of the first four 64-visit blocks, let every observed label agree with the sign of the currently tested pair. The deployed lexicographic sequence tests $(0,1),(0,2),(0,3),(1,2)$. The four changing-parent log evidence values are 37.04247, 36.10441, 35.95631 and 35.92189 nats. Each exceeds $\ln 10$, so all four slots fill by visit 256. The detector permanently stops before pair $(2,3)$ has a window.

On the specified covariate prefix, exactly 128 of the 256 labels agree with the true product. The conditional probability of this particular label prefix is $[\sigma(1.8)(1-\sigma(1.8))]^{128}>0$. Independent fair input bits give the specified sequence of four-bit vectors positive probability as well. Every suffix preserves the full roster. This establishes a failure of almost-sure discovery, without estimating how often false fills occur in the registered study.

## Reproduce

From the project root run the following command. The option also replays both traces through the deployed pair-head API. The independent scalar calculations can run in standard Python without the option.

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_08/theory/check_interactions.py --prototype
```

Across both production replays, the largest absolute discrepancy was $1.12\times10^{-16}$ for issued probabilities, $3.11\times10^{-15}$ for shadow probabilities, and $1.43\times10^{-14}$ nats for review scores. On the 384-visit false-fill trace the independent and deployed counters agreed on 896 served pair products and 256 shadow pair products. The latter required 1,280 component evaluations and 1,280 evidence updates. [Independent check](check_interactions.py) · [Deployment API](../prototype/API.md)
