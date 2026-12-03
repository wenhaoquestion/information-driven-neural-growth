# M2 primary-source boundary

Read 2026-10-25 by `m2_lower` using the research skill as a delegated background task. Scope is deliberately narrow: check the standard divergence ingredients used by the six-state mass-bound proof. The two external primary sources below were opened and the cited passages read. This is not an exhaustive novelty search or an originality certification.

## External primary sources actually read

1. **Proper loss, Jensen risk reduction and Bregman information.** Mark D. Reid and Robert C. Williamson, *Information, Divergence and Risk for Binary Experiments*, JMLR 12 (2011), 731–817, [official full paper](https://www.jmlr.org/papers/volume12/reid11a/reid11a.pdf). Theorem 8 and §4.6, printed p. 750, identify proper-loss Bayes-risk reduction with Bregman information and discuss its Jensen-gap representation. For logarithmic loss the negative Bayes entropy is the present convex generator. Applying that identity within each representation cell gives the weighted Jensen excess used in this project. This is established theory; neither the entropy-risk identification nor the Jensen/Bregman reformulation is an M2 novelty claim. The cited theorem does not supply the six-state hierarchy mass envelope.

2. **KL/Hellinger and KL/chi-square comparisons, with normalization checked.** Igal Sason and Sergio Verdú, *f-Divergence Inequalities*, IEEE Transactions on Information Theory 62 (2016), [authors' arXiv v4 full text](https://arxiv.org/html/1508.00335v4). Equation (17) states the relative-entropy lower bound by order-one-half Hellinger divergence. Equations (53)–(54) define that divergence, and the text immediately afterward distinguishes it from the convention with an extra factor one-half. With natural logarithms, the quantity used in M2 is exactly

   \[
   \mathscr H_{1/2}(P\Vert Q)=\sum_y(\sqrt{P(y)}-\sqrt{Q(y)})^2,
   \]

   so the needed inequality has constant one. Equations (95)–(96) also give KL≤log(1+chi-square)≤chi-square in nats. For Bernoulli distributions this implies kl(v,u)≤(v−u)²/[u(1−u)], used to control the lower-family centroid correction. These comparisons are standard, not new six-state results.

## Internal proof provenance and what was not certified externally

The exact square-root entropy perturbation bound

\[
|\sqrt{\operatorname{Ent}_\mu(u^2)}-\sqrt{\operatorname{Ent}_\mu(v^2)}|
\le\sqrt{2+\log(1/\min_i\mu_i)}\,\|u-v\|_{L^2(\mu)}
\]

was imported from the project's Phase4 `sharp_source_mass.tex`, whose complete scalar log-moment and gradient-integration proof was read. The external sources above are not asserted to contain this exact lemma or its constant. Its proof is internally available and can be restated or precisely cited as a prior project result. Neither the present narrow reading nor the absence of an identified exact match certifies that lemma as externally new.

The upper argument's maximum-mass representative, weighted variance bound, and re-evaluation at old coarse centroids are explicitly derived in `upper_draft.md`. The lower construction reuses Phase4's rare-state asymptotics, while changing the heavy-anchor geometry and proving a complete six-state partition comparison. These are the specific mathematical steps to evaluate; basic information identities and divergence inequalities should not be presented as the contribution.

No external source reviewed here certifies optimality of the numerical leading constant, a stochastic six-state statement, or a total-risk lower bound. The four-heavy construction has a Bayes baseline that dominates its excess costs, so its total-risk price tends to one even while its excess-risk price diverges. The fixed binary Shannon, six distinct original states, retained masses, at-most capacities and unrestricted deterministic hierarchy assumptions must remain explicit.

No broader priority search was performed in this follow-up. The task's scientific result can be mathematically established without labeling it the first such theorem in the literature.
