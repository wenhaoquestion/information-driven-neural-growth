# Optimality and accounting for the shared bank

## State and feasible policies

Write $V_n(k)$ for the optimal cost of $n$ pairs with $k$ rights before the next pair. Exclude the constant option fees until the end. Set $V_0(k)=0$. Independence and the [information rule](PROTOCOL.md) leave only $n,k$ at each new opening. More rights can always be ignored. Random coins fixed in advance give a mixture of deterministic plans, so one deterministic plan suffices. Fix the designee as A by symmetry.

After the simultaneous exchange only A can spend rights. Assign the whole bill for later pairs to A's terminal value. B's private continuation does not affect the balance or A's observations. Each minimizes a separate conditional expectation even though their beliefs are correlated. Add the expectations, without conditioning either policy on the other's private history.

The [released reductions](../160-synthetic/PROOF.md#feasible-sets) still apply.

- Move any binding installation to request 1 and simulate its old policy. The purchase price stays fixed, earlier rentals become cheaper installed reads and first-request capacity can only increase. Drop redundant enrollment. A member with spot access strictly prefers rental at 9/32 over 1/3 for identical evidence and retains its rights.
- For each visible first record, condition on the likelihood class below. Record details within a class have the same law under either source. Splitting a class with a binary map gives a randomized channel on classes. Conditional on the source the first records are independent. Draw the channel's table entries before service and reveal the table to its receiver. This preserves the incoming experiment if the table is ignored and can only help the receiver. The sender's optimal continuation depends on its record and incoming bit, with no subsequent response or joint constraint. Each receiver's marginal problem is therefore preserved or improved, including A's terminal bill. Fixing the two tables to a best deterministic realization suffices.
- A silent direction, a paid constant and the nontrivial class tests up to bit complement give three codes on a single sign and five on both. Write N for no membership, R for membership and L for installation. The second character X, Z or B specifies the read. The last one is silence, constant, match (M), agreement (E) or disagreement won by X or Z. The first-request constraint removes only simultaneous use of two noninstalled double reads.

| Opening class | A scripts | B scripts | Conflicting pairs | Legal pairs |
| --- | ---: | ---: | ---: | ---: |
| Binding | 28 | 28 | 5 × 5 | 759 |
| Bank empty | 17 | 28 | 5 × 5 | 451 |
| Bank positive or unlimited | 22 | 28 | 10 × 5 | 566 |

The [seal](seal.json) lists all minimizing reduced scripts. The two tied scripts on binding and zero balance exchange roles with identical fixed cost and identical weighted continuation states. Both choose never. Positive balances and unlimited access give only NXM with RBZ. No private comparison or distinct runner-up remains unresolved.

## Read decisions and opportunity costs

Let $q$ denote the current probability of X as source. Given the chosen signs $r$, predict $3(qX+(1-q)Z)/4$ with unread signs replaced by zero. Conditional means minimize squared loss and do not influence feedback. Independence of fresh signs gives expected loss

$$
L(q,r)=1-\tfrac9{16}\left(q^2\mathbf 1_{X\in r}+(1-q)^2\mathbf 1_{Z\in r}\right).
$$

Class likelihoods below are in sixteenths. A win requires disagreement and the named sign matching the outcome.

| Read | Events in order | Under X | Under Z |
| --- | --- | --- | --- |
| X | match, miss | 14, 2 | 8, 8 |
| Z | match, miss | 8, 8 | 14, 2 |
| Both | agreement, X win, Z win | 8, 7, 1 | 8, 1, 7 |

For a column pair $(a,b)$ use mass $(qa+(1-q)b)/16$ and posterior $q'=qa/(qa+(1-q)b)$. Multiply the prior odds 9/7 by the local likelihood ratio and, once, that of the incoming bit. Sum likelihoods over events producing that bit. This gives the [released lattice](../128-synthetic/continuation.py) with odds $(9/7)(3/5)^s 7^i4^j$ for offsets $s=0,1,-1$.

For a nonmember A in the bank, let $d$ equal one for a double read and zero otherwise. Use the following recursion for requests 64 down to 2.

$$
A_{65}(q,k)=V_{n-1}(k),\qquad
A_t(q,k)=\min_{r:\,d\le k}\{L(q,r)+d/3+\mathbb E_r A_{t+1}(q',k-d)\}.
$$

Zero balance permits both single-sign choices. For the other modes use the same risk and transitions with no depletion and legal per-use charges. B has zero terminal cost. A member carries the unchanged future bill. Average over the two first records and their simultaneous messages for each opening, charging every first read, membership, bit and installation. A first spot exercise enters request 2 with $k-1$. Minimizing gives $V_n(k)$ by backward induction. The paid bank total is $V_m(m)+m/125$.

[seal.py](seal.py) subtracts $V_{n-1}(k)$ from the private value at balance $k$. This sets the terminal term to zero and adds the following opportunity cost to the spot price on each private exercise.

$$
V_{n-1}(k-1)-V_{n-1}(k).
$$

Adding the future value at the post-opening balance back once cancels the subtraction. For example, with one pair still to come, spending the last right now costs that pair about 0.005625308 beyond the spot price. Reducing a balance of two to one costs about 0.003076058. These are differences of future optimal bills. They are never charged as cash.

## Where the cost of refusal enters

[replay.py](replay.py) verifies the seal and propagates the two hidden-source masses separately through the selected policies. It uses the [raw visible records](../128-synthetic/observations.py), keeping exact integer masses with denominator $256\cdot32^2$ after the first exchange and multiplying by 32 per subsequent request. A spot exercise decrements the actual balance exactly once. The script checks source mass, posterior odds, nonnegative inventory and equality of expected exercise count and mean balance drop. The partner's rentals never decrement the bank. Each transition row gives the next-balance probabilities from zero through the starting balance. Its digest hashes the reduced fractions in that order, integers for denominator one, separated by single spaces without a newline.

For each bank history use the unlimited private value $U_t(q)$, terminal zero. At the bank's chosen read compute

$$
L(q,r)+d/3+\mathbb E_r U_{t+1}(q')-U_t(q).
$$

This nonnegative difference is the cost of the actual choice if unlimited service follows. Summing on the bank's own paths cancels the continuation terms in expectation. All selected openings and partner actions agree. Thus the sum equals the excess bill over unlimited service. When unlimited would buy and the bank declines, split the difference by whether the balance is zero (empty) or positive (reserve). The script keeps any other action changes separately. Counts are expected occurrences and may include several on a path. This avoids assuming the two policies see the same later evidence.

## Error bounds and replication

The primary scale is $Q=2^{240}$. Each private step floors its risk and continuation expectation once each, plus at most one spot price rounding. All first-stage quantities are exact except a possible spot price and the combined continuation average. A pair adds at most $2\cdot63\cdot3+2<512$ downward units. Minima and averages preserve uniform error bounds. Adding back the subtracted future bill commutes with flooring in integer scale units. At a fixed state it shifts all choices equally. Hence a lower bound for any action with $n$ pairs left has error at most $512n/Q$ in the original coordinates. The code checks strict gaps beyond this width or identical signatures. Differences use opposite endpoints. Displayed intervals round outward. Other values are nearest decimals. The forward risk approximation loses at most $126/2^{192}$ per pair. In the refusal decomposition each difference has error at most $189/Q$ and there are at most 63 terms per pair.

[check.py](check.py) imports neither the bank optimizer nor its replay. It uses the [separate raw-record kernel](../160-synthetic/independent.py) to sum over masked sign triples and enumerate openings again. It initializes terminal states with the full future bills, includes the fee in each pair, and rounds combined conditional costs upward at scale $375\cdot2^{160}$ where prices are exact. At most 126 private ceilings and one opening ceiling per pair give a bound of 128 units per pair. This check independently propagates total predictive mass, verifies exact distribution hashes and reconstructs losses and payments. Its upper and lower bounds fit inside every printed interval for the bank totals and differences.

The receipt hashes actions by offset 0, 1, −1, request 2 through 64, mode and then lattice index. At one pair left the modes are N, R, L, unlimited, balances 1, 2, 3. At later horizons repeat N and the three positive balances. N also supplies the zero-balance decisions. The action bytes 0, 1, 2 mean X, Z, both. The transition and fit hashes match the [earlier receipt](../128-synthetic/seal.json). The first fit stores the two numerators and denominator.

## Larger banks

Let $C_m$ be the optimal paid bank bill, $C_0=0$, and $B$ the single-pair binding optimum. Then $C_{a+b}\le C_a+C_b$. For the first $a$ pairs reserve $b$ rights. Apply the optimal $a$-pair policy using the actual balance minus $b$. At the boundary at least $b$ rights remain. Optimize the last $b$ pairs at their actual balance. This can cost no more than $C_b$, since more rights can be ignored. Only the balance and known horizon are needed. Reoptimizing at the boundary avoids any need to remember leftover rights from previous groups.

For $m=3h+r$ with $r=0,1,2$, set $s_j=jB-C_j$. The preceding inequality gives

$$
mB-C_m\ge h s_3+s_r.
$$

The [verified bounds](verification.txt) give $s_3>0.00346456$ and $\min(s_0,s_1,s_2)>-0.00237470$. Thus every $h\ge1$ wins strictly, including against separate rights since those lose to binding. Unlimited service supplies the opposite bound $mC_{\infty}\le C_m$ where $C_{\infty}$ is the one-pair paid unlimited cost. No monotonicity of per-pair savings is required.
