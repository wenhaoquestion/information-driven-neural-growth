# How much of a useful proposal can survive the loss allowance?

With the primary allowance of 3.2 nats, ten adverse 64-row panels can leave the wrapper willing to use only **0.004883%** of its proposal on the next issue. In the example below that proposal is the true law. Its unrestricted expected gain is 8.372 nats, while the protected forecast earns 0.000781 nat in expectation. The example holds the forecast streams fixed and isolates the wrapper. Any identical warm-start prefix can precede it at zero charge. [Registered allowance](../BRIEF.md) · [Independent calculations](check_exposure.py)

## Sharp one-issue exposure bounds

Let \(F=C-E\) immediately before issue, and put \(a=F/2\). There are \(n\) intended rows. Write \(D=\sum_i d_i\), \(u=\max_i d_i\) and \(f_\lambda(x)=-\log(1-\lambda x)\). If \(D=0\), the full proposal fits. Otherwise Jensen's inequality gives
\[
 \lambda\le\min\!\left(1,\frac nD[1-e^{-a/n}]\right)\le\min(1,a/D).
\]
The first bound is attained for equal row discrepancies. If the panel grows while free capital stays fixed and \(D/n\) stays positive, feasible exposure falls as \(1/n\). When the registered initial allowance grows with the panel maximum \(M\), it is the ratio of **current free capital** to actual disagreement mass that governs exposure.

Knowing \(u\) as well gives separate sharp endpoints. For \(n>1\), set \(k=\lfloor D/u\rfloor\) and \(s=D-ku\). For every exposure,
\[
 f_\lambda(u)+(n-1) f_\lambda\!\left(\frac{D-u}{n-1}\right)
 \ \le W(\lambda)\le\ k f_\lambda(u)+f_\lambda(s).
\]
Hold one maximizer fixed and average the other rows for the left endpoint. For the right endpoint, convexity makes transferring mass from a smaller interior row to a larger one increase the sum, until at most one row remains strictly between 0 and \(u\). The largest feasible exposure for the right-hand price is therefore a lower bound, and that for the left-hand price an upper bound. Both are attainable by the displayed row configurations, including full exposure when the corresponding price fits. One row has the direct inverse \(\min(1,(1-e^{-a})/d_1)\). For \(n=4,D=1.2,u=0.6,F=0.4\), the sharp interval is **[0.15860430, 0.16117184]**. The checker exhausts all tenths-grid configurations at these parameters and independently enumerates every label completion on a heterogeneous panel.

## Depletion and recovery

Use \(n=M=64,r=1/2,p=3/4\) on every row. Before the \(t\)th positive charge on an all-adverse path, free capital is \(B/2^{t-1}\). At either release delay,
\[
 W_t=B/2^t,\qquad \lambda_t=2(1-e^{-B/(64\,2^t)}).
\]
The full-forecast price exceeds every half-cap here. Each issue spends half the free capital and its eventual adverse settlement credits zero free capital. A permanently missing row has the same effect on the ledger. This construction attains the finite floor \(F\ge B2^{-t}\) after \(t\) positive charges and the corresponding maximum possible excess \(B(1-2^{-t})\) upon adverse completion. [Prefix allowance identity](INVARIANT.md)

The first exposure is 0.04938018. After ten adverse or wholly missing panels it is 0.0000488275. If the next valid labels are Bernoulli(0.75), the expected 64-row gain is
\[
64[0.75\log(1+\lambda/2)+0.25\log(1-\lambda/2)].
\]
This gives the first paragraph's comparison. Even an uninterrupted run of all-success panels takes **18 favorable panels issued at delay one and 30 at delay two** before the next issue again reaches its initial exposure. At two-block delay, one of those issued panels is still pending at recovery.

For the recovery calculation, in the binding regime the total free-capital credit from a favorable panel issued at free balance \(F\) is \(h(F)=F/2+64\log(2-e^{-F/128})\). At delay one the next issue sees \(F/2+h(F)\). At delay two it sees \(F_t/2+h(F_{t-1})\), once the preceding panel is favorable. Thus feedback delay also changes the growth rate close to zero. The local factors are 1.5 and \((1+\sqrt{17})/4\approx1.281\), respectively. Clipping the positive gains keeps capital at or below \(B/1024\) after the ten adverse panels settle, however many successes follow. Returning their reservations can still free temporarily committed capital.

## Larger exposure and larger realized gain are distinct comparisons

The reinvesting wrapper always issues **at least the clipped wrapper's exposure** on identical reference/proposal streams, labels, masks and release schedules. To see this, the issue leaves \(F-\min(F/2,W(1))\) free, a nondecreasing function of \(F\). For the result of any previously issued panel, the return to free cash under reinvestment is \(W+g\), where \(g\) includes the missing penalties. Each missing or adverse row returns zero. Each favorable row returns \(w_i+\log(1+\lambda b_i)\) for its favorable probability ratio increment \(b_i\ge0\). These credits increase with exposure. The clipped credit is \(\min(W,W+g)\), also nondecreasing and bounded by the reinvested credit. Induction over issues and releases proves the comparison even with overlapping reservations. The same proof shows larger initial capital weakly increases exposure for either policy on a common stream.

Under one-block release, one all-success panel followed by one all-failure panel actually gives reinvestment **0.780487 nats less realized gain** than clipping. Both earn 1.560974 nats on the first panel. The reinvesting policy reserves half that additional capital on the second panel and loses it. Delay has no universal ordering either. On the same profit-then-loss history, free balances before issues 1, 2 and 3 are \((3.2,4.760974,2.380487)\) at delay one and \((3.2,1.6,3.960974)\) at delay two. The slower clock can expose more on the third issue because it could not spend the first profit on the second one.

## Exposure can converge to zero under a correct proposal

Take a fixed weaker proposal \(p=0.5005\), reference \(r=0.5\), 64 rows and prompt release. The proposal is the true conditional law of subsequent complete IID rows. Its unrestricted gain is strictly positive, **0.0000320000053 nat per panel**. Let \(c=2W(1)=0.12806404\). If capital \(C\le c\), the new charge is \(C/2\). Every adverse row costs its share of that charge. Each favorable row gains at most its share because \(\log(1+x)\le-\log(1-x)\). With \(K\sim\mathrm{Binomial}(64,p)\) successes this implies
\[
 C_{t+1}\le C_t Z_t,\qquad Z_t=\tfrac12+K/64.
\]
The finite binomial sum gives \(E\log Z=-0.0014627663\) and \(E\sqrt Z=0.99976027<1\). Starting at \(0<C_0<c\), the product of the independent \(\sqrt Z\)'s is a nonnegative supermartingale. The probability that capital ever reaches \(c\) is at most \(\sqrt{C_0/c}\), by the maximal inequality applied up to its first exit. On every path that stays below \(c\), the strong law forces the dominating product to zero almost surely. There the reinvested capital and exposure both converge to zero.

From the registered \(B=3.2\), 52 initial wholly missing panels give \(C_0=0.00790394\) for these same forecasts. Fifty-two complete all-adverse panels attain the same state and have positive probability under the IID law. Conditional on this depleted state, the model has **at least 75.15% probability of exposure converging to zero** despite complete future labels and a correct proposal. This is an existence result for prescribed wrapper inputs in an indefinitely continued stream. The finite calculation does not estimate the frequency with which a trained proposal reaches this state. [One-panel utility and calibration](UTILITY.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_18/theory/check_exposure.py
~~~
