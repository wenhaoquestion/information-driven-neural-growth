# What one nominated split review certifies

Conditional on its original nomination, a guarded split qualifies with probability at most **5% under a correct incumbent I** and **10% under a correct refitted parent P**. The two thresholds inspect the same labels. Under either rule a correctly specified I can also lose to a fallback P, giving **10% as an upper bound for any edit** when fallback is enabled. These statements require a model for the released A readings, and describe one ticket. They do not equate a decision with evidence of physical heterogeneity or with a gain on future service. [Registered decision](../BRIEF.md) · [Native closure and dispositions](../prototype/gate_head.py)

## Factorization at the original close

Condition on the history that picked the split, the feature, the three fitted trees and all other information available at nomination. For prospectively issued A marginal $u$, write $f_u(y)=u^y(1-u)^{1-y}$, with all probabilities strictly interior. At each consumed release the gain $g(U,V)$ adds $\sum_{i\in S}\log[f_{u_i}(Y_i)/f_{v_i}(Y_i)]$, where $S$ contains the same valid, released A readings for all three forecasts. Heldout A and south/partner labels contribute no factors. Each forecast is the original probability for that issue. Trees stay frozen for the review, while the direct base can vary across hours and issues. Pointwise cancellation gives

$$
g(T,I)=g(T,P)+g(P,I),\qquad L_{TI}=L_{TP}L_{PI},\quad L_{UV}=e^{g(U,V)}.
$$

One sufficient null under V specifies each released binary conditional probability as $v_i$, given the earlier information used for the product, including the design and valid set when they are conditioned upon. Conditional independence with the issued Bernoulli marginals is sufficient. An outcome-dependent validity mechanism requires the law conditional on validity, or a likelihood for the full observation mechanism. Correct marginals before such selection need not be correct afterwards. Conditioning on future side information that reveals labels also changes the null. On either release clock, a more direct sufficient condition is that each next consumed panel's LR factor has conditional mean at most one given the past. The empty-panel factor is one. Under this condition the product is a nonnegative supermartingale starting at one.

In the fully specified likelihood case, the joint density along a finite path factors into the predictable observation/design kernels common to the three worlds and the binary kernels specific to U, V. Their ratio on a stopped prefix is $L_{UV,\tau}$. This requires that any likelihood-bearing information beyond the scored A outcomes has the same conditional kernel in all worlds, or that it is validly fixed as design. Summing prefix probabilities gives, for every event $D$ determined at closure,

$$
\Pr_V(D)=E_U[\mathbf 1_D/L_{UV,\tau}].
$$

The prefix ends at the first consumed release with $g(T,I)\ge\log20$ or $g(T,I)\le-\log20$, otherwise at the fourth release. A shorter administrative censor cannot qualify either alternative. An empty release counts toward the horizon. The incremental test and parent fallback are evaluated **at that close**. An earlier incremental crossing alone has no effect. Lagged issues still in flight at closure contribute nothing to that ticket. Terminal qualification is counted in the bounds below. An installation or actual service requires additional conditions and is a subset of qualification. [Native release handling](../prototype/gate_head.py)

## The reference law determines the bound

Let $D_T,D_P$ denote the disjoint authoritative choices of T and P in the indicated policy. At its event, each qualifying LR exceeds or equals its threshold. Ville's inequality, or bounded optional stopping followed by Markov's inequality, yields the following per-ticket bounds. The same argument covers a truncated set of release opportunities. [Howard et al., *Time-uniform, nonparametric, nonasymptotic confidence sequences*](https://doi.org/10.1214/20-AOS1991)

| Reference and qualifying event | Upper bound |
|---|---:|
| True I, split T under either policy | 1/20 |
| True I, fallback P under either policy with fallback | 1/20 |
| True I, either edit with fallback | 1/10 |
| True I, any edit with fallback disabled | 1/20 |
| True P, guarded split T with either fallback setting | 1/10 |
| True T, whole-nominee lower-boundary crossing | 1/20 |
| True incumbent, ordinary one-candidate refit or merge qualification at log 10 | 1/10 |

For the two alternatives against I, their union is bounded by summation. Equivalently, $(L_{TI}+L_{PI})/2\ge10$ whenever either is chosen. When exact likelihood factorization holds, the stopped-prefix formula strengthens the individual bounds to $\Pr_I(D_T)\le \Pr_T(D_T)/20$, $\Pr_I(D_P)\le \Pr_P(D_P)/20$, and, for the guard, $\Pr_P(D_T)\le \Pr_T(D_T)/10$. Since $D_T,D_P$ are disjoint, under I the any-edit bound is also $(1+\operatorname{TV}(\mathbb P_T^{\tau},\mathbb P_P^{\tau}))/20$, where TV is total variation of the two stopped path laws. The simpler bounds need only the corresponding supermartingales. A keep at horizon or a failed incremental test under true T is outside the lower-boundary guarantee.

Under the composite structural null that **one of I or P is correct throughout the review**, the guarded false-split bound is the larger of 1/20 and 1/10. If the choice of reference world is random at nomination with probability $\pi$ on I, the bound is $\pi/20+(1-\pi)/10$. Indeed, at guarded qualification under a fixed path mixture the LR against that mixture is $[ \pi/L_{TI}+(1-\pi)/L_{TP}]^{-1}$. A reference that switches across rows or an arbitrary unsplit truth requires separate justification. If P equals I, the whole threshold implies the incremental one and both policies agree. If T equals P, the incremental gain is exactly zero and only the unguarded rule can choose T. The two tests can share every random fluctuation.

## Finite examples on the native grid

All fixtures use a root incumbent, one eligible binary predicate and four historical panels with 256 valid A labels in total. Historical counts below are successes/observations in the low and high children. The checker verifies the optimal grid fits and that the nominated split beats the best unsplit refit on the history. Every specified label history has positive probability under the stated interior laws with the features/valid sets fixed. These are conditional ticket constructions with prescribed incumbent and design. The reported probabilities concern fresh-label randomness. [Executable enumeration](check_evidence.py)

| Base logit | Incumbent offset | Historical low, high | Refitted P offset | Split T offsets | Fresh result |
|---:|---:|---|---:|---|---|
| +1 | −1.5 | 124/248, 8/8 | −1 | −1, +1.5 | True P, guarded T qualifies on 20/256 paths by four releases (7.8125%). |
| 0 | −1.5 | 4/8, 224/248 | +1.5 | 0, +1.5 | True P, guarded T qualifies on the first release with probability 0.002640, unguarded with 0.9999999991. |
| 0 | −1.5 | 4/8, 224/248 | +1.5 | 0, +1.5 | True unsplit offset 0, guarded T qualifies at the first release with probability 0.610005, unguarded with 0.709291. |
| 0 | −1.5 | 25/248, 7/8 | −1.5 | −1.5, +1.5 | True fair coin, rowwise equal expected losses for I,P,T, yet both split rules qualify on the first release with probability 0.430025. |
| 0 | 0 | 48/128, 80/128 | 0 | −0.5, +0.5 | True I=P and independent fair labels, both split tests pass on the first release with probability 0.008429. |

The first example has two valid high-child readings per release and 62 unavailable. Enumerating eight independent fair labels gives 16/256 paths qualifying at release two and 4/256 at release four. The checks verify the likelihood ratio on every stopped prefix and recover guarded T probabilities 0.023039, 0.078125 and 0.904057 under I, P and T respectively. Even for this genuine split with distinct P and I, the 5% incumbent bound cannot be transferred to the true parent. In the other examples a fresh panel has 32 readings per child. The unsplit offset 0 in the third row lies strictly between the two historical unsplit forecasts. T improves the misspecified forecast on one child even though the underlying law is homogeneous.

A weaker directional null can still support a valid test. If the actual row conditional mean is $r$, then

$$
E_r[f_u(Y)/f_v(Y)]=1+(r-v)(u-v)/(v(1-v)).
$$

When $(r-v)(u-v)\le0$ on each predictable scored atom, the row product against V remains a supermartingale. For a guarded T bound it suffices for one whole comparator process to be valid through the ticket. For the any-edit bound against I both comparisons must be valid against I. A statement only about expected *log* gain gives no such moment inequality. In the fourth example each high-child success multiplies the split LR by $e^{1.5}$, each failure by $e^{-1.5}$, so 17 of 32 fair successes suffice. In the last example the two references coincide and 42 of 64 favorable labels suffice. Its first-look probability already exceeds the proposed product bound 0.05 × 0.10 = 0.005.

## Within-panel dependence and fresh nomination

Keep the last example's correct fair marginal for every row. Let one fair bit decide whether all 64 labels match their assigned split orientation or all 64 oppose it. Each outcome makes the registered whole score cross one boundary on the first release. The spurious split wins with probability **1/2**. For a panel of at most $M$ valid rows with conditionally correct marginals and arbitrary within-panel dependence, pad with neutral factors and apply conditional Hölder to obtain $E[\exp(g_{\mathrm{panel}}/M)\mid\text{past, design}]\le1$. This uses the past-conditional marginals on each new panel. It supplies a bound for a differently scaled score. The registered score retains its original thresholds. Here $M=64$ in the controlled examples. Public monthly panels can be larger.

For a prechosen stump on 64 fair independent rows, the last example gives $p=0.008429095$. Suppose instead the 12 feature columns are independent fair signs, independent of the outcomes, and an analyst chooses the best of 12 preoriented stumps **after seeing these same labels**. Conditional on any label vector, the 12 alignment counts are independent binomials and the crossing probability is $1-(1-p)^{12}=0.096589$. Ranking one nominee on already released fit history, then using original fresh issues, avoids this form of selection. Comparing the two decisions on one original history describes that ticket. Once an edit changes later nominations, the per-ticket bounds concern each later ticket in its own history.

Repeated fresh nominations also create repeated opportunities. Even 100 independent one-look opportunities with the fixed-stump probability above give $1-(1-p)^{100}=0.571079$ for at least one pass. This illustration makes no claim about independence or the re-nomination rate in the registered policies. Conditional bounds on a sequence of adaptively initiated tickets give a union bound by the sum of their local error allowances, accounting for which nulls apply at nomination. The number of installed edits, a site's dependence structure, and future gains after a terminal decision cannot be inferred from the nominal cutoff.

Run `.venv/bin/python -B research/growth_coordination_20261120/round_22/theory/check_evidence.py` from the repository root. The checker imports the production offset grid, closure and disposition functions and reads no deployment results.
