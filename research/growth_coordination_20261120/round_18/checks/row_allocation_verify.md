# Allocating a common binary log-loss allowance across rows

For a finite issue with interior reference and proposal probabilities, the optimal row allocation has a single marginal price for exposure. It maximizes expected log gain **under the proposal**. In a two-row example it earns 0.014625 more expected nats than uniform interpolation under that assumption, yet loses 0.082785 more nats on one possible outcome. The derivation and checks use invented probabilities throughout. [Matched-charge protocol](row_allocation_protocol.md)

## Derivation

Let the total allowance be $D\ge 0$ nats. Orient each row toward the outcome whose probability the proposal increases. Its probabilities under the reference, proposal and issued forecast are $a,b,u$ respectively, with $0<a\le u\le b<1$. For a downward change in the probability of outcome 1, use $a=1-r, b=1-p, u=1-m$. For an unchanged row take $u=a=b$.

The two possible log gains over the reference are $\log(u/a)$ and $\log[(1-u)/(1-a)]$. The worst loss increase is therefore $c=\log[(1-a)/(1-u)]$. Its feasible range is $0\le c\le C=\log[(1-a)/(1-b)]$. Summing charges gives the exact worst loss increase when every binary vector is possible, and a valid upper bound under any restricted joint support. Linearity of expectation requires only the proposal marginals for the following objective.

With $u=1-(1-a)e^{-c}$, the expected gain and its derivatives are

$$
f(c)=b\log(u/a)-(1-b)c,\qquad
f'(c)=b/u-1,\qquad f''(c)=-b(1-u)/u^2.
$$

Every moving row has strictly decreasing marginal gain from $b/a-1$ at the reference to zero at the proposal. Maximize $\sum_i f_i(c_i)$ subject to $\sum_i c_i\le D$ and the row bounds. For a charge price $\theta\ge0$, each row maximizes $f_i(c_i)-\theta c_i$ by choosing

$$
u_i(\theta)=\max\{a_i, b_i/(1+\theta)\}.
$$

The derivative at zero determines which rows stay at the reference. Equality there also gives zero exposure, since the derivative decreases immediately thereafter. Every interior allocation has marginal gain $\theta$. Each row maximizes its priced gain, so summing those inequalities and using complementary slackness proves global optimality. Strict concavity on every moving row gives unique forecasts.

- If $0<D<\sum_i C_i$, the sum of charges is continuous and strictly decreasing in $\theta$ from $\sum_i C_i$ to zero on $[0,\max_i(b_i/a_i-1)]$. At least one row remains active below the upper endpoint. The unique price that spends $D$ solves the problem.
- If $D=0$, return the reference. Any $\theta\ge\max_i(b_i/a_i-1)$ certifies it. If $D\ge\sum_i C_i$, return the proposal with price zero. When all rows are unchanged, the two forecasts coincide for every allowance. A negative allowance is infeasible.
- With an interior reference and $b=1$, the cap is infinite. The same derivatives and positive-price solution apply at every positive finite allowance when such a row moves. If the reference assigned zero probability to an event to which the proposal assigns positive mass, the proposal-expected log gain can be infinite. The finite-valued optimization above assumes common interior support. Unchanged deterministic rows can be omitted on their support.

Knowing a row's proposal probability does not determine its actual outcome distribution. Matching charge also fixes only this issue's protection against worst-case loss. Future issues can have different capital if their realized gains fund further exposure.

## A reversal at equal charge

Take $r=(0.5,0.5)$, $p=(0.9,0.6)$, and $D=\log(5/4)=0.223144$ nats. The optimum exposes only the first row at price 0.5. The uniform comparator uses the same probability interpolation fraction $w$ on both rows. Its full-charge equation $(1-0.8w)(1-0.2w)=0.8$ gives $w=0.206845618$. Each table entry is log gain over the same reference, in nats.

| Allocation | Issued probabilities | Expected under proposal | Expected under marginals (0.1, 0.9) | Realized on (0, 1) |
|---|---|---:|---:|---:|
| Row optimum | (0.600000, 0.500000) | +0.141775 | −0.182597 | −0.223144 |
| Uniform fraction | (0.582738, 0.520685) | +0.127150 | −0.115234 | −0.140358 |

The row optimum spends the entire allowance on a prediction contradicted by the first outcome. Uniform interpolation puts some exposure on the second row, where the outcome favors the proposal.

## Independent numerical checks

An independent constrained optimizer (SciPy SLSQP) worked directly in the original binary probabilities. Across 26 fixture and allowance combinations, its largest discrepancy from the formula was $8.38\times10^{-10}$ in a probability and $1.01\times10^{-13}$ nats in expected gain. Cases included mirrored coordinates, equal initial slopes, unchanged rows, zero budget and surplus budget.

A second check exhaustively scored 329,224 feasible probability vectors over the same cases on 36 equal subdivisions per movable coordinate. Rounding down each exposure to the nearest grid point can only reduce charge. The oriented expected gain has decreasing slope in $u$, at most $(b-a)/[a(1-a)]$. Thus the continuous optimum lies between the best grid value and that value plus $\sum_i(p_i-r_i)^2/[36r_i(1-r_i)]$, up to numerical tolerance. Each formula value fell within its independent bracket. Enumerating every binary outcome vector also recovered the analytic worst charge within $10^{-13}$ nats on every fixture. The check reads no research records and imports no deployment or lead-solver code.

From the repository root run `.venv/bin/python research/growth_coordination_20261120/round_18/checks/row_allocation_verify.py`. [Fixture code](row_allocation_verify.py) · [Numerical results](row_allocation_verify.json)
