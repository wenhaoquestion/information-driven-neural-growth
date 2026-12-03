# How much can a fixed X stump gain, and what does learning it cost?

The second phase of the alternating law can be represented exactly by one X stump with offsets **(0,+1.5)**. Per 64-hour panel it saves **3.59463 expected A-loss nats** against the best grid root, +.5. Of that gain, **3.41090 nats require information about X** even if a predictor can use the common base arbitrarily. The remaining .18372 comes from the limitations of a single grid offset. Under the preceding common +1 drift, the best root already equals truth. [Registered phase definitions](../prototype/PROTOCOL.md) · [Finite cube and price checker](check_benchmarks.py)

## Population capacity on the same physical hours

Average over eight equiprobable combinations of H, independent exogenous V, and X. The native marginal is m=q₁₁+q₁₀. A root issues f_b(m)=σ(logit(m)+b). The known-X architecture always has the same two children, each with a registered offset. For true busy probability p, price each forecast f by −p log f−(1−p)log(1−f). The checker enumerates 11 roots and all 121 X-offset pairs, including equal children. Given H,V, the optimal unrestricted forecast without X is the average of the two true child probabilities by strict propriety. A convex probability mixture of the two corresponding constant-offset roots attains this lower bound. Here A-log-loss differences also equal full-joint differences because all laws and these experts preserve the same B-given-A conditional.

| True regime | Optimal X offsets, low / high | Best grid root | Root loss | Optimum without X | X-stump loss | Expected busy hits out of six, root / stump |
|---|---|---:|---:|---:|---:|---:|
| Stable | 0 / 0 | 0 | 42.40332 | 42.40332 | 42.40332 | 4.00006 / 4.00006 |
| Common | +1 / +1 | +1 | 34.88757 | 34.88757 | 34.88757 | 5.06786 / 5.06786 |
| Symmetric subgroup | −1 / +1 | 0 | 43.19349 | 43.11104 | 36.39156 | 3.80561 / 5.05834 |
| Asymmetric subgroup | 0 / +1.5 | +.5 | 39.06904 | 38.88532 | 35.47442 | 4.69894 / 5.39118 |

Losses are nats per panel. For six-of-64 scheduling the checker prices each tied score group by its mean true rate and its expected number selected, using the binomial counts of hours at or above that score. On the alternating law the gain in expected busy hits from knowing X therefore arises in the last 96 panels. A root’s common monotone offset never changes the rank of hours relative to m.

Two uses of “fixed” lead to different full-deployment benchmarks. A **fixed function** has one set of offsets for all 192 scored panels. Its hindsight optimum minimizes the risk under the duration-weighted mixture of phase probabilities. A **fixed topology with phase-aware coefficients** may choose new grid values exactly when the truth changes. It pays no discovery or delay penalty. Neither comparator has learned those choices from four releases.

| Law | Fixed root | Fixed X offsets | Fixed-function loss, root / stump | Phase-aware loss, root / stump | Phase-aware gain on independent 25% A audit |
|---|---:|---|---:|---:|---:|
| Common then asymmetric subgroup | +.5 | +.25 / +1 | 7,498.76 / 7,313.15 | 7,340.34 / 6,995.25 | 86.27 |
| Uniform | +1 | +1 / +1 | 7,167.22 / 7,167.22 | 6,938.92 / 6,938.92 | 0 |
| Persistent subgroup | 0 | −1 / +1 | 8,267.86 / 7,412.24 | 8,267.86 / 7,179.56 | 272.08 |
| Transient subgroup | 0 | −.125 / +.125 | 8,154.08 / 8,148.47 | 8,154.08 / 8,045.25 | 27.21 |
| Stationary | 0 | 0 / 0 | 8,141.44 / 8,141.44 | 8,141.44 / 8,141.44 | 0 |

All risks include the first 32 stable scored panels. On the transient law the subgroup lasts only 16 panels and the remaining 144 are stable. The last column is one quarter of the all-hour expected gain under independent random withholding. Actual seed-specific hash masks and learned policies determine the registered outcome.

## Paying for estimation and for a longer review

Knowing X in advance reduces grid fitting to two sets of eleven leaf loss sums. Knowing the generating offsets as well removes even that fit. The deployed bank has no such privilege. It combines **1,331** distinct functions, with prior 1/2 on base and 1/2660 on every other expert, using likelihoods from its latest four released panels. A nominated grid stump can belong to the dictionary and still receive very little current weight. Over 192 scored issues the bank emits 16,355,328 expert-hour equivalents. With 75% A visibility it scores 12,266,496 expert-hour equivalents in expectation, using the actual count of known A in any realized run. Four binary64 score vectors occupy 42,592 bytes plus 10,648 bytes for the prior. Grouped numerical contractions reduce actual operations per expert-hour equivalent.

The two registered primary rules pay for the **same three functions** on an identical fallback-enabled split review. Each tests the same W boundary and closes on the same release. The guarded rule also compares the existing T-versus-P gain with ln 10. A different subsequent path may issue or score more distinct parents and nominees. The more patient alternative in the finite study may consume extra releases and reuse already-issued overlap shadows. For an interior review with delay L and close j, min(4,j+L−1) prospective shadows have issued. In the 48-known-A fixture, under true T patience consumed .33977 extra panels on average. It needed .27330 additional **issued** shadow panels at delay two and .33977 at delay one. Under true P the corresponding counts were .27721 consumed, .14294 issued at delay two and .27721 issued at delay one. These are hypothetical increments for the analytical patient rule. [Four-release stopping calculation](PATIENCE.md)

## What the learned bank actually served

The 24 original common-then-subgroup streams give the following expected A losses in nats per 64 issued hours. The probabilities were issued before feedback. The assessor prices them using each hour’s true probability. The two oracles use the same realized covariates with their population-optimal phase coefficients. [Original archive manifest](../prototype/results/controlled.json)

| Phase | Root, delay 2 / 1 | Bank, delay 2 / 1 | Oracle root | Oracle X |
|---|---:|---:|---:|---:|
| Stable | 42.443 / 42.442 | 42.438 / 42.438 | 42.394 | 42.394 |
| Common | 35.583 / 35.344 | 35.673 / 35.581 | 34.871 | 34.871 |
| Asymmetric subgroup | 39.187 / 39.188 | 35.875 / 35.830 | 39.057 | 35.466 |

In the subgroup phase the bank recovered 3.312 and 3.358 nats per panel against the learned root. Over the entire stream it scored 12.275 million expert-hours per seed on average. The corresponding candidate-score row counts for root, unguarded and guarded were .253, 11.738 and 16.455 million at delay two and .286, 13.723 and 20.452 million at delay one. These are different units of model work. Mean native times from construction through terminal release, in root / bank / unguarded / guarded order, were 90.52 / 96.50 / 94.69 / 92.70 ms and 94.24 / 97.67 / 108.00 / 108.16 ms. Separate replay of the decision arithmetic on the same 95 closures took 62.18 and 62.19 ns per closure for unguarded and guarded. Constructing, lifting and scoring a distinct parent cost 14.44, 14.30 and 3.63 µs per consumed panel. [Runtime receipt](../prototype/results/runtime.json) · [Decision component prices](../prototype/results/gate_costs.json)

The first command reproduces the population table using the standard library. The second also checks the finite patient calculation, standalone timing receipt and original archive.

~~~sh
python3 -B research/growth_coordination_20261120/round_22/theory/check_benchmarks.py --population-only
.venv/bin/python -B research/growth_coordination_20261120/round_22/theory/check_benchmarks.py --archive
~~~
