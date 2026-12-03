# How to verify that two interactions improve the forecast

The registered gate asks whether a nominated residual improves its incumbent on one fresh set of outcomes. On the controlled additive law, with the correct anchor and nominee, the gate passes on about **84.5%** of 64-row blocks. A stricter diagnostic asks whether that same joint forecast beats **every one of the 265 single entries** by the threshold. In 16,384 independent windows, **66.19%** passed that comparison. Both use the same forecasts and outcomes. Only the first rule governs installations. [Gate and clocks](GATE.md) · [Diagnostic checker](check_evidence.py)

## Compare the functions and their issued losses

For a valid case let the issued logits for protected growth and single-slot repair be \(s_G=h+A+B\) and \(s_R=h+D\). Here letters denote signed offsets evaluated at the case, including zero for an empty slot. With \(\psi(s)=\log(1+e^s)\), observed Bernoulli loss is \(\ell(s,y)=\psi(s)-ys\). Write \(p_*\) for the conditional probability of a positive outcome given the issued features, history, and any validity information used in the comparison. Then the exact paired contrast on any scored row is

\[
 \ell(s_G,y)-\ell(s_R,y)
 =D_{\rm KL}(p_*\Vert\sigma(s_G))-D_{\rm KL}(p_*\Vert\sigma(s_R))
 +(p_*-y)(s_G-s_R).
\]

The last term has conditional mean zero. This prices selection and delay using the probabilities actually issued. In the controlled stream \(p_*\) is known. In the bridge replay it is unknown. A sum over valid hours still gives an observed paired loss difference under arbitrary within-month dependence. A sampling law for its uncertainty needs additional assumptions.

A second term can improve the total policy comparison in several ways. The following checks distinguish them.

1. Reconstruct the summed offsets from the original IDs, covariates and base. Compare the full column of \(A+B\) with every permitted empty or single column on the intended issue rows and separately on valid rows. Zero distance means an identical forecast at every compared row. A nonzero distance can come from two collinear terms that combine to an unavailable magnitude. Count two independent directions only when the two signed columns have rank two on the stated support. On the full signed cube orthogonality identifies the signed coefficients. [Full-cube proof](CAPACITY.md) · [Calendar geometry protocol](../checks/calendar_capacity_protocol.md)
2. Score the predeclared shadows \(h+A\) and \(h+B\), along with \(h+A+B\), on the same fresh valid outcomes. Improvement over both shows that removing either term worsens loss for that pair on those cases. To explain an observed growth-minus-repair difference, set \(C=A\) when the residual is empty and \(C=B\) otherwise. Subtract and add \(\ell(h+C,y)\). This gives the effect of serving both selected terms and the effect of choosing a different one-slot entry from repair. Count only issued exposure after installation, retaining the zero-exposure and terminal events in the audit. [Lead's paired-loss identity](../checks/coexistence.md)
3. Compare with the actual single-slot policy and both fixed warm controls over the full evaluation window. The immediate residual and the bank quantify what changes with waiting and mixing. Report failed or deleted residuals and commissioning/search costs. On the controlled law the best allowed one-slot oracle gives a further capacity benchmark with free knowledge of the law. [Registered comparisons](../BRIEF.md) · [Representable laws and bank](CAPACITY.md)

Both ablations can lose even when another single interaction predicts better. Set \(h=0\), let distinct pair products \(U,V\) be independent fair signs, and use the forecast at logit \((U+V)/2\). Give a third product \(W\) the sign of \(U\) when \(U=V\), and a new fair sign otherwise. These columns can be realized as three distinct pairs of signed inputs on a restricted support. Let the truth be \(\sigma(W)\). The joint logit takes three distinct values and its two columns have rank two. No allowed single signed product can reproduce all three values. The joint risk is **0.637675145**, each half-term alone costs **0.666312340**, yet the third single entry costs just **0.582203109**. Structural distinctness, improvement over both ablations, and superiority to the best single are separate empirical comparisons. [Exact enumeration](check_evidence.py)

## Testing a whole single-entry family on fresh labels

The two ablations give a finite-sample check for the specific alternatives in the brief. Suppose the prescribed true residual is \(W=-CD\), the retained term is \(U=+AB\), and the only two possible changed laws are addition and disjoint replacement. The registered comparison against \(h+U\) passes about 84.48% of additive blocks and 91.04% of replacement blocks. With equal prior probabilities and the nominee fixed independently of these fresh rows, observing that one pass leaves only **48.13%–48.14%** probability that both interactions persist.

On the *same* block, also compare \(h+U+W\) with \(h+W\), which tests retaining the anchor. Under addition, exchanging the two independent fair terms exchanges the ablations, so each pass probability exceeds 0.844784. The union bound on their failures gives at least **68.95%** probability of passing both. Under replacement, \(h+W\) is the truth. Adding the now irrelevant \(U\) has the same null distribution as adding a spurious independent pair to a correct anchor in the unchanged law. Thus the probability of passing both is at most **0.903%** on a fresh 64-row block. These bounds use the specified IID generator and allow the two test statistics to be dependent. [Finite convolution and symmetry check](GATE.md) · [Executable bounds](check_gate.py)

For a predeclared validation window, let \(L_G\) be the protected forecast's joint likelihood for its valid outcomes. Let \(L_j\) be the corresponding likelihood for each of the 265 empty or single forecasts at the same issued bases. Consider

\[
 E=\frac{L_G}{\max_j L_j}
   =\exp\{\min_j[\mathrm{loss}_j-\mathrm{loss}_G]\}.
\]

Under the null that some **fixed** single entry \(j\) provides the conditional law, \(E\le L_G/L_j\). If the denominator specifies the correct joint conditional label law and the numerator is a normalized predictive law, the dominating ratio has expectation one. Markov's inequality gives \(\Pr(E\ge10)\le0.1\) under every member of the union. Searching the null dictionary in the denominator is conservative. Opening the numerator with previously received data is allowed. Selecting it using the same test outcomes would require a separate justification.

The product of issued hourly Bernoulli probabilities is a joint likelihood only under appropriate conditional-label assumptions. It suffices that given the sealed panel and its validity mask the valid labels are independent and one fixed dictionary entry gives their true probabilities. Across blocks, the base and numerator may adapt to available receipts if they specify sequential conditional predictive factors given the full earlier label history. This condition matters when earlier, unread blocks remain outstanding. For a null that can switch its one entry at each block, replace the denominator by the product of the within-block maximum likelihoods. It then dominates the likelihood of every admissible switching strategy. For a fixed null, continuously accumulating the same likelihood ratios permits a time-uniform bound by the maximal inequality for nonnegative martingales. Restarting tests at each opening gives a fresh per-review bound under their respective conditional nulls. [Conditional validity and repeated reviews](../../round_12/theory/BLOCK_TEST.md) · [Failure with pairwise independent hours](../../round_12/theory/DEPENDENCE.md)

The test rejects a specified family of predictive laws. Loss relative to a deployed policy still depends on future exposures. Neither an inaccurate one-slot dictionary nor a competing probability bank must give the correct law for this comparison to have a well-defined observed score. A claim about false qualification does require a stated null.

## Finite power on the controlled additive law

Fix the correct protected forecast \(p=\sigma(h+U-V)\) before the validation window. Suppose the \(n\) rows have fresh independent signs, exogenous offsets and conditional labels. For each single candidate with forecast \(q_j\), define its one-row affinity

\[
 a_j=E_X[\sqrt{p q_j}+\sqrt{(1-p)(1-q_j)}].
\]

Under the true protected model, \(E\sqrt{L_j/L_G}=a_j^n\). Failing the all-singles threshold requires at least one \(L_j/L_G>1/10\). Markov and the union bound give the lower power bound \(\max(0,1-\sqrt{10}\sum_j a_j^n)\). This is a bound for one fixed comparison window and one fixed correct numerator. Conditional on a particular feature panel, each power becomes a product of the row-specific affinities. The 64 unrelated edge characters have the same marginal affinity at each magnitude and sign. The checker retains their full multiplicity and uses interval arithmetic for all 265 terms.

| Fresh valid rows | Guaranteed probability of passing against every fixed single |
| ---: | ---: |
| 64 or 128 | 0 from this bound |
| 192 | At least 85.37% |
| 256 | At least 97.21% |
| 320 | At least 99.39% |

A separate 64-row simulation used IID windows and a fixed generator seed outside the registered study. The intervals below quantify simulation uncertainty for this diagnostic. The numerator and the comparison sets were fixed in advance of these draws.

| Sealed comparator, same 16,384 windows | Passes | Fraction | Exact binomial 95% interval |
| --- | ---: | ---: | --- |
| Warm anchor \(+U\) | 13,869 | 0.8465 | [0.8409, 0.8520] |
| Both ablations \(+U,-V\) | 11,380 | 0.6946 | [0.6875, 0.7016] |
| All 265 singles including empty | 10,845 | 0.6619 | [0.6546, 0.6692] |

These are diagnostic tests of a prescribed correct nominee under the synthetic generator. The Spokane registration uses the fresh head-to-head rule. Its monthly labels do not supply evidence for an independent-hour likelihood model by themselves. [Original public registration](../evaluation/PROTOCOL.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_13/theory/check_evidence.py --simulate
~~~
