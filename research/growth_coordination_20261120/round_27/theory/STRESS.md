# What can one issue gain by allocating separate risk allowances?

On the three frozen 64-hour issues, allowing a separate probability on each hour gives exactly zero additional value on A and **0.000008421339 nats per issue** on B under the specified true rates. C has the same bank and growth forecasts as B. It emits the same allocation, but its true gain is **−0.000034883526 nats**. Positive gain throughout means the comparator's loss minus the allocator's loss on the *same cases*. The comparator selects casewise or subset-common protection using growth-model cross entropy on the whole issue. These fixtures specify probabilities. All realized scores below are for explicitly identified binary outcomes. [Sealed panels](PREDICTIONS.md) · [Registration](../BRIEF.md) · [Executable check](check_stress.py)

## Prices and exposure

Each bank probability is 0.5. A alternates growth probabilities 0.749 and 0.751 and takes $r=g$. B has one growth probability of 0.88 and 63 of 0.525 and takes $r=g$. C keeps B's bank and growth forecasts and sets $r=1-g$. The allowance is $B_0=6\log(1.05)=0.292740985017$ nats on the six largest per-case worst losses against the bank. Smaller loss is better in this table. All scores are full-issue totals in nats. A's growth-model score equals its true score, as does B's, and the B column also gives C's growth-model score for each fixed or deployable forecast.

| Forecast | A true | B true | C true | Top-six risk, A | Top-six risk, B/C |
|---|---:|---:|---:|---:|---:|
| Bank | 44.361419556 | 44.361419556 | 44.361419556 | 0 | 0 |
| Full growth | 35.989278589 | 43.956414521 | 45.785924341 | 4.182931212 | 1.683582828 |
| Casewise | **42.909101432** | 44.247732907 | 44.620395710 | $B_0$ | $B_0$ |
| Subset-common | 42.914584555 | **44.190194965** | **44.585498905** | $B_0$ | $B_0$ |
| Allocator | 42.909101432 | 44.190186543 | 44.585533788 | $B_0$ | $B_0$ |
| True-rate oracle | 42.909101432 | 44.190186543 | 44.361419556 | $B_0$ | $B_0$ on B, 0 on C |

Bold entries mark the selected comparator in each panel. The theoretical binding values are shown as $B_0$ and the emitted binary64 values satisfy the budget by exact product comparison. Full growth exceeds the allowance in every panel. On C the allocator and its comparator pay 0.224114232 and 0.224079349 extra nats respectively against the bank. The C oracle copies the bank exactly, so its self-valuation score on C is 44.361419556.

The next table gives the allocator's probabilities and its gain against each reference on a *single row* for each possible label. The first row summarizes both A classes. B and C use the same probabilities in corresponding rows.

| Panel and row | Comparator $p$ | Allocator $p$ | Bank loss − allocator, $y=0$ | Bank loss − allocator, $y=1$ | Comparator loss − allocator, $y=0$ | Comparator loss − allocator, $y=1$ |
|---|---:|---:|---:|---:|---:|---:|
| A, all | .523809524 | .523809524 | −.048790164 | +.046520016 | 0 | 0 |
| B/C, row 0 | .601063487 | .601936001 | −.227995304 | +.185543030 | −.002189495 | +.001450564 |
| B/C, rows 1–63 | .506648914 | .506432828 | −.012949136 | +.012783597 | +.000437899 | −.000426590 |

On B/C the allocator spends about 4.67 times the single-case allowance on the rare row. The six highest costs sum to $B_0$, while a 64-zero outcome costs 1.043790883 extra nats against the bank. On A the same 64-zero outcome costs 3.122570507 extra nats. These full-issue prices use all 64 terms. The selected comparator and allocator have the following absolute realized issue losses.

| Outcome | A comparator and allocator | B/C comparator | B/C allocator |
|---|---:|---:|---:|
| All zeros | 47.483990063 | 45.430608575 | 45.405210439 |
| All ones | 41.384138555 | 43.345085294 | 43.370509893 |

Against its comparator, the allocator's sharp realized range on B or C is **[−0.029064658, +0.029038195]** nats. The lower endpoint assigns 0 to the rare row and 1 to every weak row. Reversing all labels gives the upper endpoint. On A the full range is exactly $[0,0]$. Only row marginals enter the expected log losses. If B/C labels are additionally independent given their respective specified rates, the positive-gain probability on B is 0.498810231 and on C is 0.501189769. To obtain these numbers, at rare label 0 count at most 29 weak ones, and at rare label 1 count at most 33. The checker finds these cutoffs with exact likelihood-product comparisons and sums the corresponding binomial probabilities. Gain frequency and expected gain give different orderings here.

## Analytic solutions

Write $a$ for the bank's adverse probability, $b$ for the grown adverse probability and $z$ for the adverse probability under the valuation. Spending $c$ makes the adverse forecast $w=a e^{-c}$ with $0\le c\le d=\log(a/b)$. The row loss and marginal benefit of more allowance are

$$
f_z(c)=-z\log w-(1-z)\log(1-w),\qquad
m_z(c)=-f'_z(c)=\frac{w-z}{1-w},\qquad
f''_z(c)=\frac{w(1-z)}{(1-w)^2}.
$$

Every moved coordinate in these fixtures has strictly positive second derivative. Convex feasibility and strict convexity give a unique solution. Permuting identical rows preserves both the loss and the constraint, so their optimal costs agree.

**A.** Each group has 32 identical rows, forcing each group cost to be at most $e=\log(1.05)$ at the symmetric optimum. Both marginal benefits are positive up to $e$. Taking both groups to $e$ is feasible and attains the optimum. Casewise protection does exactly this. The subset-common weight of 0.094858661 puts the odd group at the cap and the even group at probability 0.523619806, slightly below the casewise forecast.

**B.** Let $h$ be the strong cost and $t$ the common weak cost. A choice $h<t$ can increase $h$ to $t$ at zero additional top-six cost and strictly improve the objective. On the optimum boundary, $h=B_0-5t$ and $0\le t\le e$. The strong cap exceeds $B_0$ and all weak caps exceed $e$. Writing the negative derivative of the reduced loss with respect to $t$ gives

$$
63m_{.475}(t)-5m_{.12}(B_0-5t)=0.
$$

The left side decreases strictly from positive to negative across the interval. The unique root gives $t=0.0129491361683$ and $h=0.2279953041750$. Subset-common uses weight 0.265956544887, with strong and weak costs 0.225805809624 and 0.013387035079. The displayed gain prices the small change in those two costs across all rows.

**C.** With $r=1-g$, each true adverse probability exceeds $a=0.5$. Every positive spend increases true row loss, so the oracle uses zero risk on every row. The allocator and comparator receive B's identical $(q,g)$ and thus produce the same forecasts they did there. A law pointing in the wrong direction alone establishes a loss against the bank. The signed comparison with the subset-common comparator requires the calculation above.

## Independent optimizer and numerical price

The checker feeds all 64 costs individually to SciPy SLSQP. To implement the top-six constraint it introduces a scalar $\tau\ge0$ and 64 nonnegative variables $v_i$, imposes $v_i\ge c_i-\tau$ and $6\tau+\sum_i v_i\le B_0$, and keeps the original cost boxes. This is equivalent to the top-six bound because minimizing $6\tau+\sum_i(c_i-\tau)_+$ gives the sum of the six largest costs. The 129-variable solve receives no class labels or analytic allocation. It starts with costs no larger than $e/2$, uses analytic gradients and SLSQP objective tolerance $8\cdot10^{-14}$. Any top-six overshoot is scaled back in cost coordinates. If emitted binary64 probabilities still overspend, they move toward the bank one floating-point step at a time. For every priced protected rule, the checker compares the exact product of the six smallest adverse ratios against $(20/21)^6$.

For an independent lower bound, take rational $0\le u_i\le\lambda$ with $\sum_i u_i\le6\lambda$. Every feasible cost vector satisfies $\sum_i u_ic_i\le\lambda B_0$ by assigning the largest permissible weights to the largest costs. Consequently

$$
D=-\lambda B_0+\sum_i\min_{0\le c\le d_i}\{f_{z_i}(c)+u_i c\}
$$

is a lower bound on optimal loss. The scalar minimum is attained at $w=\operatorname{clip}((z_i+u_i)/(1+u_i),b_i,a_i)$. For A use $u_i=m_{z_i}(e)$ and $\lambda=\sum_i u_i/6$. For B and C's self solve choose $u_H=\lambda$, $u_L=5\lambda/63$, and $\lambda$ equal to the binary64 marginal benefit computed at the independent scalar root. For C's true optimum all multipliers are zero. Rational arithmetic verifies the dual inequalities and exact emitted feasibility. Fifty-decimal-digit interval logarithms enclose the returned forecast's excess over $D$. Thus solver stopping and conservative repair both enter the displayed bounds.

| General solve | Iterations / objective-gradient calls | Max absolute probability difference from symmetry | Certified excess loss ≤, nats | Repair price, nats | Median wall / CPU, ms |
|---|---:|---:|---:|---:|---:|
| A, self or true | 17 / 55 | $8.6\cdot10^{-15}$ | $2.2\cdot10^{-13}$ | $1.93\cdot10^{-14}$ | 115.6 / 115.2 (self) |
| B or C self, also B true | 5 / 5 | $2.8\cdot10^{-9}$ | $1.1\cdot10^{-15}$ | $1.29\cdot10^{-15}$ | 32.5 / 32.5 (B self) |
| C, true | 2 / 2 | $1.5\cdot10^{-15}$ | $2.8\cdot10^{-15}$ | 0 | 10.1 / 10.1 |

The corresponding symmetry forecasts themselves have certified gaps below $5.0\cdot10^{-15}$ nats on A and $6.0\cdot10^{-16}$ on B, and zero on C's oracle. The scientific prices above use those symmetry forecasts. The observed one-step floating-point repairs followed any radial correction and are included in the repair price. Durations are seven-call medians on arm64, Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1, and mpmath 1.3.0, with single-thread settings. They include building and solving the dense epigraph system plus the emitted feasibility check and repair. They exclude imports, the interval dual checker, and both comparator evaluations. Reproduce with `.venv/bin/python research/growth_coordination_20261120/round_27/theory/check_stress.py --repeat 7`. For a deterministic receipt use `--stable --native` in place of `--repeat 7`. Two runs in this environment returned identical stdout (SHA-256 `8c826ca8d6ed32268cb834a1644427190672fb5b43e1bd655f49f96efaa35e2c`).

The native menu selected the same comparator in all cases. Its allocator used the equal-cap shortcut on A with zero iterative steps and matched the symmetry forecast bit for bit. In B and C it used 108 combined threshold and dual steps, produced byte-identical allocations across the two truths, and differed by at most $3.34\cdot10^{-16}$ in probability from the symmetry solution. Its independently certified self-objective gaps were below $4.92\cdot10^{-15}$ nats on A and $2.12\cdot10^{-16}$ on B/C. Its C oracle returned the bank exactly in zero steps. The native runs reported zero repair steps and zero repair price on all the fixtures, including the supplemental panel below. [Native issue API](../prototype/API.md) · [Native implementation](../prototype/allocator.py)

## A larger reversal with neutral rows

This additional example was constructed after sealing the three panels. It uses $N=20$, $K=2$, $q=.5$ throughout, growth probabilities $(.88,.55)$, true probabilities $(.12,.90)$, and 18 neutral rows with $g=r=q$. Only the two moved rows can spend any allowance, so their costs sum to at most $2e$. The grown model's marginal benefit on the strong row after spending all $2e$ still exceeds the benefit on the weak row at zero. Its unique optimum puts the entire budget on the first, issuing $(.546485261,.5)$. The true oracle spends everything on the second, issuing $(.5,.546485261)$. The selected subset-common comparator issues $(.541480138,.505457913)$.

| Full-issue score in nats | Bank | Casewise | Selected subset-common | Allocator | True oracle |
|---|---:|---:|---:|---:|---:|
| Under growth rates | 13.862943611 | 13.824230382 | 13.802169612 | 13.796421921 | 13.857960178 |
| Under true rates | 13.862943611 | 13.863307556 | 13.920918340 | 13.938146392 | 13.792692329 |

The allocator buys **0.005747691 nats of self-valued gain** at a **0.017228052-nat true loss** against the comparator. The observed pair $(0,1)$ realizes a 0.021832519-nat loss and $(1,0)$ realizes a 0.020176792-nat gain, regardless of the 18 neutral labels. Those 18 forecasts remain exactly at the bank for every rule. A useful correction with a nonzero grown benefit can also receive zero budget when the grown model values another correction more highly.
