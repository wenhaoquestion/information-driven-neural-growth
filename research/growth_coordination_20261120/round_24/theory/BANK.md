# Residual risk on the issued stump bank

The fixed crossed correction **d=XZ** has a guaranteed expected advantage over the evolving bare stump bank on each changed interaction block. The guarantee holds for any history of fitted bank weights. It begins before the forward hurdle has seen enough new issues to install a correction.

## A predictable lower bound against the bare bank

Fix the bank weights just before a new block’s covariates arrive. Every expert is constant or depends on a single bit. At the constant original base of 1/2, the mixture probability therefore has the form b=c+Σaⱼ bitⱼ, with coefficients determined by the released history. The signed product XZ has zero mean and zero covariance with each bit under the registered design. Consequently E[XZ b]=0 even when a nuisance stump has most of the weight. On the changed interaction law E[XZ r]=[σ(1.5)−σ(−.5)−σ(−1.5)+σ(.5)]/4=0.22001690, where r is the true A probability. [Generator and bank specification](../prototype/STUDY_API.md)

The expected loss change for any offset d on one row is log(1−b+b exp(d))−rd. Its derivative at zero is b−r and its second derivative is at most 1/4. Thus the correction d=XZ saves at least E[XZ(r−b)]−1/8, or **0.09501690 nats per row and 6.08108 nats per 64 hours** in conditional expectation. The registered residual grid contains both offsets −1 and +1. The single fixed correction supplies this bound without knowing which stump weights have moved. An actual learner must still select the pair, pass its comparisons and serve its offsets. The inequality compares the crossed forecast to the bare bank. [Registered residual grid](../prototype/API.md)

A sharper bound uses the two equiprobable parity groups. Both have the same mean bank probability μ because E[XZ b]=0. For a tilt d=uXZ, apply concavity of log(1+b(exp(d)−1)) in b within each group. Its expectation is at most ½log[1+μ(1−μ)(exp(u)+exp(−u)−2)], which is at most log cosh(u/2). Hence u=1 saves at least **64[0.22001690−log cosh(.5)]=6.39375 nats per 64 hours**. Equality holds for a constant bank b=.5. This choice of u gives the largest bound among the registered positive offsets.

The same expectation applies to a nonempty fixed assessment subset before the current feature shuffle, because each position has the same marginal covariate law. For a realized set of rows, the certificate instead uses that set’s actual mean XZ(r−b). Full blocks balance all four X/Z cells exactly, while finite distractor bits can correlate with XZ on a particular block. The hash-selected assessment subset can also have unequal cell counts. Once the feature rows and bank issues are fixed, the known-law loss comparison averages only over their as-yet-unseen labels.

## A crossed correction can repair an erroneous bank component

A finite example isolates a different effect. Let X, Z and W be independent fair signs and let truth be σ(.5X), so W carries no information about A. Use a mixture with weight a on the correct X stump and 1−a on a nuisance stump σ(1.5W). The table enumerates the grid on the eight feature vectors. In the last row each candidate uses one fixed set of offsets across both bank states, including all four X/W offsets for the crossed model.

| Weight on X | Bare bank | Best global | Best stump, W | Best cross, X/W |
|---|---:|---:|---:|---:|
| .25 | 51.59931 | 51.59931 | 43.33189 | 42.62266 |
| .75 | 43.37515 | 43.37515 | 42.58010 | 42.43646 |
| Equal time in each | 47.48723 | 47.48723 | 44.18790 | 43.47588 |

All entries are expected loss in nats per 64 hours. In the equally weighted periods the cross gains 0.71202 over the best stump. This gain repairs a distortion of a main-effect generator introduced by the particular probability mixture. A crossed topology’s predictive gain alone cannot identify an interaction in the generating logit. [Finite checker](check_bank.py)

## Pricing capacity on actual issued probabilities

For each seed and phase, the checker scans the 11 offsets in each leaf of the global residual, all 12 stumps, and all 66 crossed pairs. All models use the same original b on each hour. It chooses each class’s lowest true-rate loss on the selected rows and then prices those choices on their actual A labels. It repeats the analysis on the original held mask and on all physical hours. These comparisons grant knowledge of the rates and one fixed set of offsets per seed, phase and mask. The registered arms instead estimate penalized fits on released history and can change their offsets at subsequent openings. The phase-wide projection measures attainable risk for its stated class and period.

On the held mask, the original A readings never influence a later bank or residual fit, so their conditional expected loss under independent label resampling is the reported true-rate loss. On all physical hours some labels inform subsequent bank weights. There the true-rate calculation prices the original design and each stored forecast separately. Conditioning on the entire later bank trajectory can reveal information about an earlier released label.

### Measured projections

On the delayed interaction law after block 55, the bare bank captured **31% of the probability-scale X main effect**. Across all 245,760 physical hours, the true mean Xr was .097558 and the residual mean X(r−b) was .067149. The conditional mean r−b was +.06581 at X=+1 and −.06849 at X=−1. The signed Z residual was −.000014, while the signed XZ residual was .220019. Thus a useful one-feature correction remained available, together with a much larger crossed correction.

Each row below gives an equal-seed mean in nats per 64 held readings. The bank column is absolute expected loss. The other columns give the reduction against that same bank, priced first by true rates and then by observed A. The full changed window includes 61,657 held readings for each law and clock.

| Law and clock | Absolute issues | Bank | Global, expected / observed | Stump, expected / observed | Pair, expected / observed |
|---|---:|---:|---:|---:|---:|
| Interaction, delayed | 24–55 | 44.396 | 0 / 0 | .0003 / .0085 | .0006 / −.0038 |
| Interaction, delayed | 56–71 | 44.139 | .010 / −.024 | .839 / .914 | 7.563 / 7.822 |
| Interaction, delayed | 72–215 | 43.992 | 0 / 0 | .568 / .572 | 7.252 / 7.042 |
| Interaction, delayed | 56–215 | 44.007 | 0 / 0 | .588 / .601 | 7.283 / 7.120 |
| Interaction, prompt | 56–215 | 44.024 | .00001 / .0015 | .586 / .599 | 7.295 / 7.133 |
| Main effect, delayed | 56–215 | 43.450 | 0 / 0 | .484 / .474 | .4843 / .4713 |
| Stationary, delayed | 56–215 | 44.409 | 0 / 0 | 0 / 0 | 0 / 0 |

All 24 delayed interaction seeds selected X for their best changed-window stump and X/Z for their best cross. The best cross achieved expected loss 36.724, versus 36.402 at the true rates. In the main-effect control the extra feature improved the best stump’s expected loss by only .00040 nats per 64. On the stationary control all changed-window oracle corrections had zero gain. [Controlled archive and hashes](../prototype/results/controlled.json)

The fixed d=XZ correction saved an average **6.480** expected nats per 64 on all delayed changed rows and **6.492** on their held subset. All 24 full-row seed gains exceeded 6.39375 (range 6.420–6.529). The 24 held gains ranged from 6.263 to 6.658, with four below 6.39375. At delay one, two held gains fell below it. The finite-set Taylor and Jensen bounds held separately on every checked set. This distinction matters when applying an expectation over the current covariates to an already drawn assessment mask.

The checker recovered the original b from the 1,331 saved weights to within 6.67×10⁻¹⁶ across all 96 streams. It reproduced the five residual arms’ 103,680 served issue panels and 146,960 active review-role issue panels from that common b and their saved offset indices. The largest direct probability discrepancy was 2.23×10⁻¹⁶, and every zero-offset row copied b exactly. The checker also regenerated the assessment mask and checked it against the actual release tape. [Controlled archive contract](../prototype/STUDY_API.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_24/theory/check_bank.py --archive
~~~
