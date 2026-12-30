# What a skipped sign hides

All claims use the [frozen law and timing](PROTOCOL.md). Write $p$ for the probability that X is the source, and $B$ for reading both signs. The two-tick training log carries no information about the fixed world. Swapping twice cancels and permuting the independent, identically distributed flips leaves their joint law unchanged. The same initial law and two-step kernel give the same probability to every logged path. Thus $p=1/2$ at the first request.

## Likelihoods and optimal decisions

A fresh sign has no information about the world before the outcome arrives. When only X is observed, Y matches it with probability 7/8 under I. Under S the unobserved Z is fair and independent of X, so Y matches X with probability 1/2. Exchanging sources gives the Z experiment. When both are read, equal signs give the same likelihood in either world for each value of Y. Disagreement has probability 1/2 and a match to the true source then occurs with probability 7/8.

| Read | Observable event | Probability in I | Probability in S | Odds multiplier |
|---|---|---:|---:|---:|
| X | Y = X | 7/8 | 1/2 | 7/4 |
| X | Y ≠ X | 1/8 | 1/2 | 1/4 |
| Z | Y = Z | 1/2 | 7/8 | 4/7 |
| Z | Y ≠ Z | 1/2 | 1/8 | 4 |
| B | X = Z | 1/2 | 1/2 | 1 |
| B | X ≠ Z and Y = X | 7/16 | 1/16 | 7 |
| B | X ≠ Z and Y = Z | 1/16 | 7/16 | 1/7 |

For event probabilities $u,v$ in the two worlds the predictive probability is $m=pu+(1-p)v$ and the next belief is $p'=pu/m$. The read choice depends on released history, so conditioning on that history and the choice introduces no extra likelihood ratio. The table retains every distinction that affects the posterior. Future requests depend on the past only through the fixed world, making the belief and time sufficient.

With $r=3/4$, the conditional mean is $r[pX+(1-p)Z]$ with each unread term omitted. This minimizes current squared error since the excess over the conditional mean's error is the squared difference from that mean. The prediction has no effect on the next audit. Subtracting the mean's expected square from $E[Y^2]=1$ gives

$$
R_X=1-r^2p^2,\qquad R_Z=1-r^2(1-p)^2,\qquad
R_B=1-r^2[p^2+(1-p)^2].
$$

The immediate reduction in risk from adding the second sign to the better single is $h=\min(R_X,R_Z)-R_B=r^2\min(p,1-p)^2$. For $n$ requests left, put $V_0=0$ and define

$$
Q_n(a,p)=R_a(p)+c\mathbf{1}_{a=B}
  +\sum_{e\mid a} m_e V_{n-1}(p'_e),\qquad
V_n(p)=\min_{a\in\{X,Z,B\}} Q_n(a,p).
$$

The sum runs over the chosen read's rows. Conditioning on the first choice and each observed event proves the recursion by induction. A randomized choice averages these costs and cannot reduce the minimum. One uses the same recursion restricted to X and Z **at every stage**. Myopic drops the continuation term, and Always fixes the action to B. Installation adds a constant once before service.

**Which direction can planning change the decision?** After B the learner can discard either sign and follow the continuation of a single reader. The retained observations then have exactly that reader's distribution. Thus optimal expected continuation after B costs at most that after either single. Whenever $h>c$, B already beats each single now and must also win overall. A strict loss now can be recovered only through a strict continuation improvement. Under #34's shared full audits the continuation distribution is identical for all actions, which rules out such recovery. The same exclusion holds on the last request.

## The smallest example

One request cannot give a strict witness. With two requests and equal prior, reading X first gives second-step beliefs $7/11,1/5$ with probabilities $11/16,5/16$. Reading Z reflects the beliefs. Reading B gives $1/2,7/8,1/8$ with probabilities $1/2,1/4,1/4$. Write $L(p)=\min(R_X,R_Z)$ and $[x]_+=\max(x,0)$. The final optional cost is $L(p)-[h(p)-c]_+$.

Force a single first and allow only singles later. By symmetry the bill is

$$
O=55/64+(11/16)L(7/11)+(5/16)L(1/5)=22391/14080.
$$

Force both first and a single later. The bill before read charges is

$$
D=23/32+L(1/2)/2+L(7/8)/2=2935/2048.
$$

In particular the difference in **later** errors is $O-D-9/64=1863/112640$. With optimal optional continuation, the two first-action costs become

$$
Q_X=Q_Z=O-(11/16)[9/121-c]_+-(5/16)[9/400-c]_+,
$$

$$
Q_B=D+c-[9/64-c]_+/2-[9/1024-c]_+/2.
$$

For $c<9/64$ B wins immediately and therefore overall. For $c\ge 9/64$ all positive parts vanish, so B wins overall exactly when $c<O-D=17703/112640$. Consequently the strict-loss interval is

$$
9/64 < c < 17703/112640.
$$

At the lower endpoint B ties now and wins overall. At the upper endpoint the full costs tie and Plan reads X. At $c=5/32$ the immediate loss is $1/64$ and the remaining gain after that loss is $103/112640$.

For all nonnegative prices, Plan operates at $P=\min(O,Q_B)$. Myopic operates at $Q_B$ below 9/64 and $O$ otherwise. Always costs $1391/1024+2c$ before installation, obtained by taking both on the last request as well. It ties Plan through $c=9/1024$ and loses above that price since declining the final extra read after a disagreement then saves strictly. Myopic ties Plan except from the immediate tie inclusive to the overall tie exclusive.

Add $F$ to every two-port bill. Plan beats One precisely for $F<O-P$ and ties it at equality. The largest break-even fee is $O-P(0)=13059/56320$, since increasing a nonnegative charge cannot reduce the minimum over policies. Thus One wins at $F=1/2$ throughout. When $c=5/32$ and $0\le F<103/112640$, Plan beats **all** controls. The one-port option matters even when the other two rivals both lose.

## Certification at 64 requests

Every odds ratio is uniquely $7^i4^j$ for integers $i,j$, starting at $(0,0)$. The table supplies seven possible increments. At each elapsed time the union of all increments from the preceding layer gives exactly the feasible states, since each event has positive likelihood in both worlds. [policy.py](policy.py) works backward through 262,144 time and belief pairs. Per pair it compares two actions for One, three for Plan at each price and three immediate costs per price for Myopic. Always requires no optimization. The number of states actually reached by each policy appears in [results.txt](results.txt). On this support both versions of Plan choose One's action whenever they read a single sign. This is a checked property, never a restriction on the search.

Both long-run read prices have denominator 32. In units of $2^{-160}$ every fee is an integer. The backup first combines exact risk and the conditional average of lower continuation endpoints, then rounds down once. With $n$ steps left the true cost in these units is in $[q,q+n)$ for computed integer $q$. The terminal value is exact. Averaging adds at most the previous width and flooring adds less than one unit. Taking a minimum preserves the bound. The winning interval must be disjoint from each competitor's or computation stops, except for X and Z at equal odds. Exchanging the source names and the two worlds proves that tie for any horizon. Myopic uses exact integer comparison. All selected actions passed these checks.

The [decision seal](seal.json) commits to protocol and policy bytes, ordered states, choices and linear prediction coefficients. For the short case [policy.py](policy.py) partitions prices at immediate and final ties and any root crossing within each affine segment. It includes endpoints, interior representatives and the two named prices. For the long case it includes every state, even for forced continuations. Changing a sealed source or digest stops the [replay](score.py).

[The raw check](audit.py) enumerates all eight triples per world, weighting each by 7/32 or 1/32. It masks the skipped sign before grouping, derives the odds increment from each group's two probabilities and compares the recovered kernel to the table. It sums actual squared residuals, checks the Bayes risk and independently prices all forced first choices in the short case. The long replay carries integer probability masses separately for each world with denominator $32^t$ after $t$ requests. It checks mass conservation and posterior calibration and accumulates exact read counts in expectation. Averaging the conditional bills gives the paired contrast by linearity, even though policies observe different histories.

Only the forward error contribution for each reached state and world is rounded down to units of $2^{-160}$. There are at most 262,144 such contributions per world, so each conditional or averaged bill has error below $10^{-40}$. The replay checks agreement with the backward bounds for One, Plan and all six forced choices at the reported histories. Each printed 12-place decimal is stable under perturbations of $4\times 10^{-40}$. Equality claims rely on symmetry, exact actions or fractions.
