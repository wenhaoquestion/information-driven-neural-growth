# Independent Phase III theory: action geometry and the cost of serial evidence

Status: complete proofs drafted and reviewed by the independent alternative investigator; no mathematical error identified, with qualifications about history, matched error levels, and interface scope incorporated. New relative to Phase II: a whole-sequence evidence-cost separation, including a stationary neural realization and an explicit escape through shared evidence. The elementary ingredients (Brier decomposition, concentration, change of measure) are established results, not claimed as new. The composition below is a project-derived specialization; novelty beyond that must remain qualified.

## 1. Independent alternatives and the selected question

I read the complete Phase III brief and handoff, Phase II main manuscript and its observation/high-order proof files, and the experiment definition. I initially considered (i) residualizing candidate neurons against the current feature span, (ii) tangent-space novelty at nonstationary checkpoints, and (iii) the statistical cost of repeatedly verifying an operation. The first two have direct precedents in matching pursuit, Cascade-Correlation, boosting, and recent growing-network work. They can supply useful mechanisms but should not become renamed novelty claims. The selected question is: **when genuine learning gains become small, how does the geometry of a proposed change determine the evidence required to accept it, and what is lost by treating every growth event as a fresh statistical experiment?**

This theory does not assume that entropy is useful or that splitting is the correct operation. It pertains to action-specific evidence. It complements rather than proves the root investigator's trained nonlinear controller.

## 2. Exact Brier geometry (established identity, supplied complete derivation)

Let $(X,Y)$ be iid examples, $Y\in\{0,1\}$, $\eta(x)=P(Y=1\mid X=x)$, and let $p,q:\mathcal X\to[0,1]$ be two predictions fixed before independent audit data. Define

\[
D=(Y-p(X))^2-(Y-q(X))^2,\quad h=q-p,\quad
\Delta=E D,\quad S=E h^2.
\]

Then

\[
D=h(2Y-p-q),\qquad
\Delta=2E[h(\eta-p)]-S,
\]
\[
\operatorname{Var}(D)=4E[h^2\eta(1-\eta)]
 +\operatorname{Var}\{h(2\eta-p-q)\}.
\]

In particular, $|D|\le1$, $\operatorname{Var}(D)\le E D^2\le4S$, and, if $a\le\eta\le1-a$, then $\operatorname{Var}(D)\ge4a(1-a)S$. These assertions follow respectively by expanding the squares and by the conditional-variance identity, since only $Y$ is random after conditioning on $X$.

For nested sigma fields $\mathcal A\subset\mathcal B$ with $p=E[Y\mid\mathcal A]$ and $q=E[Y\mid\mathcal B]$, conditional expectation gives $E[(Y-q)(q-p)]=0$. Thus $\Delta=S$. This is the familiar Pythagorean projection identity. A fitted neural branch need not satisfy it: small positive improvement may result from cancellation between a first-order fit term and substantial prediction movement. The diagnostic $S/\Delta$ (only for positive population $\Delta$) measures this discrepancy; it is neither mutual information nor a universal control objective.

### A precise power bound, using a known movement upper bound

If an independent-of-audit upper bound $S\le\bar S$ is available, fix $u>0$ and set

\[
r_n=\sqrt{8\bar S u/n}+4u/(3n).
\]

Then $P(|\bar D_n-\Delta|>r_n)\le2e^{-u}$. A one-sided test $\bar D_n>r_n$ has false acceptance probability at most $e^{-u}$ when $\Delta\le0$. Under $\Delta>0$, the sufficient condition

\[
n\ge \max\{128\bar S u/\Delta^2,\ 16u/(3\Delta)\}
\]

implies power at least $1-e^{-u}$ (strict inequalities or a harmless one-sample increment avoid equality at the threshold).

Proof of the concentration statement: for centered $Z=D-\Delta$, $|Z|\le2$. For $0\le\lambda<3/2$, expanding $Ee^{\lambda Z}$, using $E Z=0$, $E|Z|^k\le2^{k-2}E Z^2$, and $k!\ge2\,3^{k-2}$ for $k\ge2$ gives
\[
\log Ee^{\lambda Z}\le \frac{\lambda^2\operatorname{Var}(D)}{2(1-2\lambda/3)}.
\]
Markov's inequality and optimization imply
$P(\bar Z_n\ge r)\le\exp\{-nr^2/[2(v+2r/3)]\}$, $v=\operatorname{Var}(D)$. The choice $r=\sqrt{2vu/n}+4u/(3n)$ makes the exponent at least $u$; substitute $v\le4\bar S$ and repeat for $-Z$. Under the displayed sample condition each term of $r_n$ is at most $\Delta/4$, so $r_n\le\Delta/2$. The lower-tail event gives acceptance. This is an ordinary Bernstein argument, not a new concentration inequality. Estimating $S$ on the same audit and inserting it without a confidence bound is not covered. The implemented gate should instead use a valid empirical Bernstein radius.

## 3. A sharp one-event audit obstruction

Fix $0<d\le1/2$, let $p=(1-d)/2$, $q=(1+d)/2$, and consider one-point inputs with $Y\sim\mathrm{Bernoulli}(\theta)$. Then $S=d^2$, $D=d(2Y-1)$, and $\Delta=2d(\theta-1/2)$. Compare $P_0$ with $\theta_0=1/2$ and $P_1$ with $\theta_1=1/2+\Delta/(2d)$, where $0<\Delta\le d/2$. An audit, possibly sequential and randomized, must accept with probability at most $\alpha$ under $P_0$ and at least $1-\beta$ under $P_1$, where $\alpha+\beta<1$. It observes fresh iid samples and no initial information distinguishing these two laws. Write
$b_{\alpha,\beta}=\operatorname{kl}(1-\beta,\alpha)$.

Then

\[
E_1N\ \ge\ b_{\alpha,\beta}\frac{S}{\Delta^2}.
\]

Proof: for Bernoulli parameters $r,s$, $\operatorname{kl}(r,s)\le(r-s)^2/[s(1-s)]$ follows by applying $\log u\le u-1$ to both terms. Hence $\operatorname{KL}(P_1,P_0)\le\Delta^2/d^2$. The stopped transcript has KL divergence $E_1N\operatorname{KL}(P_1,P_0)$. To see this directly when $E_1N<\infty$, expand the stopped log-likelihood ratio as $\sum_{i\ge1}1_{N\ge i}\log(dP_1/dP_0)(Y_i)$. The indicator is measurable before sample $i$ and the increment is independent with mean one-sample KL. Absolute integrability holds because the increments are bounded and $E_1N<\infty$. The stopped-data likelihood includes no additional factor from the common stopping/randomization rule. If $E_1N=\infty$, the lower bound is immediate. Data processing from the transcript to acceptance gives KL at least $\operatorname{kl}(P_1(A),P_0(A))\ge b_{\alpha,\beta}$ by binary-KL monotonicity in this region. Combine the inequalities.

This is the standard sequential change-of-measure argument specialized to prediction movement. It matches the leading $S/\Delta^2$ term of the preceding upper bound. It is a worst-case pair construction, not a claim that every neural pair with the same $(S,\Delta)$ requires this many samples.

## 4. A whole-sequence theorem: the cost of resetting evidence

### Protocol and neural realization

Let $K\ge2$ be even, fix known signs $s_t=(-1)^t$, and let $0<\varepsilon\le1/4$. The stationary population has $X$ uniform on $\{1,\ldots,K\}$ and

\[
Y\mid X=t\sim\mathrm{Bernoulli}(1/2+s_t\theta_t),\qquad 0\le\theta_t\le\varepsilon.
\]

For $\rho(z)=\max\{z,0\}$ define a three-ReLU module

\[
\phi_t(x)=\rho(x-t+1)-2\rho(x-t)+\rho(x-t-1).
\]

At integer inputs, $\phi_t(j)=1_{j=t}$. Starting from $f_\varnothing=1/2$, installed modules $A$ give $f_A=1/2+\varepsilon\sum_{t\in A}s_t\phi_t$. Thus predictions lie in $[1/4,3/4]$ on the support, and adding one module is an exact neural operation with three new hidden ReLUs. The displayed signs, amplitude and knots are supplied for the theorem: candidate discovery and ordinary SGD are not being guaranteed. When all amplitudes $\theta_t=\varepsilon$, the target alternates and cannot be fit by an intercept alone. No minimal-width claim is made for unrestricted networks.

At stage $t$, propose installing module $t$, independently of which earlier modules were accepted. The paired Brier observation for this proposal is

\[
D_t=1_{X=t}\{2s_t\varepsilon(Y-1/2)-\varepsilon^2\},
\]

and its gain is $g_t=(2\varepsilon\theta_t-\varepsilon^2)/K$. The controller may decline growth. For each proposal it audits fresh iid pairs but the retained evidence interface reveals only that proposal's paired loss $D_t$; raw labels on coordinates where the proposal makes no change are not retained for future stages. It can retain all earlier paired-loss records, decisions, and sampling times. Each stage may use a finite-expectation stopping rule and independent randomness.

Assume each stage's test, conditional on the earlier allowed transcript, has false acceptance probability at most $\alpha$ whenever $g_t\le0$, and power at least $1-\beta$ when $\theta_t=\varepsilon$, with $\alpha+\beta<1$. This uniform audit property is stronger than merely observing an empirically positive gain. No exact optimum or power is required outside the separated alternative.

### Theorem

On the environment $\theta_t=\varepsilon$ for all $t$, every proposed move has population gain $\Delta_t=\varepsilon^2/K$ and movement $S_t=\varepsilon^2/K$. The initial reducible Brier risk is $D_0=\varepsilon^2$. Every audit protocol just specified satisfies

\[
E\!\left[\sum_{t=1}^K N_t\right]
\ge \frac{K^2}{2\varepsilon^2}\operatorname{kl}(1-\beta,\alpha)
=\frac{K^2}{2D_0}\operatorname{kl}(1-\beta,\alpha).
\]

Here $N_t$ counts **all fresh labelled population examples**, including those on which the paired loss is zero. The lower bound concerns auditing all $K$ opportunities; it does not claim that the random number actually accepted is exactly $K$. Conditional power implies $E[|A|]\ge K(1-\beta)$ and expected total risk reduction at least $(1-\beta)D_0$. For familywise success, setting $\alpha=\beta=\delta/K$ makes all decisions correct with probability at least $1-\delta$ on the all-positive environment and yields an additional logarithmic factor in the cost. The lower bound itself is not derived from a union bound.

### Complete proof

The identity $E(Y-f)^2=E[\eta(1-\eta)]+E(\eta-f)^2$ shows that on the all-positive environment each installed module removes exactly $\varepsilon^2/K$ excess risk, and all $K$ remove $D_0=\varepsilon^2$. Movement is the same quantity because a module changes prediction only at its own coordinate.

Fix stage $t$. Compare the all-positive environment $P$ against $Q_t$, which changes only $\theta_t$ to $\varepsilon/2$. Under $Q_t$, proposed module $t$ has zero gain. The laws of every previous paired observation $D_s$, $s<t$, are identical under $P$ and $Q_t$: when $X=t$ they equal zero; when $X=s$, the label law is unchanged. Their sequential sample times and decisions also have identical joint laws, by induction through the common transition rules. Hence conditioning on almost every earlier transcript under their common law creates no initial discrimination information.

Use the invertible signed-label map $\widetilde Y_t=\{1+s_t(2Y-1)\}/2$ conditional on $X=t$. It has mean $1/2+\theta_t$ and preserves KL. For one fresh full pair, only $X=t$ contributes to KL and

\[
\operatorname{KL}(P,Q_t)=K^{-1}\operatorname{kl}(1/2+\varepsilon,1/2+\varepsilon/2)
\le 2\varepsilon^2/K.
\]

Indeed the Bernoulli inequality above gives numerator $\varepsilon^2/4$, and the denominator is at least $15/64$, so even the sharper factor $16/15$ is available. Passing from full pairs to $D_t$ cannot increase KL. The stopped-transcript argument in Section 3, conditionally on the earlier transcript, therefore gives
$E_P[N_t\mid\text{earlier transcript}]\ge K b_{\alpha,\beta}/(2\varepsilon^2)$.
Integrating and summing proves the bound. Conditional power and linearity of expectation give the accepted-count and gain claims. No independence of the final decisions is needed.

### Matching construction for this protocol

At stage $t$, wait for $m$ examples with $X=t$ (the nonzero values of $D_t$ identify these examples), and accept when their mean signed label $\widetilde Y_t$ exceeds $1/2+3\varepsilon/4$. Under $\theta_t\le\varepsilon/2$ or $\theta_t=\varepsilon$, the gap to the threshold is at least $\varepsilon/4$. Hoeffding's bound yields either error at most $e^{-m\varepsilon^2/8}$. Thus

\[
m=\left\lceil8\varepsilon^{-2}\log(1/\min\{\alpha,\beta\})\right\rceil
\]

suffices. Each stage needs $Km$ expected fresh population pairs (a negative-binomial waiting time), and the total is $K^2m$. This matches the lower-bound scaling up to numerical constants and the ordinary distinction between binary KL and log error. For fixed small errors the law is quadratic in the number of potential useful modules at fixed total removable risk.

## 5. The escape: evidence sharing or targeted labels

The quadratic law is **not** a universal sample lower bound for learning a $K$-module predictor. In the same model, precommit all $K$ candidate modules and collect one common batch. For $0<\delta<1$, take

\[
n=\left\lceil16K\varepsilon^{-2}\log(2K/\delta)\right\rceil
\]

full iid pairs. Use each coordinate's signed labels $\widetilde Y_t$ for its own fixed test at threshold $1/2+3\varepsilon/4$. Let $m_0=n/(2K)$. A binomial lower-tail bound gives $P(N_t<m_0)\le e^{-n/(8K)}$. Conditional on counts at least $m_0$, each separated test has error at most $e^{-m_0\varepsilon^2/8}\le\delta/(2K)$. Also $e^{-n/(8K)}\le\delta/(2K)$ because $\varepsilon\le1/4$. Union bounding the $K$ count failures and $K$ test errors gives probability at least $1-\delta$ that every test is correct whenever each $\theta_t$ is either at most $\varepsilon/2$ or exactly $\varepsilon$. Modules may then be installed successively according to these data-dependent decisions. On the subfamily $\theta_t\in\{0,\varepsilon\}$ this selects exactly the needed modules, including the option of no growth anywhere.

The shared batch costs $O(K\varepsilon^{-2}\log(K/\delta))$ labels, compared with $O(K^2\varepsilon^{-2}\log(K/\delta))$ for separately powered fresh audits. This reuse is valid because all tests and local modules were fixed independently of the common labels. It does not justify arbitrary repeated reuse by a trained nonlinear controller whose candidates depend on earlier holdout feedback.

If inputs can be screened without buying labels and labels requested only at $X=t$, the separate test uses $m$ labels per stage, again $Km$ total labelled examples. It still inspects $K^2m$ expected input draws, unless the environment also permits direct conditional input sampling. Labels, input inspections, and candidate evaluations must therefore be reported separately.

## 6. General risk-budget consequence and its limits

For any deterministic positive-gain sequence with $\sum_{t=1}^K\Delta_t\le D_0$, suppose its specific audit class admits per-stage lower bounds $E N_t\ge c/\Delta_t$. Cauchy--Schwarz gives

\[
\sum_tE N_t\ge c\sum_t\Delta_t^{-1}\ge cK^2/D_0.
\]

This algebraic implication is general; the premise is not automatic for every learner. The preceding stationary neural theorem supplies one exact realization with matching bounds and a precise information interface. If instead justified bounds take the form $c S_t/\Delta_t^2$, those terms should be summed directly. A formal cubic consequence from $S_t\ge s>0$ and fixed risk budget requires a realizable family satisfying those assumptions; none is claimed here without such a construction.

With initial information $H$ that differs between the tested laws, the correct testing inequality is

\[
\operatorname{KL}(P_H,Q_H)+E_P[N]\operatorname{KL}(P,Q)
\ge \operatorname{kl}(P(A),Q(A)),
\]

when the fresh sample law is independent of $H$ under each environment. The first term can pay for the decision. Dropping it while allowing arbitrary retained training or audit data would invalidate the fresh-audit lower bound. If later sample laws depend on history, replace the second term by the expected sum of conditional one-sample KL divergences. These are standard chain-rule/data-processing facts; repeated initial-information terms cannot be counted as distinct purchased labels.

## 7. Disconfirming examples and qualifications

* A zero-variance genuine improvement can be accepted after one example by some restricted models. There is no universal $1/\Delta$ law from small gain alone.
* Shared precommitted tests above avoid the quadratic label tax. Claiming the tax for all autonomous learning is false.
* The hypothetical addition at $\theta=\varepsilon/2$ is risk-neutral, yet a half-amplitude addition helps. Rejection certifies only the tested action, not architectural adequacy.
* A controller that always rejects is perfectly safe and has zero evidence cost, but fails the explicit power requirement.
* Randomly realized gains cannot be inserted into $K^2/D_0$ conditional on observing successful histories without checking selection and stopping. Our exact theorem sums the cost of fixed opportunities and imposes conditional power.
* The module knots and candidate amplitudes are given in the theorem. The trainable root experiments must supply their own candidate-generation evidence.
* This result differs from Phase I: no vanishing rare state is required for a fixed $K$, and the currency is fresh labelled auditing data. As $K$ grows, each module's support has mass $1/K$; this is explicit and is precisely what enables the sharing/targeting separation. It does not prove a high-dimensional generic-neural lower bound.

## 8. Primary source verification and novelty boundary

1. Maurer and Pontil, *Empirical Bernstein Bounds and Sample Variance Penalization*, COLT 2009. Inspected Theorem 4, PDF page 2; Theorem 11 and proof, PDF page 4. https://www.cs.mcgill.ca/~colt2009/papers/012.pdf . For $D\in[-1,1]$, apply the one-sided bound to $(1-D)/2$: radius $\sqrt{2s_D^2\log(2/\alpha)/n}+14\log(2/\alpha)/(3(n-1))$. Their inequality and variance adaptation are prior work.
2. Kaufmann, Cappé, and Garivier, *On the Complexity of Best-Arm Identification in Multi-Armed Bandit Models*, JMLR 17(1), 2016. Inspected Lemma 1, PDF page 7; Appendix A.1, PDF pages 25–26. https://jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf . It supplies the general expected-sample/KL change-of-measure inequality used here. The neural evidence-cost theorem is a concrete specialization/composition, not a new general testing lower-bound technique.
3. Blum and Hardt, *The Ladder: A Reliable Leaderboard for Machine Learning Competitions*, ICML 2015, pp. 1006–1014. Primary abstract and PDF inspected; https://proceedings.mlr.press/v37/blum15.html and https://proceedings.mlr.press/v37/blum15.pdf . Its adaptive leaderboard problem is distinct from fixed precommitted reuse above and shows why unrestricted holdout reuse requires separate analysis. Do not claim first recognition of adaptive evaluation cost.

4. Zijie Huang, *Self-Certification of Representation Adequacy: Sequential Certification at Minimum Task Loss*, arXiv:2608.02267v1, 3 August 2026, 108 pages. Primary HTML inspected at https://arxiv.org/html/2608.02267v1 : Section 3.1 fixes the representation and finite environment class; Appendix A.2 explicitly instantiates Kaufmann et al.'s change of measure; Section 4.3 leaves representation repair outside the proved framework. The independent alternative investigator additionally inspected the full PDF and Theorems 8–9, saving the source in phase3/sources. This prior work precludes a claim of the first representation-certification information-cost framework. The present specific result compares fresh and shared audit evidence over a prescribed neural-module sequence; no universal resolution of its repair problem is claimed.

## 9. Empirical diagnostics requested from the implementation

For every continuation/growth versus retained comparison save paired mean gain, paired sample variance, movement mean $(q-p)^2$, certificate radius, audit size, candidate count, outcome, and evaluator-only population gain. Plot certification margins and movement/gain against opportunity index; distinguish failed candidate optimization from positive but unresolved gains. Compare the same proposal mechanism with and without fresh acceptance and compare different proposals through the same acceptance gate. Retain no-growth cases. Neither a ratio nor a variance heuristic replaces actual population evaluation in the synthetic experiments.

## 10. Executed diagnostic

Adversarial revision: the original unsigned all-useful law had a constant target, so an unrestricted trainable intercept could solve it. Although the stated restricted audit theorem was correct, that witness was scientifically too weak. We now use fixed alternating signs in the label law and the supplied modules. The target is nonconstant; the signs transform the tests bijectively to the same Bernoulli sufficient-statistic laws, leaving the cost theorem intact. Original unsigned theory, code, raw outputs and figures are preserved with hashes under `research/unsigned_diagnostic/`. The signed code was actually rerun; raw files now retain both ordinary and sign-transformed label counts. This remains a prescribed-module theorem and does not prove minimal width for general networks.

Commands run: `.venv/bin/python phase3/code/evidence_diagnostic.py` and `.venv/bin/python phase3/code/plot_evidence_diagnostic.py`. Seed 431900; 1,000 replications for each K in {2,4,8,16} and each of four conditions (all useful, half useful, no signal, risk-neutral boundary). Epsilon .2; family target .95. Raw JSONL stores sampled successes, input counts, costs, and each accepted event. Sufficient-statistic NB/Multinomial/Binomial sampling is exactly the law of the stated iid procedure; this is not population-label training.

At K=16, mean fresh-audit cost was 295,409 labelled population examples on the all-useful condition, versus 41,354 for the deterministic-size shared batch (7.143x). Familywise observed correctness was .998 vs 1.000; on the risk-neutral boundary it was .995 vs 1.000. These zero observed shared-batch failures have nonzero Wilson uncertainty in the figure. At K=2, the explicit conservative shared bound costs more than the reset construction (3,506 versus 2,952), so no uniform finite-K savings is asserted. All no-signal replications rejected every module. Direct finite-population checks of ReLU support, all K gains, Brier variance identities, and constant-pair KL inequalities have maximum absolute arithmetic discrepancy 5.55e-17. Output `phase3/results/evidence_diagnostic_summary.json`, `evidence_diagnostic_raw.jsonl`, and `phase3/figures/evidence_diagnostic.{pdf,png}`.
