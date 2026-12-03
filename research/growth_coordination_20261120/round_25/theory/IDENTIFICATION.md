# What an unseen fourth cell can tell us

For the registered ordered thresholds, bit 1 implies bit 0 for **every** admissible input. Evaluating their grammar rules out 01 before the first observation. This conclusion holds on a new site only if its predicate encoding preserves that implication. For two unrestricted bits, a long run of 00, 10 and 11 is compatible with positive probability on 01. Seeing even one valid 01 input refutes the narrower domain without requiring its A label. The study treats such an input as a contract error. The fixed zero sentinel on a certified impossible cell specifies no operational fallback for an incompatible deployment. [Round 25 registration](../BRIEF.md)

## How much evidence does a sampled zero provide?

Let the three common cells have a known conditional distribution Q, with identical conditional labels in two worlds. In world 0 the common cells carry all the probability. In world ε each input independently has probability ε of being 01 and otherwise comes from Q. Given no 01 in n draws, the **entire observed tape** has exactly the same conditional law in both worlds. The two n-draw distributions have overlap c=(1−ε)ⁿ and total variation 1−c. This is exact because all paths containing 01 have probability zero in world 0 and every other path has likelihood ratio c.

With equal prior probabilities, the smallest average probability of a wrong support declaration is c/2. The smallest possible maximum error over the two worlds is c/(1+c). To attain it, always declare positive support on seeing 01 and declare it with probability c/(1+c) on a tape without 01. If a procedure declares positive support with conditional probability a on the latter tapes, its errors are at least a and c(1−a), proving the lower bound. These statements concern finite evidence. A fixed positive ε can be discovered with probability tending to one as independent opportunities accumulate.

For zero sightings in a prespecified sample of n independent inputs, the exact one-sided 95% upper incidence limit is 1−.05^(1/n). At n=256 it is **1.1634%**. It gives no guarantee on transfer to a population with a different incidence. Treating correlated hours as independent can greatly overstate the evidence. At ε=1/128, 256 independent inputs miss 01 with probability **.134277**. Four independent blocks of 64 identical occurrence flags miss it with probability **.969114** at the same marginal incidence. A different sampling model is required for fixed block compositions. If a block has B rows, exactly m rare inputs are uniformly shuffled, and a predetermined mask releases k positions, the no-rare-release probability is C(B−m,k)/C(B,k).

## Exact predictive cost on a physically possible unseen cell

Now both worlds have the same input law, including positive 01 mass. On the common cells both have true A probability 1/2. On 01 their true probabilities are p=σ(1.5) and 1−p. A bank of 1/2 together with the registered grid can represent either oracle using a four-cell residual. Let the training source have 01 incidence ε and the evaluation target have incidence τ. Hold the two conditional A laws fixed in transfer. Use loss in excess of the oracle that knows the world. Grant the learner the two worlds and the source and target incidences in advance.

Suppose there are k independent label-revealing input opportunities, chosen independently of their cells and outcomes, with no earlier information about the rare response. Seeing rare input features without their labels does not distinguish these two worlds. With probability (1−ε)ᵏ, the learner receives no rare A label. On that event, any forecast q on a new rare case has equal-prior expected log loss −½log(q)−½log(1−q), at least log 2. The oracle loss is h(p), with h the binary entropy in nats. Thus the worst-world expected excess per target row is at least

**τ(1−ε)ᵏ [log 2−h(p)].**

The maximum of the two worlds’ risks is at least their equal-prior average. Here log 2−h(p)=.218096 nats per rare row. A neutral .5 forecast attains this conditional minimax value. A forecast fixed at p pays .952723 excess nats on a rare row in the opposite world. These are scores for hypothetical forecasting rules that issue on 01. If training can never reveal rare A, the same two response worlds give identical data at every sample size, and the minimax value is exactly τ[log 2−h(p)]. Seeing the rare cell in an input suffices to refute an invalid support declaration even in this case.

### Accounting for informative rare labels

The bound using no labels leaves information on the other tapes unpriced. Let K be the revealed 01 count and S its busy count. K has a Binomial(k,ε) law. Conditional on K, S has a Binomial(K,p) or Binomial(K,1−p) law. With equal prior probabilities, the posterior probability of the high world is π=σ(1.5(2S−K)). Its optimal Bernoulli forecast is q=(1−p)+(2p−1)π. The **exact minimax excess** per new target row is τ E[h(q)−h(p)] over that equal-prior mixture of counts. Strict propriety gives the Bayes optimum, and swapping the worlds and flipping the rare labels leaves its two world risks equal, which proves minimax optimality. With a grid-restricted prediction, replace h(q) by the minimum cross-entropy of q against the grid forecasts σ(d). Symmetry gives the corresponding minimax grid rule, with symmetric randomization if needed at a tied grid boundary.

The following finite example takes n=256 observed feature rows, k=192 prespecified label-revealing positions and ε=1/128. The other 64 release no A. These are illustrative counts for a four-block history. A previous rare label informing an installed learner or its bank would have to be included. The calculation prices one new target prediction or a frozen batch before any new informative feedback.

| Target 01 incidence | Bound from no revealed rare A | Exact unrestricted minimax | Exact grid minimax |
|---|---:|---:|---:|
| 1/128, same as training | .024189 | .064205 | .064923 |
| 1/4, transfer | .774047 | 2.054573 | 2.077538 |

Values are excess nats per 64 target hours. The probability of no rare released A is .221820. The probability of fewer than eight such labels is .999846, so the study’s eight-per-cell support requirement would almost always block a newly fitted four-cell expansion on this single window. A nonzero count below eight can already help prediction in the unrestricted decision problem. Without any informative training opportunity the transfer figure rises to **3.489530**. The 32-fold change between target rows in the table follows from their relative rare-cell mass, with the same source information and conditional laws.

The masks matter in two distinct ways. If a missing measurement removes only the A label, a recorded input still gives support evidence. If labels never release on 01, arbitrarily many rows can leave its two response laws observationally identical. The binomial example presumes independent input opportunities on the designated positions. Calendar-day masks, correlated feature blocks and windows opened adaptively from earlier releases require their own exposure calculation. The registered ordered-threshold pair has a pointwise domain certificate, so none of the hypothetical positive 01 rates in this example apply to that pair under the registered encoding.

The standard-library checker enumerates every four-cell support path through length five with rational arithmetic. It independently enumerates all 243 five-opportunity label records and checks the two world risks against the count formula, then evaluates the larger example. [Executable check](check_identification.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_25/theory/check_identification.py
~~~
