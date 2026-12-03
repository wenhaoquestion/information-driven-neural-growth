# What a retained parent guarantees

The unit of comparison is a **visit to a promoted node after it opens**. The observation that opened it was predicted by the old leaf. Its label updates that leaf and the offset statistics inherited by the two new children. Gate weights start at one half each for the *next* visit. Candidate selection, promotion times and child initialization follow the hard-growing tree. [Hard-growth implementation](../../continuation_20261120/application/shared_offset/branch.py) · [Local mixture implementation](reversible.py)

## One local gate

On each subsequent visit to node $v$, form two Bernoulli forecasts before seeing the label.

- The **parent** $P$ uses the old leaf's offset posterior, including the opening observation. It continues learning on every visit to $v$.
- The **branch** $B$ selects the side indicated by the current bit and uses that child's served forecast. If the child has opened its own gate, its served forecast includes that gate. Every local offset model uses the same incoming base probability.

Let $p_i,b_i$ be their probabilities for label one on visit $i$. With pre-visit parent weight $w_i$, serve $q_i=w_i p_i+(1-w_i)b_i$. Write $r[y]=r^y(1-r)^{1-y}$ for the probability assigned to the observed binary label. After scoring, update

$$
w_{i+1}=\frac{w_i p_i[y_i]}{q_i[y_i]},\qquad
1-w_{i+1}=\frac{(1-w_i)b_i[y_i]}{q_i[y_i]} .
$$

Equivalently, the implementation adds $\ln b_i[y_i]-\ln p_i[y_i]$ to the log odds in favor of the branch. Update both predictors from that observation whatever their weights. The two experts can adapt using the past and the current covariates. A descendant may promote after this observation for use on its next visit. Its ancestor keeps the accumulated odds.

Let $L_P,L_B,L_v$ be the sums of negative natural log probabilities over the first $n$ visits after promotion. Multiplying the weight updates gives $w_{n+1}e^{-L_v}=w_1 e^{-L_P}$ and $(1-w_{n+1})e^{-L_v}=(1-w_1)e^{-L_B}$. Adding gives the exact identity

$$
e^{-L_v}=\tfrac12 e^{-L_P}+\tfrac12 e^{-L_B},
\qquad L_v\le\min(L_P,L_B)+\ln 2 .
$$

This holds at every prefix on every realized sequence. The units are **cumulative nats**. The argument needs normalized pre-outcome predictions and positive probabilities for the observed labels, conditions met by the finite-offset model with an interior base probability in exact arithmetic. Selection of the split using past labels does not affect the identity.

## Descendants and whole-tree comparisons

Fix a finite horizon and the tree actually opened by then. A pruning comparator makes one permanent choice at each promoted node that its earlier choices expose. **Stop** keeps the adaptive parent there forever. **Continue** takes the side indicated by the current bit and defers to that child's choice, if it later opens. Before each node's promotion, the comparator uses exactly that leaf's forecasts. Descendants below a stop cost nothing. The comparator uses the same base stream, splits, inherited states and unweighted local updates as the fitted tree. The pruning used for comparison may be selected in hindsight.

If $m$ exposed promotions have a subsequent visit by the horizon, then the root mixture's cumulative loss from initialization satisfies

$$
L_{\mathrm{root}}\le L_{\mathrm{pruning}}+m\ln 2.
$$

To prove it, cancel each node's common forecast losses up to and including its opening observation. At a stop, the local identity charges at most $\ln 2$ against the retained parent. At a continue, charge $\ln 2$ against the branch mixture. Its loss splits exactly into the sums on disjoint left and right visit subsequences. Apply the argument separately to those children until reaching stops or terminal leaves. A newly opened gate with no later visit contributes zero. This finite-tree induction holds even when labels determine which descendants open.

The always-continue pruning reproduces hard growth when gate weights have no effect on search or training. The mixture's overhead against hard growth is bounded by the sum of one $\ln 2$ allowance per exposed split. Against the always-unsplit adaptive root, the total allowance is at most one $\ln 2$. With a single promotion, hard growth and a frozen unsplit adaptive root are exactly the two local experts. A tree frozen at a later cutoff corresponds to continuing through its already-opened gates and stopping at the first future promotion on each exposed path, provided its leaf states match those of the growing backbone.

For a score that **starts partway through a run**, repeat the proof using each existing gate's posterior weight at the cutoff. On an exposed gate with subsequent visits, a stop costs at most $-\ln w$ and a continue costs at most $-\ln(1-w)$ there. Subsequent new gates retain their $\ln 2$ charges. A warm-up with no opened gates leaves the original bound intact for the scored period. A post-change or recovery window can have a very different starting weight.

## Recovery and cost

The comparator's choice at each gate is fixed over its post-promotion lifetime. The guarantee allows a large recovery-period loss if earlier observations drove the returning parent's weight close to zero. To see the limit of the mixture argument, take two constant forecasts, a parent at $1/4$ and a branch at $3/4$. After $k$ successes, the parent's weight is $1/(1+3^k)$. On the next $k$ labels, all failures, the gate incurs $\ln((1+3^k)/2)$ extra nats over the parent **on that suffix**, by the same identity with the suffix's starting weight. An oracle that uses the branch before this change and the parent afterward has a different comparator class.

Each open gate requires one retained five-offset predictor and a scalar log-odds in addition to the hard tree's state. With $d$ open ancestors on a visited path, the extra prediction and learning work is proportional to $5d$. Only the active hard-tree leaf searches for new splits. Gating can reverse predictive preference while both child subtrees and the retained parent remain allocated.
