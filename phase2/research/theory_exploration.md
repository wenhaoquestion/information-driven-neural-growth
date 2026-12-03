# Independent theoretical exploration, Phase II

Owner: independent theory agent. This records research outcomes, not private reasoning. Phase I files were read but not modified. Both Phase II briefs were read in full.

## Directions considered before selecting a main contribution

1. **Information balance for representation replacement.** The exact Bayes-risk change is `I(Y;W|Z)-I(Y;Z|W)`. This chain-rule identity is standard and its empirical analogue requires counterfactual candidate learning. A validation safeguard can certify a bounded predictive gain, but would not by itself be a substantial new theorem. Deferred as a supporting principle.
2. **Gradient-residual accessibility of information.** A feature can contain target information without its available parameter perturbations yielding descent. Neural splitting has a pre-existing exact second-order criterion (Wu, Wang and Liu, NeurIPS 2019), so rediscovering its matrix is not novel. A stronger possibility is to identify precisely which observations a controller needs to choose a helpful split, with a finite-sample boundary and an actual neural counterexample. Selected.
3. **Information-invariant computational accessibility.** Invertible representation changes preserve Shannon information while changing restricted-decoder difficulty. Predictive V-information already explicitly addresses this general distinction (Xu et al., ICLR 2020). A general critique of Shannon information here would be insufficiently new. Deferred.
4. **Higher-order parity.** Residual information can be orthogonal to all low-order parameter directions. Parent independently proposed and owns this direction. The present agent checked the odd-parity symmetry obstruction and cautioned that untied post-split training can break the imposed symmetry. General parity learning difficulty and signed splitting are established literature; only exact operation-specific separation is a candidate new restricted result.

## Selected theorem package

`phase2/manuscript/activation_observation.tex` contains complete proofs of:

- Two full-support binary tasks with identical scalar activation/label/residual observation laws but opposite optimal split directions in a concrete one-hidden-unit tanh network.
- A true one-unit parameter local-minimum manifold under an explicit signal bound, avoiding a merely stationary-point claim.
- An exact finite-displacement, randomized-controller impossibility: no rule using only those observation laws can achieve negative expected immediate risk change uniformly over the two tasks.
- A context residual second-moment statistic that gives strict descent at either task, with a closed-form gain.
- A finite-sample upper bound and matching order lower bound for high-probability structural descent, `Theta(eta^-2 log(1/delta))` for fixed small eta. The lower bound allows full input-label data and arbitrary randomized rules selecting the split.

These results concern the immediate realized log loss after a specified parameter operation, not unlimited subsequent optimization. Input activations are legitimately accessible to an implemented controller; the impossibility is only for the explicitly restricted scalar observation channel. It does not say physically local learning is impossible, since a unit may have access to presynaptic input coordinates.

## Nearest primary literature inspected

- Wu, Wang, Liu, *Splitting Steepest Descent for Growing Neural Architectures*, NeurIPS 2019. Full primary PDF opened: https://proceedings.neurips.cc/paper_files/paper/2019/file/3a01fc0853ebeba94fde4d1cc6fb842a-Paper.pdf . Their splitting matrix and symmetric minimum-eigenvector split are inherited; they also explicitly note that a zero minimum splitting eigenvalue requires higher-order information. Do not claim the residual-Hessian score itself as new.
- Wu, Ye, Lei, Lee, Liu, *Steepest Descent Neural Architecture Optimization: Escaping Local Optimum with Signed Neural Splitting*, arXiv:2003.10392. Primary abstract opened: https://arxiv.org/abs/2003.10392 . Negative output weights can remove positive-splitting stability in their setting. A signed finite-difference birth must be compared to this prior result, not marketed as the discovery of signed splitting.
- Wynne-Jones, *Node Splitting: A Constructive Algorithm for Feed-Forward Neural Networks*, NIPS 1991, primary proceedings page inspected: https://proceedings.neurips.cc/paper/1991/hash/0fcbc61acd0479dc77e3cccc0f5ffca7-Abstract.html . Node splitting and Hessian-based criteria predate modern differentiable architecture search; the abstract reports failures of units returning to their original positions.
- Xu, Zhao, Song, Stewart, Ermon, *A Theory of Usable Information Under Computational Constraints*, ICLR 2020, primary preprint and PDF inspected: https://arxiv.org/abs/2002.10689 and https://arxiv.org/pdf/2002.10689 . The distinction between Shannon information and prediction under a restricted model family is already explicit here; it is not a new conceptual discovery of Phase II.
- Ding, Li, Sun, *A Geometric Characterization of the Stationary Plateau for Two-Layer Neural Networks*, arXiv:2606.04327 (June 2026). See the exact nearest-result audit in `high_order_review.md`; this late search discovery materially narrows the novelty claim about a vanishing child weight.

Novelty statement is deliberately limited: the exact two-task observation-channel theorem, finite-displacement guarantee, and its sample lower/upper comparison were not found in these targeted primary-source searches. The general logic of indistinguishability, the hypothesis-testing inequalities, and the splitting Hessian are established tools. Search remains limited and the package should not be called a general impossibility for information-guided adaptation.

## Independent review requests supplied to parent and experiment agent

- Use b=0.5 and eta=0.15 to satisfy the explicit local-minimum condition (threshold approximately 0.2127). An earlier illustrative suggestion b=0.7, eta=0.2 did not establish this stronger condition and was superseded before the final experimental configuration.
- The immediate no-free-improvement statement is exact, but an optimizer that sees full inputs can subsequently overcome the activation-only controller's disadvantage. Save both immediate and post-training risks.
- Compare same final width and both update-matched and compute-aware resources. A favorable initialization is part of this operation and should be measured separately from eventual architecture advantage.
- Residual covariance accesses coordinates absent from the scalar controller; disclose this information difference instead of presenting it as a more accurate estimator of the same scalar entropy.
