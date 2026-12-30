# Decision rules and verification

Use the [frozen law](PROTOCOL.md). Write $q$ for the current probability that X is the source, $n$ for requests left including this one, $F=1/2$ and $c=5/32$. All values are expected **remaining** bills. An installed value excludes the sunk access fee.

## One request

The source is persistent. Signs, given the source, have no memory. The belief, horizon and access state therefore suffice. With live indicators $d_X,d_Z$ the squared-error minimizer and its risk before the signs arrive are

$$
\hat y=\tfrac34(qd_X X+(1-q)d_Z Z),\qquad
r=1-\tfrac9{16}(q^2d_X+(1-q)^2d_Z).
$$

Indeed the unobserved sign is independent with zero mean and the flip has mean multiplier $3/4$. The prediction has no effect on feedback or later options. Orthogonality of the two fair signs gives the risk.

For each delivered observation class the table gives 16 times its probability in worlds I and S. A row $(l,r')$ has mixture mass $m/16$ for $m=ql+(1-q)r'$ and maps $q$ to $ql/m$. The actual sign orientations inside each class carry no further source information.

| Input | Observation | I | S |
|---|---|---:|---:|
| X | match Y | 14 | 8 |
| X | miss Y | 2 | 8 |
| Z | match Y | 8 | 14 |
| Z | miss Y | 8 | 2 |
| Both | signs agree | 8 | 8 |
| Both | differ, X matches | 7 | 1 |
| Both | differ, Z matches | 1 | 7 |

Select reads one sign live. If X matched, an audit splits its row into $(7,7)$ and $(7,1)$. On a miss it splits into $(1,1)$ and $(1,7)$. Swap columns if Z was live. The fit and current risk still use one sign. For each of match and miss independently take the cheaper continuation with or without this split, adding $c$ conditional on buying. This is equivalent to minimizing over the four audit rules for each orientation. The last audit is strictly wasteful.

## Optimizing the dates

Write $S(V)$ for the lower of the two single-read risks plus their respective expected next values from $V$. Write $B(V)$ for the live pair risk plus $c$ and its expected next value. Use zero terminal values and recurse

$$
\begin{aligned}
N_n &= S(N_{n-1}),\\
L_n &= \min(S(L_{n-1}), B(L_{n-1})),\\
E^0_n &= F+L_n,\qquad E^1_n=F+S(L_{n-1}),\\
W^d_n &= S(A^d_{n-1}),\qquad A^d_n=\min(E^d_n,W^d_n).
\end{aligned}
$$

$N$ is Never and $L$ has active access. $E$ pays now. $W$ waits one step and keeps the option. This allows the optimal single read to change when waiting. Select has its own recursion using the conditional splits above, with $F$ added just once at the start.

Any policy bound to a finite order date can be imitated by paying before request one, ignoring the extra input until the original activation date, then using the same information and choices. The total fee is identical even if activation falls beyond service. Thus for either delay the fixed optimum is $D^d_n=\min(N_n,E^d_n)$. An independent lottery over dates averages bills and cannot improve it. The saving is $D^d_n-A^d_n\ge0$. In particular, an optimal immediate purchase implies zero timing saving.

At certainty, observing X alone attains the per-request noise floor $7/16$. No additional input reduces that floor. This gives 28 without access, 28.5 if required to pay, and zero second reads.

## Sealed finite policies and separate replay

[plan.py](plan.py) stores likelihood ratios relative to the initial odds as $7^i4^j$, using the table above. It builds all layers from the initial node even for histories off the optimal paths. Agreement permits a self-loop. The [seal](seal.json) binds the protocol, planner, ordered graph, arm order and two digests per prior. These cover the live fit triples $(3a,3b,4(a+b))$ for posterior weights $a,b$ and all action bytes in time, arm and node order. Base codes 0, 4 and 8 mean X, Z and both. Bit 16 orders now. For Select, bits 1 and 2 buy after match and miss respectively. After an order use the encoded current action, then follow Live.

Scaled by $2^{256}$ the planner floors each new value once. By induction its error is less than $n$ scaled units for positive $n$. Expectation and minimum preserve the previous one-sided error bound. The common fee is exact. Comparisons closer than this bound stop the run, except identical single-read costs by symmetry at equal odds. Conditional audits compare before flooring with their branch mass multiplying the continuation error. All tested decisions cleared these checks. The frozen tie rules choose X under symmetry. No numerical equality is used to certify a timing tie.

[replay.py](replay.py) regenerates and checks the seal before pricing. It enumerates the eight $(X,Z,Y)$ triples with weights 7 or 1 out of 32 per world, masks undelivered signs and derives the likelihood increment of each observable event from those weights. Starting with $32^{64}$ units per world makes every split integral. The program checks each reached likelihood ratio against the two history masses, tracks activation separately and verifies fee, use eligibility and total mass. It integrates residuals on **live** signs before disclosing any audit. Each conditional risk is rounded down by less than $2^{-232}$, so the total error is below $64/2^{232}$. Each unformatted bill agrees with the planner within $10^{-65}$. Pairing by the same source and sign law suffices for the mean difference by linearity. No cross-policy feedback or independent resampling is involved.

## Covering all intermediate priors

[continuum.py](continuum.py) computes independent bounds on closed cells of width $1/G$ for $G=65536$, using exact signed integers with value unit $1/Q$ for $Q=G^2$. Each fixed complete rule, including its predictions for every history, has two world costs and hence affine cost in the starting prior. An optimal value is their infimum, so it is concave. This also applies with an initial action fixed. Values are continuous, since bounded predictions give uniformly bounded slopes.

- **Lower.** At a node $q=a/G$ use exact current Bayes risk and expected fees rounded down. Interpolate the lower node values of each continuation by a chord. Concavity keeps it below the true cost. For event weights $(l,r')$, write $b=G-a$, $m=la+r'b$ and divide $Gla$ by $m$ with quotient $j$ and remainder $s$. The child contributes weights $m-s,s$ on the adjacent lower nodes, with total divisor $16G$ across events. Round down and minimize.
- **Upper.** Fit using the design node and follow the previously constructed feasible rule at the nearest node to each updated belief. For $u=ad_X,v=bd_Z$ the current risk in I is $1+9(u^2+v^2-2Gu)/(16G^2)$, and in S replace the last $u$ by $v$. Use the corresponding world probabilities for fees and continuations. Round up in both worlds and keep the **same** chosen rule for both entries, minimizing their design mixture. Even at another prior this is a feasible history rule with its original fits frozen. Its two upper costs give an upper line over the whole interval.
- **Arithmetic.** Absolute prediction is at most $3/4$. Each stage including use costs less than 4, access costs at most $1/2$ once, and each upper stage adds under two rounding units. Thus all stored values are below $257Q$. The largest weighted sums are bounded by $16G\cdot257Q<2^{61}$. Node differences and slope tests also fit signed 64-bit integers. The separate panel comparison allows for printed decimals only.
- **Comparisons.** For $V-W$, subtract the lower chord of $W$ from one feasible upper line of $V$ and take the maximum at the two endpoints. Repeat with the other endpoint's rule and keep the smaller upper bound. Negative certifies strict inequality throughout the closed cell. Bound the maximum timing saving above by the largest cell bound using the better of $N-A$ and $E-A$. Bound it below at a node with the lower fixed envelope minus an adaptive upper line.
- **Strict continuation.** $A^0\le N$ everywhere. For each possible first read of Never, either exclude it by strict dominance or find a positive-probability observation whose posterior interval lies entirely in previously certified strict cells. Then copying an optimal first read and continuing adaptively proves $A^0<N$. Posterior maps are increasing, so a prefix count of uncertified cells from the left floor to the right ceiling checks containment. Together with $W^0<E^0$ this proves a strict timing gain.
- **Crossings.** For two concave costs $f,g$ with a sign bracket $[l,r]$ in grid indices, every interior secant slope of $f$ is at least the slope from $r$ to $r+h$. Every such slope of $g$ is at most the slope from $l-h$ to $l$. Use directed bounds at those four nodes. A positive lower difference proves strict increase of $f-g$ there. Opposite strict signs over both exterior intervals then prove exactly one root. The [certificate](bounds.txt) uses $h=256$ for the 64-step comparisons and 64 at 26 steps. In the 64-step buy versus wait bracket, waiting also strictly beats Never.

For delay one, $N_n<E^1_n$ everywhere for every positive $n\le64$. Starting with the terminal equality, $W^1_n=S(N_{n-1})=N_n$ by induction. Thus $A^1_n=N_n$ exactly. The Select bound compares its full prepaid bill against Never at 64 steps.

## Why the gain can vanish and return near certainty

Set initial odds $R=p/(1-p)$ and $K=4^{38}$. The following arguments use the inequalities recorded in [bounds.txt](bounds.txt).

1. At 44 through 64 remaining requests, $A^0<N$ on odds $[1/65535,65535]$. Above 65535, Never optimally reads X first. A miss divides odds by four with positive probability. Inducting from 44 to 64 extends strictness through $R_*=65535\cdot4^{20}$. Never beats immediate at those high odds, so the strictness gives timing savings.
2. For $R=c_0 K$ with $c_0\ge1/2$, every path before purchase has odds at least $R/4^t$ after $t$ observations. Thus with 27 or more requests left, odds are at least 2. Never strictly prefers X there and beats buying. With 25 or fewer requests left, Never beats immediate at every belief, so backward induction rules out all purchases then.
3. Only the decision with **26 left** can matter. After 38 X misses the odds equal $c_0$. Any other single-read history has at least one factor of at least $4/7$ in place of $1/4$, giving odds at least $16c_0/7\ge8/7$. At 26 the unique upper crossing $q_{26}$ of immediate and Never lies in $(32941,32942)/G$. Put $k=q_{26}/(1-q_{26})<8/7$. By symmetry buying is strictly cheaper precisely at odds in $(1/k,k)$.
4. Thus a strict timing gain in this tail occurs exactly for $1/k<c_0<k$. At either boundary there is a tie. Otherwise Never attains the adaptive optimum outside this band. Only the all-X-miss history can help, and Never itself reads X on the way there. Following it and buying only on a profitable history realizes the entire available improvement. In particular $R=K/2$ gives zero, $R=K$ gives a positive gain of at least $(p/8^{38}+(1-p)/2^{38})\cdot760654621233/2^{48}$, and $R=2K$ gives zero again.

The open range $R_*<R<K/2$ remains unclassified. Always using $3X/4$ gives excess risk $9(1-p)/8$ per request above the noise floor. Thus even there the whole timing saving is bounded by $72/(1+R_*)<10^{-15}$. This also bounds the impact of the final band, whose edges are bracketed through $q_{26}$.
