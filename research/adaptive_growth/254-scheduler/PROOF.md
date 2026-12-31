# A continuous comparator for the two-task decision

[Decision](README.md) · [Sources](EVIDENCE.md) · [Arithmetic](verify.py)

This is an exploratory comparison on the released law of [#249](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/249). It holds the observations and storage tariff fixed. It changes what may be written and what a write costs. No outcome is resampled.

## What a slot can do

Each task has its own independent fair direction. Each pilot or test direction independently flips its task's direction with probability $1/8$. At each of two rounds the learner sees both noisy pilot votes before choosing what to store. The hidden directions stay unknown. Each task then predicts $\max(0,zx)$ for a fresh direction $z$ and independent uniform $x$ in $\{-3/2,-1/2,1/2,3/2\}$. Service labels never return. Charge the mean of the four squared errors.

A slot stores one shared real function on these four inputs. A task predicts a linear combination of the occupied functions. It may freely choose signed weights, including zero, from the pilots before service. No intercept, input-dependent gate, task-specific transformation of the input or other path to the output is available. A nonzero feature matters only through its line. Choose the initial line before the pilots. A resident pair can choose both. Charge $w$ for changing one line, with at most one change per round and $0\le w\le W=1/256$. A slot with zero output needs only a zero weight.

Occupancy at initialization and after each decision costs $1/32$ per slot, even if masked. The baseline is $K=3/32$. A split adds a permanent copy of the current line before that round's write and pays $1/64$. Thus the extra bill before writes is $E=5/64$ for early or $L=3/64$ for late creation. A resident pair pays $K$ extra. Search and arithmetic are free unless a common fee is explicitly added. This grants more freedom than the released finite grid. In particular a change in readout alone is free.

## Result

Let $P(w)$ and $C(w)$ denote the best one-slot conditional bills for agreement and conflict respectively, with the first line freely chosen **after** the first votes. They include both service losses and second-round changes, excluding occupancy and the first write. Let $B=8183/40960$ be the conditional two-round prediction loss when both conditional means are available. It is the same for both kinds of prefix.

With the actual preload chosen **before** the votes, the optimal fixed and adaptive bills are

$$
F(w)=K+\frac{P(w)+C(w)+w}{2},\qquad
A(w)=K+\frac{P(w)+B+E+3w/2}{2}.
$$

One slot also wins among dates committed before the pilots. Adaptive splits precisely on initial conflict. The two optima can use different preloads.

## Computing the conditional bills

Write $x_+=\max(0,x)$ and $x_-=\max(0,-x)$. The conditional mean for one task has coefficients $v(p)=(p,1-p)$ in these two orthogonal functions, where $p$ is the predictive probability of a positive direction. Each function has squared norm $5/8$ under the test law. Projection onto this plane preserves the means and contracts squared error in expectation. Project the whole policy, using the same line whenever the old feature is retained. Replace zero projections by a fixed line with readout zero. This operation preserves copies and cannot increase the number of changes. Decisions can replay the old policy from the pilots. Thus even an arbitrary nonlinear feature on this support gives no advantage outside the plane.

For a collection $T$ of service histories sharing a line, give each history its conditional mass $t$. Let $p,q$ be the two predictive probabilities and set

$$
M_T=\sum_T t\{v(p)v(p)^\top+v(q)v(q)^\top\},\qquad
R(T)=\frac5{32}\left(2\sum_T t-\lambda_{\max}(M_T)\right).
$$

Indeed, for a unit direction $u$ each readout projects its mean onto $u$. The captured energy is $u^\top M_T u$ in coefficient units. Each target contributes one before projection since the two possible target coefficient vectors each have unit norm. The factor $5/32$ includes averaging over four services. Maximizing the quadratic over unit vectors gives the larger eigenvalue. Using the trace instead gives the unrestricted loss, denoted $R_2$. History masses can include two different stages, in which case their sum can exceed one.

A first positive vote gives $p=25/32$ by summing over the hidden direction. A second vote confirms the first with probability $25/32$. Two positives give posterior $49/50$ on the positive hidden direction and predictive probability $43/50$. Reversal gives $1/2$. Complement all probabilities for negative first votes. Conditional on the first pair, the tasks remain independent. For each prefix let $H$ contain the first service with mass one. The four second services $T_j$ in order of confirmation flags $00,01,10,11$ have masses $t_j=(49,175,175,625)_j/1024$. Direct substitution gives $R_2(H)+\sum_j R_2(T_j)=B$.

For each subset $S$ of second histories reusing the first service line, permit fresh lines and charge a write on all remaining histories. The resulting bill is

$$
J_S(w)=R\left(H\cup\bigcup_{j\in S}T_j\right)+
\sum_{j\notin S}\left(R(T_j)+t_jw\right).
$$

Each retained group can use its leading direction. If a proposed paid change returns the same line, skipping also achieves the prediction and removes the charge. Conversely any actual strategy gives such a subset. Hence the minimum over these lines is exact. Randomization averages deterministic strategies and cannot lower the minimum.

| First votes | Optimal retained second histories | Slope of the conditional bill |
|---|---|---:|
| Conflict | Both reverse or both confirm | $350/1024$ |
| Agreement, below the switch | None | $1$ |
| Agreement, above the switch | Both confirm | $399/1024$ |

At zero price extra tied strategies are possible. At the agreement switch both displayed plans tie. To recover the exact intercepts use $J_S(0)$ above. The switch is the intercept difference divided by $625/1024$ and lies in $(0.0017331367,0.0017331368)$.

Here is a finite certificate for the table. Number subsets by the sum of $2^j$ for their members, starting at $j=0$. By task and sign symmetry one representative per prefix type suffices. In conflict, subset 9 uses the line $(1,1)$ at the first service and both retained histories. The matrices for each of those histories have equal diagonals and positive off-diagonal, hence this is optimal for all three. Subsets 0, 1 and 8 tie it at zero. Compare all 16 lines at zero and $W$. In agreement, exclude 0 and 8 from the challengers. Compare all 14 others to 0 at zero and 0.0018, and to 8 at 0.0017 and $W$. Each difference is affine and the two intervals overlap. The [verifier](verify.py) checks the strict comparisons, slopes and switch with rational bounds.

## A common preload has a cost

First consider one slot. Give each first prefix its own free line. This costs $(P+C)/2$ before occupancy. If at least two of the four equally likely prefixes change the preload, add at least $w/2$. If at least three keep it, some agreement and conflict must share their first line. The unconditional extra first loss on that pair alone, relative to separate first-round minima, is

$$
\{R(H_1\cup H_2)-R(H_1)-R(H_2)\}/4 > 0.00448.
$$

Here each $H_i$ has mass one before dividing by four. Opposite agreements sharing one line would lose $0.02471923828125$. The selected pair could save **at most** $w/2$ against its contribution to the independent continuation benchmark by avoiding second writes. Indeed, each independent branch could use its optimum first line and pay at most one change to attain its second-stage minimum on each history. Since $0.00448>W$, even that saving leaves more than $w/2$ excess. The lower bound is attained by preloading $(1,1)$ for both conflicts and writing the optimal agreement lines. This proves $F$ for one slot.

At $W$, one slot costs less than $0.352919$. Even without write charges the resident pair costs at least $K+B+K$ and early creation at least $K+B+E$. Late creation costs at least $K+B+L+(405/8192)/2$ because half the first votes conflict. All three bounds exceed $F(W)$, and $F$ is nondecreasing. This also rules out mixtures of fixed dates.

## Why wait loses on conflict

On conflicting votes the excess of one line at the first service is $405/8192$. Keeping one line until the second pilots, even with free rewrites and unrestricted prediction after later creation, costs at least the following above $K+B$.

$$
\frac{405}{8192}+\sum_j\min\{R(T_j)-R_2(T_j),t_jL\}
>0.084 > E+W.
$$

Immediate creation can write any line independent of the projected preload. With two independent directions signed linear readouts realize both means now and later. Skipping that write would leave two identical lines and lose at least $405/8192>w$ on the first service. Thus the optimal conflict bill is exactly $K+B+E+w$.

On agreement, choosing a fresh best line at each service costs at most $P(0)+2W$ before baseline storage, below $B+E$. At every second history after agreement, even the best possible gain from two directions is below $L-W$ conditional on that history. A paid one-line refit therefore defeats late creation too. For the two agreement prefixes a single preload can save one initial write. Avoiding both would incur the opposite-agreement penalty above. Even subtracting $w/2$ for possible second-write savings leaves more than the $w/4$ required for one first write. Preload an optimal first line for one agreement, change on the other and add an independent line on either conflict. This attains $A$.

## What determines the price reversal?

Subtracting cancels $P$. The matched saving is $(C(w)-B-E-w/2)/2$. It decreases linearly from about 0.01339545 to 0.01308646. The shared line can already fit both agreement means on the first round. The benefit comes from spending on a second direction only on the branches where the mismatch warrants it.

For the different comparison against the frozen nine-shape bill $5900047/16777216$, solve $F(w)+s=5900047/16777216$. Here $s$ charges the fixed rival for search. The slopes of $F$ are $2398/2048$ then $1773/2048$, both positive. Checking either side with $s=0$ and $s=3/2048$ gives the two unique crossings in the [decision](README.md). These are prices against one unchanged policy. The two optimized continuous designs remain strictly separated throughout.

For numerical verification the larger eigenvalue of a symmetric two-by-two matrix with entries $a,b,b,c$ is $(a+c+\sqrt{(a-c)^2+4b^2})/2$. The integer square root in the verifier rounds the radical down within $10^{-20}$. Each $R$ is thus high by less than $10^{-20}$, and each $J$ uses at most five such evaluations. The strict checks use a $10^{-15}$ cushion, including after dividing the switch difference by $625/1024$. Exact ties on conflict follow from the common direction above. Display decimals alone are rounded.
