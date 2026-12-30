# Proof and computational audit

[Protocol](PROTOCOL.md) · [Main replay](results.txt) · [Price bounds](bounds.txt)

## Beliefs and choices

The hidden source stays fixed. Conditional on it, fresh requests are independent. Hence its posterior probability $q$ of being X, the remaining horizon and the contract state suffice. Denote the live indicators by $d_X,d_Z$. The squared-error fit and its expected loss before reading are

$$
\hat y=\tfrac34(qd_X X+(1-q)d_Z Z),\qquad
\ell=1-\tfrac9{16}(q^2d_X+(1-q)^2d_Z).
$$

The independent omitted sign has mean zero. The flip contributes the multiplier $3/4$. Orthogonality of the signs gives the risk, and predictions have no effect on feedback. For a row with weights $(l,s)$ below, its probability is $(ql+(1-q)s)/16$ and the new belief is $ql/(ql+(1-q)s)$. Actual orientations within each row convey no further information.

| Live signs | Observation | Source X | Source Z |
|---|---|---:|---:|
| X | match outcome | 14 | 8 |
| X | miss | 2 | 8 |
| Z | match outcome | 8 | 14 |
| Z | miss | 8 | 2 |
| Both | agree | 8 | 8 |
| Both | disagree, X matches | 7 | 1 |
| Both | disagree, Z matches | 1 | 7 |

Let $S(V)$ minimize current loss plus expected continuation $V$ over the two single reads. Let $B(V)$ use the pair before any use charge. Define $T_r(V)=\min(S(V),B(V)+r)$, with $T_\infty=S$ for a nonmember. Denote the installed rate by $c=5/32$, purchase price by $F=1/2$ and membership fee by $e=1/16$.

With zero terminal values, write $N$ for never buying or renting, $L$ for active access, and $R(r)$ for rental only before adding the enrollment fee. For each positive remaining horizon $n$,

$$
N_n=S(N_{n-1}),\qquad L_n=T_c(L_{n-1}),\qquad
R_n(r)=T_r(R_{n-1}(r)).
$$

The order costs $E$ and uninstalled adaptive values $A$ before adding enrollment are

$$
\begin{aligned}
E^0_n(r)&=F+L_n,\\
E^1_n(r)&=F+T_r(L_{n-1}),\\
A^d_n(r)&=\min\{E^d_n(r),T_r(A^d_{n-1}(r))\}.
\end{aligned}
$$

Thus D1 permits a rental on the order date. Both date and input decisions precede current signs. The outer choice compares the nonmember value with the member value plus $e$. All recursions optimize future learning as well as current error.

## All fixed dates

For $r\ge c$, including no membership, a binding purchase on request one can copy any later finite-date plan. Before the later activation, ignore the additional capability or use it to replace rentals at weakly lower cost. On the first request under D1 the two policies have the same pre-activation rights. Both pay $F$ exactly once, even if the later activation falls outside service. For $r<c$ a member can instead keep renting, imitate every action and save the fee plus any usage difference. For nonmembers the earlier-date argument is unchanged. Never buying remains a candidate in both cases. Any lottery chosen before service averages conditional bills and cannot beat their minimum.

## A certificate for every nonnegative rental price

Use only time-belief states generated from 9/16, including states reached by arbitrary read choices. Define $H=21/64$. [tariffs.py](tariffs.py) proves the following lower bounds over all 262,144 decision nodes by the directed arithmetic below.

| Difference | Lower bound |
|---|---:|
| $F+L_n-R_n(H)$ | 0.020940281410 |
| $F+S(L_{n-1})-N_n$ | 0.144638288284 |
| $F+B(L_{n-1})+H-N_n$ | 0.110760911161 |

Each fixed complete rule has nonnegative expected rental demand. Holding it fixed makes its bill affine and nondecreasing in $r$. Minima preserve monotonicity. In particular this holds for both rental-only and adaptive member values at each state. This argument does not require the optimal read sets to be nested.

1. **Member, low prices.** For $c\le r\le H$, $R_n(r)\le R_n(H)<F+L_n$. Delayed ordering costs at least immediate ordering because the initial pair would cost at least $c$. Thus even a continuation that never orders strictly beats ordering now at every state. For $0\le r<c$ copying any purchase with rentals strictly saves on every purchasing path. Consequently all optimal member policies avoid purchase at these prices.
2. **Member, high prices.** At the starting prior, $e+R_{64}(H)$ exceeds $N_{64}$ by at least 0.035838763100. By step 1 this is also the optimal member bill at $H$ for both delays. Monotonicity of the optimized member bill excludes enrollment from either global optimum for $r\ge H$. Independently, the last two rows above exclude even a conditional D1 order throughout this high-price range, since the learner can always continue as Never.
3. **Nonmember.** Under D1 the second row rules out purchase at every node. Under D0 define the three starting bills $a=A^0_{64}(\infty)$, $f=F+L_{64}$ and $b=N_{64}$. The verified differences $f-a\ge0.006392546503$ and $b-f\ge0.005024426667$ give $a<f<b$. The best finite nonmember date under D0 must be the first. The optimum with access uses both signs strictly on request one. Any later date forces a single read there and pays the same fee.

Put $m(r)=e+R_{64}(r)$. These steps give **global** bills at the starting prior for all $r\ge0$.

| Delay | Fixed | Adaptive |
|---|---|---|
| D0 | $\min(m(r),f)$ | $\min(m(r),a)$ |
| D1 | $\min(m(r),b)$ | $\min(m(r),b)$ |

For $r>H$ the formulas follow because both the pure rental bill and the best enrolled adaptive bill exceed $b$. No assumption about optimal member behavior under immediate activation above $H$ is needed.

### Crossings and ties

The finite history tree has finitely many deterministic read rules, each with a tariff-independent optimal conditional fit. Therefore $m$ is continuous and piecewise affine. For $r_1<r_2$ with $m(r_2)\le b$, every optimal renter at $r_2$ must rent with positive probability. Otherwise its bill would be at least $e+b$. Using that rule at $r_1$ strictly reduces its bill. Once $m>b$, monotonicity excludes any return to $b$ or below.

The [three pairs of opposite signs](bounds.txt) now give unique roots $\alpha,\beta,\gamma$ for $m=a,f,b$ respectively. Floating-point bisection only proposed dyadic neighbors. The saved checker proves both endpoint inequalities for each root directly. The exact roots are specified by these equations. The immediate timing saving is zero up to and including $\alpha$, then $m-a$ until $\beta$, then $f-a$. The delayed saving is identically zero.

- At $\alpha$ the adaptive class can choose rental only or the plain conditional purchase policy. The latter orders with probability 0.198893094774. The fixed class attains the same bill through rental only.
- At $\beta$ the fixed class can rent only or buy immediately without enrolling. Their purchase probabilities are zero and one. The adaptive class already chooses the plain conditional policy.
- At $\gamma$ both delayed classes can rent only or decline enrollment and use one sign. Neither orders.

At those equalities the frozen convention declines enrollment. Mixtures of tied optima interpolate their counts. Other read ties within pure rental cannot change the zero order count. The main quoted policies have strict local comparisons throughout, and the optimal enrolled maps coincide exactly.

## Implementation and precision

[plan.py](plan.py) uses odds $(9/7)7^i4^j$ starting at $(0,0)$, with integer moves from the table and a self-loop for agreement. It includes all nodes reachable under any sequence of those moves. For relative posterior weights $u,v$, the fit triple is $(3u,3v,4(u+v))$. The [seal](seal.json) hashes the protocol, planner, graph, fits, and each policy's bytes in increasing request and node order. Codes 0, 1, 2 select X, Z, both. Adding 4 orders now. Once active, use the low bits of PlainFirst0. All First policies encode the specified order at any possible starting node. Enrollment and delay are fixed by the arm names. The two enrollment alternatives are compared by their optimized starting costs.

With scale $Q=2^{240}$, all certified tariffs are exact. In each action combine risk and expected continuation over a common denominator, then floor once. A positive-horizon value is a lower bound with error below $n/Q$ by induction, since expectations and minima preserve the previous uniform error bound. The main planner stops if competing intervals overlap. Symmetric odds are impossible because the initial factor of nine cannot cancel. The price checker needs only bounded minima, even at local ties. It subtracts 64 scaled units from each difference before rounding its lower bound down to 12 decimals.

[replay.py](replay.py) regenerates and verifies all hashes before scoring. It enumerates all eight raw sign triples per request, with weights 1 or 7 out of 32 in each world. It masks unseen signs, groups equal observations and derives likelihood moves from the two raw masses independently of the planning table. Each world starts with $32^{64}$ units, making all splits integral. The replay checks posterior odds, mass conservation, order dates, activation and use eligibility. Matching the source and sign law suffices for paired expected differences by linearity. No arm sees another's history.

For each date and policy the exact order, rental and installed counts are saved in memory as numerators over $16\cdot32^{64}$. The digest in [results.txt](results.txt) binds those vectors in arm order. Conditional residual losses use only live signs and are floored at scale $2^{232}$, giving total error below $64/2^{232}$. All ten replayed bills agree with the backward values within $10^{-65}$ before decimal display. Exact equality at the quote follows from matching action bytes and histories. The five plain controls also agree with the released values within $10^{-12}$.
