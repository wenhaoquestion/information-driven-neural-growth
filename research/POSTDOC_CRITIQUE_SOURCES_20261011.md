# Postdoc critique: source-grounded interpretation

2026-10-11. Read-only review of the existing assessment and Phase9 bridge, with primary-source checks. This is a research recommendation, not a new experiment or novelty certification.

## Judgment

The critique identifies a real missing argument. Ordinary nonlinear networks learn their hidden features while their architecture remains fixed. Therefore, “representation changes during training” does not by itself motivate adding or deleting neurons. The useful question is whether structural changes improve the attainable accuracy–deployment-cost–total-training-cost tradeoff after allowing a strong fixed network to adapt all its weights.

At the same time, feature learning does not prove structural adaptation useless. Optimizing weights within an architecture and choosing the architecture are different decisions. Whether a particular growth/pruning method earns its overhead is empirical and model-dependent. Neither side establishes necessity in general.

## Five directly relevant primary sources

1. **TINY, Growing Tiny Networks (2024 version)** — [primary paper](https://arxiv.org/html/2405.19816v2). Sections 2–3 define a discrepancy between a desired functional update and updates realizable by small parameter changes, and add neurons to reduce it. This is already a precise framework for asking what growth supplies beyond existing weight updates. The tangent-space obstruction is local: the same fixed network may reach other useful features after larger or longer nonlinear optimization. It must not be presented as a global capacity lower bound. The paper also reports CIFAR proof-of-concept comparisons and treats avoiding repeated architecture search as motivation. This project should compare with that mechanism rather than claiming that feature organization alone creates a new problem.

2. **GradMax (ICLR 2022)** — [authors' institutional publication page](https://research.google/pubs/gradmax-growing-neural-networks-using-gradient-information/). Adds neurons while preserving the learned function at insertion, initializing the new weights to maximize their gradients via SVD. The existence of this method confirms that informed growth during normal training is an established research direction; it does not establish when this project's controller is better. It is a direct algorithmic baseline for a gradient/spectral growth proposal.

3. **MorphNet (CVPR 2018)** — [authors' institutional publication page](https://research.google/pubs/morphnet-fast-simple-resource-constrained-structure-learning-of-deep-networks/). Shrinks a network using resource-weighted activation regularization, then expands layer widths uniformly. It explicitly optimizes architectures subject to resource constraints such as inference FLOPs. “Compact model under a resource budget” is consequently a credible but already occupied problem; the contribution must be a better mechanism or measured frontier, not the goal alone.

4. **Net2Net (ICLR 2016)** — [authors' institutional publication page](https://research.google/pubs/net2net-accelerating-learning-via-knowledge-transfer/). Uses function-preserving widening/deepening to reuse learned parameters when changing architectures. Its stated motivation is wasted repeated training in model-development workflows. This supports avoiding retraining as a practical motivation and supplies an established transformation primitive. A new method still needs to choose useful changes and charge for deciding them.

5. **On Lazy Training in Differentiable Programming (NeurIPS 2019)** — [primary paper](https://arxiv.org/abs/1812.07956). Shows that a scaling choice can make nonlinear models behave close to their initialization linearization; the reported vision experiments perform worse in this lazy regime. Thus “training always substantially reorganizes features” is too universal, while “ordinary fixed-architecture networks cannot learn features” is also wrong. The relevant experiment must specify the actual training regime rather than use either slogan.

## What the present finite-representation results do and do not describe

The project's partition model represents an input by one of K discrete cells and constrains successive capacities by refinement/compatibility. An ordinary hidden representation is a learned vector h_theta(x); fixed vector dimension does not make that mapping fixed, discrete, or nested across training time. Permutations, rescalings and changes in feature boundaries also undermine identifying one coordinate with a unique semantic concept.

The local [Phase9 bridge](../phase9/research_20261007/manuscript/finite_indicator_bridge.tex), especially its “Neuron count and birth alone do not transfer the result” proposition, already documents the strongest caveat: on its one-hot input domain, removing the indicator constraint lets one ReLU represent every posterior value. Therefore leaf count cannot simply be renamed unrestricted neural width. Function-preserving birth also supplies no guarantee about what subsequent training reaches.

For the partition theory, progressively refined quantization, discrete bottlenecks, or tree-like representations are more direct candidate applications. They are not established applications merely by resemblance: one must explain why nesting is imposed, why rebuilding is costly, which ordinary loss is used, and whether the quantified price is substantial. For ordinary trainable networks, a separate dynamical or computational connection is necessary.

## Best initial application hypothesis (recommendation, not a literature result)

**Task-specific compact model training when the required width is unknown, total development/training compute is limited, and the final model must meet a deployment budget.** Start with one concrete task family and an explicit inference latency or memory bound. Compare one adaptive run against a realistic, charged search over fixed widths, plus a strong known fixed architecture. This is a clearer first target than invoking the brain or “every neuron matters.”

The promise is avoiding unnecessary early computation and repeated architecture trials while finding adequate capacity. But an adaptive controller may cost more, converge worse, or arrive at an architecture that trains better from scratch. Those outcomes must remain possible. If a standard pretrained model plus fine-tuning solves the chosen application, it belongs in the comparison.

Continual learning under distribution change is a possible later scenario, not a shortcut to significance: it adds forgetting, replay, task-boundary and long-term memory obligations. Hard on-device training limits also do not automatically favor growth; allocations and optimizer state must fit, and a smaller fixed model may already suffice.

## One decisive experiment

At the same checkpoints of a fully trainable nonlinear small model, compare: (a) continuing ordinary training; (b) spending matched resources on a stronger weight-only update or schedule; (c) random/scheduled growth; (d) the proposed informed growth. Keep future data and optimizer handling controlled for mechanism tests. Separately compare complete methods at equal total compute, including controller estimation, candidate search and failed changes.

The endpoint is held-out risk versus real training time and actual compact-model size/latency. Train the discovered final architecture from scratch as a diagnostic, and compare pruning against both no-pruning and ordinary structured pruning where applicable. A single low validation gradient or apparent plateau is not evidence that additional capacity is required; noise, learning rate, conditioning and optimization time are competing explanations.

Convincing evidence would show a reproducible useful frontier improvement over fully trainable fixed and established adaptive baselines across more than one complexity/budget setting. Equally valuable negative evidence would show that ordinary feature learning erases the proposed advantage. Current finite-partition theorems and the existing quadratic pilot do not yet decide this experiment.
