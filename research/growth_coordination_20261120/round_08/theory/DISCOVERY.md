# What the search calendar and optimizer cost on the hidden parity source

Under the population model behind the registered design, a growing route incurs **at least 507.45 expected post-change nats above the generating predictor** over 10,240 visits, even granting immediate success at the true pair's first eligible post-change review. The bound allows lucky pre-onset admissions and gives an admitted model credit for arbitrarily good forecasts once its finite learning bound runs out. It compares the actual search-and-training rule to the true conditional probabilities. A full-pair or fixed-four learner still has its own estimation loss. [Controlled design](../prototype/PROTOCOL.md) · [Linear risk proof](LINEAR.md) · [Numerical certificate](check_discovery_cost.py)

## Missing the pair

Write \(V\) for the equally likely baseline logits \(\pm0.4\), \(a\) for the signed warm-anchor bit, and \(u=z_Az_B\) for the signed hidden product. The true post-change probability is \(p_*=\sigma(V+0.65a+1.8u)\). Use independent fresh fair bits, one route, and an independent uniformly shuffled feature ordering. As in the implemented head, the coefficient on the incoming baseline logit is one. Each row's fitted weights and roster use only past labels. The optimum over all signed main effects and any products **excluding the true pair** is \(q_0=\sigma(V+0.34338775a)\). Its expected log loss exceeds the true risk by \(\delta=0.2639401557\) nats on each such visit. Averaging within each parity class removes terms in \(z_A\) or \(z_B\) by symmetry and convexity of logistic loss. This holds even though the model reads both bits. [Derivation, relaxed model and finite-horizon statement](LINEAR.md)

There are 66 distinct pairs. Rank them from 0 to 65 in the fixed lexicographic order. The change starts on deployment visit 2,049, precisely at the start of the 33rd block. Write \(S\) for the permanently admitted pairs at the preceding label. All of them have ranks below 32. The calendar skips a resident's slot **in full**, preserving every other pair's scheduled position. A true pair of rank \(j\notin S\) cannot win a post-change review earlier than

\[
 D_j=64\{1+[(j-32)\bmod66]\}
\]

visits inclusive of onset. Those visits include its unserved evidence window. If it wins on the earliest closing label, its subsequent forecast still has coefficient zero, so at least \(D_j+1\) post-change forecasts pay the representation bound. Early saturation or rejection can only delay this first possible contribution. An already admitted true pair receives zero compulsory delay in this calculation. [Implemented calendar and coefficient transition](../prototype/API.md)

For fixed anchor ID \(a_0\), the true pair is uniform over the 55 ranks \(H(a_0)\) excluding that ID. It is independent of every pre-change decision conditional on \(a_0\), since the pre-change law uses only the warm anchor. If \(|S|\le3\), the conditional lower bound on expected missing-or-zero visits is

\[
 {1\over55}\sum_{j\in H(a_0)\setminus S}(D_j+1).
\]

For a conservative bound independent of the actual early decisions, remove the three largest terms with rank below 32 and in \(H(a_0)\). If \(|S|=4\), search has stopped, so at least \(51/55\) of the conditional hidden-pair choices remain absent for all 10,240 visits, yielding at least 9,495.27 expected missing visits in this case. For each anchor take the smaller bound across cases; then average the twelve anchor values. This gives **at least 1,920.0727 expected missing-or-zero visits**. For comparison, a policy starting the post-change scan with no pairs cannot influence the true coefficient for an average of \(64(66+1)/2+1=2145\) visits if the location is uniform over all 66. This last benchmark assumes an empty roster by design; conditioning on a data-dependent empty roster could change the distribution of the anchor. The finite list of registered PRNG seeds has its own observed delays.

## After a zero-weight admission

Let \(G\) be the shared squared-gradient accumulator after the closing label trains the existing head. Admission appends a zero coefficient for \(u\) and retains the old weights and \(G\). On the next route visit, a copy of that post-label parent issues exactly the same probability. Its residual \(r_1=y_1-p_1\) updates both copies' retained coordinates equally. The new coordinate becomes \(0.2r_1u_1/\sqrt{G+r_1^2}\). Thus the expanded logit minus the continuing parent's logit on the **second** subsequent visit is \(0.2r_1u_1u_2/\sqrt{G+r_1^2}\). Its sign can favor or disfavor that next outcome. Five-offset shadow evidence transfers no trained coefficient. [Lead's two-step check](../checks/coverage.md)

The optimizer imposes a further finite risk cost. Denote by \(b_k\) the new coefficient after \(k\) subsequent labeled updates, \(G_i=G+\sum_{\ell\le i}r_\ell^2\). Since \(|u_i|=1,\ |r_i|\le1\), the triangle and Cauchy–Schwarz inequalities give

\[
 |b_k|\le h_G(k)=0.2\min\{k/\sqrt G,\ \sqrt{k\log(1+k/G)}\}.
\]

Indeed \(\sum_i r_i^2/G_i\le\sum_i\log(G_i/G_{i-1})\). This bound permits every gradient sign to favor the new term.

The expected logistic risk is convex jointly in all main and pair coefficients. At the optimal no-true-pair solution its gradient vanishes in every allowed direction except the true pair, where it is \(-s=\mathbb E[(q_0-p_*)u]=-0.3338396831\). The tangent inequality gives \(R(\theta,b)-R_*\ge\delta-sb\), and propriety of log loss also gives a lower bound of zero. Hence a visit with \(k\) updates since admission pays at least \([\delta-s h_G(k)]_+\) expected excess, conditional on its past. No monotone improvement or convergence assumption enters this argument.

| Accumulator at admission, at least | Subsequent forecast visits with positive lower bound | Sum of the bounds over those visits, nats |
|---:|---:|---:|
| 1 (unconditional) | 8 | 0.96867 |
| 100 | 44 | 5.68911 |
| 400 | 83 | 10.90749 |

To combine the two stages, give every nonresident true rank \(j\) a lower charge \(D_j\delta+0.9686697\). The second term includes the first zero-coefficient forecast. If admission is delayed or fails, the per-visit missing-pair charge \(\delta\) dominates the entire early learning profile at the corresponding times. The horizon extends at least eight visits past every nominal first close, so there is no terminal truncation of this profile. Repeat the anchor enumeration above using these charges, giving zero credit for pre-admitted true pairs and \(10{,}240\delta\) for missing pairs after capacity fills. The result is **507.45058 expected excess nats**. The true full-pair parameter vector is representable as soon as the true term is available. This bound measures work the gate and optimizer have yet to do on the path to that representation. [Numerical enumeration](check_discovery_cost.py)

## What a paid trial can establish

For a favorable power calculation, suppose the true pair receives an entire iid post-change block and the parent remains the fixed warm-law forecast \(\sigma(V+0.65a)\) throughout that block. For each row take \(X=\log P_2(Y)/P_0(Y)\), where \(P_2\) adds \(2u\) to this parent's logit, and \(P_0\) is the parent. The five-component mixture includes this likelihood with weight \(1/5\). A missed admission therefore requires \(\sum X<\log50\), and for any \(c>0\)

\[
 \Pr(\text{miss})\le 50^c\big(\mathbb E e^{-cX}\big)^{64}.
\]

Enumerating the two baseline signs, two anchor signs, two parity signs and both labels gives \(\mathbb EX=0.272264\) nats per row. Taking \(c=0.3427\) yields admission probability at least **0.91224**. If the parent is fixed at the best additive projection \(q_0\), the same calculation gives at least **0.86689** at \(c=0.3121\). These powers are conditional on actually obtaining the trial with that fixed parent. An adapting backbone changes offsets and evidence from row to row. A full roster can prevent the trial entirely. [Sixteen-outcome calculation](check_discovery_cost.py) · [Evidence and false fills](EVIDENCE.md)

## Charging the comparisons

For \(n\) one-issue/one-update deployment visits write \(k_t\) for the number of served pairs before forecast \(t\) and \(s_t\) for the indicator of an eligible shadow. The growing policy forms \(\sum k_t\) served products, updates that many pair coefficients, forms \(\sum s_t\) shadow products, and charges \(5\sum s_t\) component forecasts and \(5\sum s_t\) evidence updates. Each qualified admission uses a full 64-label review, hence **at least 64 shadow products, 320 component forecasts and 320 evidence updates** attributable to the successful block alone. Unsuccessful, repeated and terminal partial blocks still incur their actual row work. All heads also issue one forecast, update the common accumulator and intercept, and read and train 12 main effects per visit. Cached products, validation rereads, membership scans, reviews, resets and live numerical bytes must be counted as implemented.

| Deployment policy | Served pair products and pair updates over 12,288 visits (each) | Shadow work |
|---|---:|---|
| Retained linear | 0 | 0 |
| Warm-selected fixed four | 49,152 | 0 |
| Full pair expansion | 811,008 | 0 |
| Growing, capacity four | \(\sum k_t\le49{,}152\) | At most 12,288 shadow products and 61,440 component forecasts and updates each |

The sparse policies share a maximum occupancy, while the fixed four begins with four already trained coefficients. Its 384-row warm ranking consumes \(384\times66=25{,}344\) logical pair observations and 126,720 offset-evidence contributions, in addition to a second warm training pass on the chosen four. The full arm trains all 66 throughout warm-up. A fixed policy can reuse the same five offset probabilities across many pair signs, so logical contributions, actual probability computations and elapsed time need separate columns. A full-vector gradient screen would need to obtain all pair residual correlations and train or store such scores; it can infer useful pairs outside the scheduled tests, under a different search budget. Shared raw materialization of all bits allows computing a pair cheaply but does not insert its coefficient into the served logit. [Resource interface](../prototype/API.md) · [Public replay accounting](../evaluation/INTERFACE.md)

**A lower-cost exhaustive screen is possible.** When all challengers compare against the same issued parent and start their trials together, the exact endpoint evidence can share work. For \(m=1,2\) define \(f_t(d)=\log(1-p_t+p_t e^d)\), \(c_{tm}=-[f_t(m)+f_t(-m)]/2\), and \(b_{tm}=mY_t-[f_t(m)-f_t(-m)]/2\). Using the Bernoulli log likelihood at its natural parameter, the row's log ratio for offset \(+m\) on product \(v_{jt}\) is \(c_{tm}+v_{jt}b_{tm}\), and for \(-m\) it is \(c_{tm}-v_{jt}b_{tm}\). Sum \(C_m=\sum_t c_{tm}\) once per block and \(S_{jm}=\sum_t v_{jt}b_{tm}\) per pair. Then

\[
 E_{j,B}=\{1+2e^{C_1}\cosh(S_{j1})+2e^{C_2}\cosh(S_{j2})\}/5 .
\]

At 66 pairs this computes four shared log-normalizers on a row and forms 66 products, updating 132 signed sums per row. It keeps **134 binary64 sums (1,072 bytes)** for endpoint evidence, plus implementation-specific IDs, inputs and workspace. The one-candidate policy needs only one shadow product and five evidence components. A one-sum-per-pair gradient screen is cheaper again but calculates a different statistic. Choosing the maximum of 66 same-block evidences changes the testing family: the single prespecified candidate's false-admission guarantee cannot be assigned to that maximum. A union bound charges all eligible tests, or a later fresh confirmation block can test the selected winner under its own conditional null. This is a costed alternative to the registered search. Direct likelihood integration agreed with the shared formula on all 66 pairs within \(3.0\times10^{-15}\) nats in a varying-parent block. [Independent numerical check](check_discovery_cost.py)
