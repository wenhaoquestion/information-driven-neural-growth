# What a split adds beyond refitting its parent

On the heterogeneous law, splitting on \(A\) saves **0.0524381 nats per intended hour** over the best registered unsplit correction and recovers the true conditional direction. On the hidden \(AB\) law the same gain is attainable with four leaves. A population greedy search instead takes a small, strictly beneficial split on \(H\) that leaves the interaction out of reach at depth two. These are expected scores on the registered post-change distribution, with complete pairs. They measure forecast capacity. The study measures realized decisions after warm fitting, history selection and delayed confirmation. [Protocol](../prototype/PROTOCOL.md) · [Executable enumeration](check_splits.py)

## Discordance and conditional information

Write \(D=1\) for a discordant outcome, \(Y=1\) for north only given discordance, \(Q\) for the original issue-time base, and \(z=\log(q_{10}/q_{01})\). For cells with features \(X\), write \(\delta(X)=P(D=1\mid X,Q)\) and \(m(X)=P(Y=1\mid X,Q,D=1)\). Every tree preserves \(q_{00},q_{11}\) and \(q_{10}+q_{01}\). Differences in joint log loss therefore equal differences in conditional direction loss pointwise, including on the volume-shift law. For a leaf with a common offset \(c\), its conditional loss per intended hour is the expectation on that leaf of

\[
\delta(X)\{\log(1+\exp(z+c))-m(X)(z+c)\}.
\]

To score a structural change, fit the unsplit parent on its own rows and fit the two children on the same rows separately. Keep all other leaves fixed in both comparisons. The grid contains the common parent choice in both children, so best raw historical or population split loss is weakly lower. Against a stale incumbent, the improvement also includes the gain from refitting the unsplit parent. For example, on the uniform \(+1\) law, children that both choose \(+1\) gain 0.0530277 conditional nats/hour over the unedited base. The unsplit \(+1\) parent recovers the entire gain.

For a partition \(T\), define \(\mu_T=P(Y=1\mid Q,T,D=1)\) and the grid approximation error \(e_T=\min_{(c_t)} E[\mathrm{KL}(\operatorname{Bern}(\mu_T)\Vert\operatorname{Bern}(\sigma(z+c_T)))\mid D=1]\). The minimization permits one registered offset per leaf. After subtracting and adding the conditional entropy of \(Y\) given \((Q,T,D=1)\), the gain from refining \(T\) by child label \(K\) is exactly

\[
R^*_{T}-R^*_{(T,K)}
=P(D=1)\{I(Y;K\mid Q,T,D=1)+e_T-e_{(T,K)}\}.
\]

Set \(K\) constant outside the edited leaf to obtain the localized result. The two terms involving approximation error matter because the base varies within a leaf and the offset grid is finite. For the heterogeneous \(A\) split, the discordance-weighted conditional information is 0.0520935141 nats/hour and the removed root approximation error is another 0.0003445992. Conversely \(Q\) already identifies \(H\) from \(z=.35H+.10V\). An \(H\) split has zero conditional information given \(Q\), yet can improve the restricted calibration curve.

## Finite-grid oracle on all five laws

The table gives reductions over the best refitted grid root, in nats per intended hour. Each leaf count allows any legal topology of that exact size and its best leaf offsets. Equal-offset refinements can repeat a smaller tree’s predictions. The marginal criterion is the average of the two busy-direction Bernoulli losses. The no-change and stable periods use the stationary row.

| Law | Score | Best root offset | Root risk | Best 2-leaf gain | Best 3-leaf gain | Best 4-leaf gain |
|---|---|---:|---:|---:|---:|---:|
| Heterogeneous \(A\) | Conditional | 0 | .330441474 | .052438113 | .052438113 | .052438113 |
| Heterogeneous \(A\) | Marginal | 0 | .668432239 | .028925103 | .028925103 | .028925103 |
| Uniform \(+1\) | Conditional | 1 | .281480593 | 0 | 0 | 0 |
| Uniform \(+1\) | Marginal | 1 | .642725369 | 0 | 0 | 0 |
| Hidden \(AB\) | Conditional | 0 | .330441474 | .000162574 | .026219057 | .052438113 |
| Hidden \(AB\) | Marginal | 0 | .668432239 | .000101613 | .014462551 | .028925103 |
| Shared volume | Conditional | 0 | .248096442 | 0 | 0 | 0 |
| Shared volume | Marginal | 0 | .632924636 | .000088432 | .000088432 | .000088432 |
| Stationary | Conditional | 0 | .327179603 | 0 | 0 | 0 |
| Stationary | Marginal | 0 | .666581091 | 0 | 0 | 0 |

**Positive single split.** Under the heterogeneous change, the two \(A\) children choose \((-1,+1)\), in negative/positive child order. The grid contains the conditional truth on every cell. Every other stump pools the two \(A\) signs on a set of positive mass and consequently has strictly higher risk under either score. With \(P(D=1)=.4833297803\), the conditional advantage corresponds to .108493446 nats per discordant pair or 3.35604 expected nats per 64 fresh intended hours against the optimal root. This expectation does not determine a crossing probability.

**Greedy failure on the registered cube.** Under \(AB\), set \(u(z)=[\sigma(z-1)+\sigma(z+1)]/2\). Given \(H,V,D=1\) and any one of \(A,B\) or the nine nuisance signs, the marginalized direction probability is \(u(z)\). A split on any one of these eleven coordinates replicates the root’s population risk profile in both children. In particular the oracle-informed search restricted to \(A,B\) at the root retains its incumbent on the tie. With the full dictionary, \(u(z)\) is flatter than \(\sigma(z)\). For the root and for each \(H\) child the continuous optimum \(c\) solves \(E[\delta\{\sigma(z+c)-u(z)\}\mid\mathrm{leaf}]=0\). The three solutions are \(+.00778062,+.08177501,-.06549762\) respectively. Scoring the actual grid gives \(0,+.125,-.125\). The unequal magnitudes arise because discordance weights the two \(V\) strata unequally. Interval evaluation of all eleven grid scores certifies these three distinct minima within their respective fits.

Thus \(H\) is the unique best root predicate under the conditional score, gaining only .0001625743 nats/hour. After choosing it, each remaining legal child predicate still averages over at least one of \(A,B\). Every further split ties after refitting, every leaf refit preserves its optimum, and merging forfeits the \(H\) gain. Greedy search using exact population scores stops there. From a forced neutral first split on \(A\), refining either child by \(B\) saves .0262190567 nats/hour. Refining the other child doubles the savings. The two full oracle structures have \(A\) above two \(B\) splits or \(B\) above two \(A\) splits. The conditional gap from the population greedy \(H\) tree to the oracle is .0522755390 nats/hour.

The marginal score also chooses \(H\) first on \(AB\). Its offsets are \((+.125,0)\), and its descendants face the same depth obstruction. On the shared volume law, the conditional truth is exactly the base direction at every cell. The marginally fitted \(H\) stump nevertheless chooses \((+.125,0)\), saving .0000884319 marginal nats/hour and **adding .0003456549 conditional nats/hour**. The target marginal probabilities changed with the aggregate softmax, while every forecast must retain the base aggregate masses. The two proper marginal scores within this restricted family can prefer a change in conditional direction.

**Fixed-stump mixture oracle for \(AB\).** Conditional on released history, the bank assigns one set of weights before fresh independent signs arrive. At fixed \(H,V\) every stump’s direction probability depends on at most one of \(A,B\). Average over nuisance signs and over the simultaneous flip \((A,B)\mapsto(-A,-B)\). This preserves the generating direction distribution at each parity and removes every single-coordinate effect from the averaged forecast. Convexity of Bernoulli log loss in the forecast probability makes the averaged risk no larger. Among predictors constant across \(A,B\) at fixed \(H,V\), the unique optimum is \(u(z)\). An oracle half mixture of the two registered constant corrections \(+1,-1\) realizes it, so this lower bound is sharp over all fixed convex weights. Its conditional risk is .3300968746 nats/hour. It saves .0003445992 versus the best grid root and leaves .0520935141 above the four-leaf oracle. This prices the bank’s representational limit on a fresh hidden-law hour. Its actual four-release posterior chooses weights from data.

## Finite histories and prospective comparisons

For discordant historical observations with north indicators \(y_i\), original probabilities \(s_i\) and nonnegative history weights \(w_i\), the score change of correction \(c\) relative to zero is exactly \(\sum_i w_i[\log(1+s_i(e^c-1))-y_i c]\). Fit a separate grid minimum inside each eligible child. Eligibility requires a valid discordant training pair in both children under both scoring objectives. For a fixed pure-law window of \(n\) independent intended hours and a fixed proposed node of mass \(p\), the probability this restriction prevents splitting on another sign is \(2(1-p\bar\delta/2)^n-(1-p\bar\delta)^n\). Here \(\bar\delta=P(D=1)\) and \(D\) depends only on \(V\). At \(n=256\) on the direction laws this is \(3.51\times10^{-31}\) at the root and \(9.62\times10^{-15}\) at a fixed half-cube child. Adaptive node selection changes the risk set. The restriction can have very different effects with public missingness or rare predicates.

An exact finite tie under the conditional score illustrates the effect of sampling. Put the informative rows in one training panel. Fix \(H=V=+1\) and four discordant observations, one in each \(A,B\) cell, with north labels at positive parity. The best unsplit correction and all \(A\) and \(B\) children are \(-.5\). A refit of the parent is sufficient and, if it already has this offset, the incumbent wins the rounded-score tie. Add one north observation at \(A=B=+1\). The best root changes to 0 and the \(A\) split fits \((-.5,+.25)\), gaining .0697673 historical nats over the refitted root. The \(B\) split ties it and canonical order resolves the predicate choice. On a fresh copy of the original four discordant rows, the frozen split **loses .0202956 nats** to that same frozen refitted root. Other features may be kept constant and the remaining registered panel hours may be concordant. This gives a possible complete finite history under the hidden law.

The registered gate compares the nominated split to the *incumbent*. Comparing the split to the best historical unsplit refit on the same frozen confirmation issues and first later service measures the separate structural increment. Recompute neither fit on these future labels. Rounded totals within the same ten-decimal bin trigger the incumbent and canonical tie rules even when unrounded totals differ. On the interaction law the population \(H\) split would earn just .0416190 expected nats over four fixed fresh 64-hour panels against root 0, while the upper boundary is \(\log 10\). Noise, nomination and first crossing all affect observed adoption and service.

The checker evaluates both objectives on all 8,192 equally likely \((X,V)\) cells, all 289 distinct leaf regions and every offset. It compares these losses with a separate 42-decimal outward interval calculation on 16 \((H,A,B,V)\) cells, then minimizes over 1,729 legal ordered topologies. Exact risk ties induced by independent signs follow from the symmetry argument above. Run the checker from the repository root with the project Python. [Executable checks](check_splits.py)
