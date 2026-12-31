# Bounding the private optimum without fixing the inventory distribution

Use the [frozen rules](PROTOCOL.md). Write $V_n(k)$ for the [public optimum](../172-synthetic/PROOF.md) with $n$ pairs left, balance $k$ and fees excluded. Set $V_0(k)=0$. All contracts with spot access pay the same three fees. They cancel from the disclosure comparison. The public paid bill is $P=V_3(3)+3/125$. Write $H$ for the optimal private paid bill.

## Public comparison and opening search

Fix all random coins before service. A randomized plan averages costs of deterministic plans. Conditioning also removes any shared randomization between pairs. In the public problem, knowledge of the entry balance permits simulation of any private strategy, including its response to a denial. B can ignore public information. When comparing a plan conditional on stock $k$, the public optimum can only be cheaper. This remains true when a private plan was designed for a different entry law.

The [public reductions](../172-synthetic/PROOF.md#state-and-feasible-policies) apply to this relaxation. An earlier binding installation permits the same reads at weakly lower costs and frees rental capacity. A member can rent more cheaply than spending a spot right and retain the right. For a public balance these arguments cover every first allocation, including a rental fallback on denial. A general private meter request at the opening becomes a known grant or a known denial in the relaxation. On a grant B cannot rent that request. B's choice cannot be contingent on a reply B never sees.

The [released enumerator](../172-synthetic/seal.py) checks 759 binding, 451 empty and 566 positive-balance script pairs after removing equivalent maps. The first records fall into match and miss for one sign, and agreement or disagreement won by either sign for both. Within a class the detailed record has the same conditional distribution under either source. Any splitting of a class into two symbols can be represented by randomizing the bit on that class, then revealing the sampled table to the receiver to relax the problem. The sender retains its own record and gets no response. Conditional independence given the source and additivity of the two private continuations justify the reduction, including a terminal value for A. Once the first allocation is fixed, no other decision of B can affect the inventory.

The winning reduced opening at every positive public stock is NXM with RBZ as decoded in the [README](README.md#what-a-learner-can-do). Call it $o$. The smallest positive-stock gap to any other reduced opening across these horizons exceeds 0.0034. At zero, $o$ still wins, tied with its role swap. There are two cases for a deterministic private opening.

1. **A queries at the opening or the allocation, memberships, directions or dates differ from $o$.** At every positive stock the public relaxation then uses a different reduced opening or a dominated service. To see the latter cases explicitly, $o$ has no installation, so moving a finite date to request 1 cannot give $o$. Replacing a spot purchase by a rental still leaves A reading both. A redundant enrollment adds 1/16. Thus the public runner-up gap applies at positive stock. No penalty is required at zero.
2. **The same opening choices through the first reads as $o$, without a query.** The visible records and any binary maps are independent of inventory. The class reduction above can be made with tables independent of stock. It suffices to bound each deterministic class table. A different reduced code pays the public gap at every positive stock. A complement is equivalent. For $o$ itself the private recursion below is exact for a given entry law and public terminal bill. No balance-dependent map or extra signal is available.

These comparisons are used at the first pair and at two specified reference laws. They do not presume that enrollment or signaling would be suboptimal for every unknown law.

## Decisions from replies

For source probability $q$ and selected signs $r$, the conditional mean is $3(qX+(1-q)Z)/4$ with unread terms zero. Predictions do not affect feedback. The loss before current signs is

$$
L(q,r)=1-\frac9{16}\left(q^2\mathbf1_{X\in r}+(1-q)^2\mathbf1_{Z\in r}\right).
$$

Initial source odds are 9/7. The [event likelihoods](../172-synthetic/PROOF.md#read-decisions-and-opportunity-costs) update them by the local likelihood ratio and once by the incoming symbol ratio. At opening $o$, the ratio for B's report is 1/7 on a Z win and 5/3 otherwise. A's report multiplies B's odds by 7/4 or 1/4. Hidden inventory is independent of this pair's source and first records.

Let $p_k$ be the probability of starting with $k$ rights. Write $T_g=\sum_{k\ge g}p_k$. Conditional on a legal local history with $g$ grants and no denial, every starting stock $k\ge g$ produces exactly the same replies. The probability of that history given the source is identical for those stocks. Hence stock and source remain conditionally independent. The remaining inventory $k-g$ has weight $p_k/T_g$. Another attempt succeeds with probability $a_g=T_{g+1}/T_g$. A denial proves zero inventory and contributes no source evidence. No further query is needed.

For the pair being optimized, let $W(j)$ be its public future bill at exit stock $j$. Give A the entire terminal value. B's continuation is independent of remaining stock. Let $D_t(q)$ be A's optimal depleted value from request $t$ with $D_{65}=W(0)$. It minimizes over single signs. For A before any denial write

$$
J_{65}(q,g)=\sum_{k\ge g}p_k W(k-g)/T_g.
$$

Use $J_t(q,3)=D_t(q)$. For $g<3$ take the minimum of the following three alternatives on requests 64 down to 2.

- For $r=X,Z$, pay $L(q,r)+\mathbb E_r J_{t+1}(q',g)$.
- For an attempt, pay
  $$(1-a_g)D_t(q)+a_g\left(L(q,\mathrm{both})+1/3+\mathbb E_{\mathrm{both}}J_{t+1}(q',g+1)\right).$$

The denial branch uses **the same request** in $D_t$, so its fallback still predicts and learns. A grant cannot be declined. This induction optimizes all legal continuations for $o$ with the specified $W$. The script checks that their conditional choices separate beyond rounding error.

## Feasible upper bound

[design.py](design.py) uses $W=V_{n-1}$ with $n$ pairs left. It selects the first pair's public policy at known initial stock three. It computes the next entry law by backward recursion on indicators of each exit stock, separately under the two sources. No realized records pass between pairs. It optimizes pair two for that law, derives the actual new entry law and optimizes pair three for the latter. The two laws appear as exact fractions in [policy.json](policy.json). At both reference laws the extra cost of $o$ with this private recursion over public service is smaller than the probability-weighted public runner-up gaps at positive stocks. The opening search above therefore certifies these individual minimizations.

For each position the local excess is the expected current bill excluding fees plus the expected public exit value minus the expected public entry value. Consecutive values cancel under the induced laws. The first excess is zero, the second is about 0.0000092936333 and the third about 0.0000000073083. The [replay](score.py) independently charges first risks, every subsequent loss, membership, both bits, all rentals and grants and the three fees. Its total minus $P$ agrees with the sum. This policy is feasible. The terminal estimates for pairs one and two allow future disclosure, so the construction alone does not prove joint optimality.

## Allowing the first pair to change its mind

Grant the **last** pair public service, but keep the second pair's meter private. Let $p$ be the reference distribution entering pair two from the sealed first policy. Every component is positive. The preceding calculation gives a lower bound on the minimum second-pair excess at $p$ of $d>0.0000092936333$. For any fixed legal second policy $f$, including its maps, priors used in decisions and fallback, define

$$
e_k(f)=\mathbb E_f[\text{pair two cost before fee}+V_1(K_{\rm exit})\mid K_{\rm entry}=k]-V_2(k).
$$

Each $e_k(f)\ge0$ by public relaxation. At $p$, every such policy has $\sum p_ke_k(f)\ge d$. For any other full-support entry distribution $u$, its prescribed policy can still run at $p$ with the same decision rules, including any beliefs those rules compute. Thus

$$
\sum_k u_ke_k(f) \ge d\min_k(u_k/p_k).
$$

If $u$ drops any stock, the right side vanishes. Public relaxation on the remaining stocks proves the same inequality directly, with no need to extend a policy to impossible histories. Let $A(\pi)$ denote the first pair's expected bill before fee plus the expected $V_2$ at exit under first policy $\pi$. With $u$ its exit law, the relaxed total before fees is at least $A(\pi)+\min_j d u_j/p_j$. Minimize over $\pi$. The two minima commute, giving four ordinary first-pair problems with terminal bills

$$
W_j(k)=V_2(k)+\mathbf1_{k=j}d/p_j.
$$

Each change is a proof device, never a cash charge. Reoptimize the whole continuation for opening $o$ separately for each $j$. For other openings the original first-pair public gap alone suffices since the adjustments are nonnegative. [bounds.py](bounds.py) takes the minimum of that gap and the four reoptimized increases. The smallest comes from $j=0$ and exceeds 0.00000928295298. This lower bound on $H-P$ covers all changes to earlier spending. The sealed upper bound gives the [reported narrow interval](bounds.txt).

## Arithmetic and reproducibility

- The primary calculation uses $Q=2^{240}$ and the [public certificate](../172-synthetic/PROOF.md#error-bounds-and-replication). It verifies the complete public seal, with at most $512n/Q$ error for $n$ pairs. Private terminal averaging floors once. In a private step risk, expectation, spot price and reply averaging cost at most four downward units combined. Minima and expectations preserve uniform error. The opening mean floors once. To isolate the constant terms the code subtracts the depleted A mean from the one-pair zero-stock bill, adding at most 512 plus 127 units of uncertainty. Even adding the two-pair public terminal error, 254 units for private averaging and the two-pair public entry error stays below 4096 units for each excess. The penalty subtracts that allowance **before** division by $p_j$ and floors the adjustment. Modified first-pair comparisons allow another 4096 units on each value. [bounds.txt](bounds.txt) rounds the first four diagnostic rows to nearest. Final intervals round outward.
- Hash actions by pair in service order, then within each pair by offset 0, 1, −1, request 2 through 64, grant count 0 through 3 followed by the depleted column, then [lattice index](../128-synthetic/continuation.py). Bytes 0, 1 and 2 mean X, Z and ask. The depleted column also specifies fallback. The linked public seal binds the fits, transitions and B's rental actions.
- The forward calculation propagates source masses exactly and floors each later risk at scale $2^{192}$, losing less than $378/2^{192}$ over three pairs. Each [conditional row](results.txt) hashes grants, denial probability, the two joint denial and fallback probabilities and the four exit probabilities as reduced fractions joined by single spaces, integer for denominator one and no newline. The true stock determines only the reply and accounting. The action lookup cannot use it.
- [audit.py](audit.py) imports the [earlier independent checker](../172-synthetic/check.py) and [raw sign kernel](../160-synthetic/independent.py). It rebuilds the public controls, multiplies each hidden value by the unnormalized mass of stocks still possible, and applies the actual exit bills directly. It rounds upward at scale $375\cdot2^{160}$ with exact charges. After normalization each ceiling adds at most one unit. The depleted branch uses the same bound. Fewer than 2048 units cover the three-pair recursion, differences and reconstructed costs. The check propagates predictive mass, checks posterior odds and denial splits, and independently reprices the four terminal changes.
- The first development run of the lower-bound script stopped before producing a bound because it tried to unpack a mapping as two values. Reading the mapping directly fixed the call. The policy and its replay were unchanged.
