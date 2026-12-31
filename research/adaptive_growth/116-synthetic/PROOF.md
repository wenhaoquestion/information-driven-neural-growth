# Why sharing changes the value of a port

[Protocol](PROTOCOL.md) · [All bills](results.txt) · [Unrestricted order test](audit.txt)

## Information and the local likelihoods

Let $q$ be the probability that the relevant source is X immediately **before** this request. For a learner with live indicators $d_X,d_Z$ the best squared-loss fit and its risk before reading are

$$
\hat y=\tfrac34(qd_X X+(1-q)d_Z Z),\qquad
\ell=1-\tfrac9{16}\{q^2d_X+(1-q)^2d_Z\}.
$$

The signs are independent of the source and each other. An omitted sign has mean zero, the flip multiplier has mean $3/4$ and the prediction does not affect feedback. Orthogonality gives the risk. The other learner's current data never enter this fit.

For each delivered observation class the last columns give 16 times the likelihood under each source. The sign orientations within a row have the same likelihood ratio.

| Read | Event | X source | Z source |
|---|---|---:|---:|
| X | matches outcome | 14 | 8 |
| X | misses | 2 | 8 |
| Z | matches outcome | 8 | 14 |
| Z | misses | 8 | 2 |
| Both | agree | 8 | 8 |
| Both | differ, X matches | 7 | 1 |
| Both | differ, Z matches | 1 | 7 |

A local row $(l,s)$ has probability $(ql+(1-q)s)/16$ and multiplies the prior odds by $l/s$. Under **disclosure with a common source** two rows $(l,s),(u,v)$ have probability

$$
\frac{q lu+(1-q)sv}{256}
$$

and multiply the odds by $lu/(sv)$. This conditions on the single hidden source before multiplying. Only after both predictions and outcomes does the common belief change. These rules keep odds on $(9/7)7^i4^j$ starting at $(i,j)=(0,0)$.

### When separate optimization is valid

Under privacy fix all pre-service choices and random seeds, including the first rental opportunity. On each side the data and actions available thereafter have the single-learner marginal law under **either** source distribution. Loss and charges add. Each side therefore has its own single-learner lower bound, and the two minimizing policies can run together. Even a common source cannot improve their fits through the unobserved actions of a partner. Randomizing the assignment averages such bills.

With **independent sources and disclosure**, posterior independence is preserved given the full history. At each step the choices are already fixed when the independent fresh data arrive, so the likelihood factors. After request one, contracts, feasible actions and losses separate. Induction from zero terminal value gives a sum of local values, attained using local rules. On request one any inferrable allocation can already be chosen before service. If both enroll, preassign the opportunity to one of the exchangeable members. With one member give it the opportunity. This proves the same optimum as privacy for each timing class, even when disclosure is free.

With **a common source and disclosure**, multiplying local posterior odds would count the prior twice. The next common belief depends on both experiments, so individual continuation values cannot simply be added when the first rental limit ends. The planner uses the joint observation law throughout all 64 requests.

## Complete date and contract comparisons

A binding purchase on a finite date can move to request one with the same total installation fee. Copy all reads from the original plan, replacing earlier rentals with cheaper installed uses when necessary. This frees any displaced rental and preserves all delivered data. Under privacy this simulation requires only the original local rule and the preassigned opportunity. Under disclosure the joint rule can track the old contracts internally. Eliminate any enrollment for a port now installed at the start. Apply the argument to either or both learners. Lotteries over dates and contracts cannot improve the minimum of their component bills.

Write N for a nonmember, R for a renter and L for a live port. The fixed starting pairs are NN, NR, NL, RR, RL and LL up to exchange. The adaptive starting pairs before orders are NN, NR and RR. Charge entry $1/16$ per R and $1/2$ per fixed L. At a decision node, previously paid fees are sunk.

Let $W_t(s,q)$ be the joint value at the start of request $t$ with contract pair $s$ and **no further purchases**. Put $W_{65}=0$. Minimize over ordered read sets, allowing both signs only for R and L, with no simultaneous rentals at $t=1$. For read pair $u$, add both risks, $9/32$ per rented and $5/32$ per installed second input, then the expectation of $W_{t+1}(s,q')$ under the joint likelihood. Local values use the same recursion with one observation law. When both enroll privately the learner denied the first opportunity can still install immediately.

For adaptive decisions allow an order subset $D$ of uninstalled slots before either sign pair, including the empty subset. Pay $|D|/2$, change the corresponding slots to L, then optimize the reads and use adaptive continuation values. This includes simultaneous orders and orders by members. [model.py](model.py) and [plan.py](plan.py) use the following reductions.

- A purchase can wait until its first use at the same fee. When an existing port could serve the only pair, use it first and defer a second installation. With a common belief and disclosure, swapping which learner performs a given experiment preserves the sum of risks and the common likelihood. Future rules depend on the updated belief and contract pair. This exchange never transfers live data between learners.
- For NR, installing N keeps the other learner's rental rights. Installing R instead leaves only a nonmember alongside the port. The richer pair can imitate the poorer pair. Initial entry is already paid.
- Assign each unordered pair of experiments to feasible slots at the least price for a given resulting contract pair. Retain the learner assignment for accounting. In the private calculation each learner acts separately and may defer an unused order on its own.

### An independent certificate that no purchase helps after disclosure

[audit.py](audit.py) uses raw sign weights from [history.py](history.py), constructs its own grid and never imports the planner. It recomputes the six no-purchase values. At every joint time and belief it tests **all** nonempty order subsets, including the alternatives omitted above. For the post-order pair $s^D$ the test is

$$
|D|/2+W_t(s^D,q)-W_t(s,q)>0.
$$

This compares optimal read choices on both sides and includes orders with no current use. There are nine distinct contract transitions after symmetry. The smallest certified lower bound is **0.119653796013**, for NN to NL. The [other eight bounds](audit.txt) are also positive. The grid includes unreachable states from the first-request constraint and covers every feasible posterior.

Induct backward. At the last request there are no later orders. If adaptive and no-further-purchase values coincide at the next request for every contract, every nonempty order now has exactly the premium tested above. The empty subset attains $W_t$. This proves equality and strictly excludes any purchase on a positive-probability path. It also explains why the optimal conditional policy itself meets the fixed comparator. The local audit separately minimizes over waiting and purchasing, including unused ports, at each private node.

## Verification and precision

[seal.json](seal.json) binds the protocol, model and planner, contract ordering, belief graphs, live fit triples $(3a,3b,4(a+b))$ for posterior weights $a,b$, policy bytes and selected starting contracts. The graphs contain 262,144 local and 1,036,288 joint time-belief nodes. The hashes cover the layer sizes, state order and likelihood increments. Each layer lists fixed then adaptive maps in contract order. Local slot codes are $3d+x$, with $d$ the order bit and $x=0,1,2$ for X, Z and both. Two extra first-layer maps cover denied members. Joint codes are $9D+3x+y$, with order mask bits 1 and 2 in current slot order. Sort by N, R, L, then by learner, before decoding each request.

The planner uses scale $2^{240}$ and exact dyadic fees. It floors each learner's current risk and the expected continuation separately. Expectations and minima preserve a uniform error bound. The joint error is below three scaled units per remaining request, and a sum of two local values has error below four per request. The planner rejects unresolved comparisons within 256 units after symmetry reductions. The audit floors conditional risks at scale $2^{224}$, then floors each belief mixture and the continuation. Its joint error is below $5\cdot64$ units. It subtracts 320 units before rounding each premium down.

[replay.py](replay.py) verifies the seal before pricing. For each read set [history.py](history.py) enumerates the eight raw triples with conditional weights 7 or 1 out of 32, masks unread signs, then groups observations by their likelihood ratios. Under pooling, current residuals use the old posterior and own inputs only. The next transition multiplies raw event weights within each world. The conditional masses start at $32^{128}$ per source, so every split is integral. Each reached node checks both conditional masses against its posterior odds. The replay tracks physical learner labels, first rental capacity, dates, activation and all fee components. Its digest binds source-conditional order, rental and installed use weights by plan, learner and date.

For private policies histories are independent **conditional on the source indices**. Hence their exact joint weight is the product of the two local conditional weights, mixed over two common or four independent worlds. The replay uses this factorization, checks the first capacity in each world and verifies identical expected bill components across the two mixtures. Joint order probabilities can still differ. For adaptive NN both learners order with probability 0.040263340143 under a common source versus 0.039558463149 under independent sources.

Rounding residual expectations down at scale $2^{224}$ bounds each replay bill error by $128/2^{224}$. All 18 unformatted bills match the backward calculations within $10^{-65}$. Fee brackets expand each difference by that replay error bound in each direction before outward rounding to 14 decimals. The error bound applies once per direction because both totals are lower approximations. Exact ties follow from feasible policies and dominance, independently of display precision.
