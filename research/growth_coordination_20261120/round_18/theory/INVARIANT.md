# The exact maximum excess loss at each prefix

The remaining allowance is observable. For the primary wrapper, **initial budget minus free capital is exactly the largest cumulative excess log loss possible on its issued rows**, given what has settled. For the no-reinvestment wrapper, subtract previously discarded positive net panel gains as well. These statements hold through overlapping issues, intermediate rows and terminal settlement, with arbitrary changes in the base or proposal after feedback. [Registered policy](../BRIEF.md) · [Independent binary enumeration](check_invariant.py)

## Issue price

Let $r_y$ and $m_y$ denote the reference and mixture probabilities of the realized binary label. Define row excess loss $\ell_y=\log(r_y/m_y)$, so positive values favor the reference. For $p\ge r$ the adverse label is zero, since $m\ge r$ and $1-m\le1-r$. For $p<r$ it is one. At issue, before validity or labels are known, the exact row price is

$$
w=\max(\ell_0,\ell_1)=-\log(1-\lambda d),\qquad
d=\begin{cases}(p-r)/(1-r)&p\ge r,\\ (r-p)/r&p<r.\end{cases}
$$

For interior $r,p$, $0\le d<1$. Equal forecasts give $w=0$. Across a whole issue $W=\sum_i w_i$ is the exact maximum of the **sum** of excess losses over arbitrary binary completions. Assign the adverse label separately to every row to attain it. A known joint restriction on allowed labels can lower this maximum. The registered binary completion space permits these rowwise choices.

Write $F=C-E$ for free capital. $W(\lambda)$ is continuous, nondecreasing and strictly increasing if any row disagrees. The rule returns one when $W(1)\le F/2$, including when all forecasts agree, and otherwise solves the unique equality on $[0,1)$. With $F=0$ and any disagreement the only feasible choice is zero. Issue the single $\lambda$ for all rows, hold $W$ and obtain $F_{\mathrm{after}}=F-W\ge F/2$.

## Settlement and the identity

Let $g_j=\sum_{\rm valid}\log(m_y/r_y)$ and define the pessimistic gain of released issue $j$ as $\kappa_j=g_j-\sum_{\rm permanently\ missing} w_i$. This uses original issued probabilities. Since every valid gain is at least $-w_i$, $\kappa_j\ge-W_j$. Settlement removes $W_j$ from $E$. It adds $\kappa_j$ to $C$ for reinvestment or $\min(0,\kappa_j)$ for the no-reinvestment comparison. Either rule weakly increases free capital **at the release**, including when every observed outcome went against the model. A wholly missing panel leaves free capital unchanged. Duplicate settlements would invalidate this accounting.

For released panels $J$, the largest possible total excess loss so far is

$$
U=E-\sum_{j\in J}\kappa_j.
$$

The valid settled labels contribute their fixed losses, the permanently missing settled labels their worst losses, and all as-yet unsettled rows their full price. Each hidden or pending adversarial choice can be made independently while preserving the observed record to this point. Set $D=0$ for reinvestment or $D=\sum_{j\in J}\max(0,\kappa_j)$ for no reinvestment. Then

$$
C=B+\sum_{j\in J}\kappa_j-D,\qquad U=B-(C-E)-D.
$$

Consequently every completion has excess loss at most $B$. Free capital starts at $B$, falls by at most half on an issue and never falls at settlement. In particular after $n$ positively charged issues, $F\ge B\,2^{-n}$. A finite run from $B>0$ retains a strictly positive amount in exact arithmetic. The bound can be approached by a run of adverse panels whose half-cap is always binding. An adverse settlement returns its reservation and simultaneously charges exactly the same loss. If the primary policy has banked sufficiently large gains, $U$ can be negative, meaning even the worst completion retains savings. Terminally pending rows remain covered until their one settlement. A permanently missing terminal row consumes its original $w_i$.

**Intermediate rows.** For a prefix ending after row $k$ of a newly issued panel, use the same sealed $\lambda$ and reserve just the sum of its first $k$ row prices in the prefix identity. The whole-panel feasibility check dominates that partial charge. During a release, resolve the first $k$ rows for the proof, debit or credit their running pessimistic gain $\kappa_{j,k}$ and keep the remaining row reservations intact. With no reinvestment use $\min(0,\kappa_{j,k})$ relative to *pre-panel* capital. Recomputing this temporary amount after each row reproduces the prescribed net-panel settlement. For row gain $a\ge-w$, the increment in this clipped amount is at least $\min(0,a)$, so removing $w$ from the outstanding reservation also preserves nonnegative free capital at every such intermediate step. No within-panel borrowing or forecast revision is needed.

**Feedback and the quantifier.** At any issued prefix the maximum $U$ is sharp conditional on the public ledger at that prefix. Completing permanently missing labels for scoring leaves the original validity flags, probabilities and exposures in place. Later releases can shrink the attainable range for earlier issues. If observed labels or masks in a hypothetical history change, rerun the predictable policy on that history. Its base, proposal, reference and future exposures may all differ. The same induction applies separately on every such branch, even for adversarial outcomes. This does not license combining a high exposure earned on one branch with old settled losses from an incompatible branch. No independence, likelihood model, calibration or probabilistic coverage level enters the proof.

## Failures and limits

- **Ignoring pending reservations.** Set $B=.05$ and repeat one row with $r=.5,p=.9$. With two-issue delay, a rule spending half of raw $C$ can charge .025 on each of the first two issues. Settle the first as a loss of .025. A third charge of .0125 is then accepted while the second issue is outstanding. Three adverse labels give **.0625** excess loss. The registered rule checks $C-E$.
- **Returning a missing reservation for free.** On the same rows with prompt releases, suppose all three labels are permanently missing. Refunding each reservation without its missing debit permits three charges of .025. There is a completion with excess loss **.075**, though no realized valid losses were recorded.
- **Pricing only two common panel outcomes.** Take $r=(.5,.5)$ and $m=(.75,.25)$. All zeros or all ones cost $\log(4/3)=.287682$. The completion $(0,1)$ costs $2\log2=1.386294$. At $B=2\log(4/3)$ the incorrect common-label charge authorizes full exposure even though a mixed completion exceeds the entire budget.
- **Discarding gains at the wrong level.** At $m=.6,r=.5$ on two rows, one success and one failure give net gain $\log1.2+\log.8=-.040822$. No reinvestment debits .040822. Clipping each row individually would debit .223144 and change later decisions. Conversely, a single favorable release in the one-row example above earns .024390. The next feasible weight rises from .030863 to .045640 with reinvestment and stays at .030863 without it.
- **Safety alone does not establish usefulness.** If the reference is the actual Bernoulli law, any divergent issued probability has expected excess $D_{\rm KL}(\mathrm{Bern}(r)\Vert\mathrm{Bern}(m))>0$. The one-row $B=.05$ example uses $\lambda=.030863$ and loses .000305 nat in expectation on the first issue. It satisfies the certificate exactly as a beneficial change would.

## Independent finite check

Three scored panels have two intended rows each and $B=.10$. The fixture sets both ingredients of later issues from the most recently arrived valid/missing observations. It includes equal forecasts, divergent forecasts that fit at full exposure, interior weights, positive settlements and negative settlements. For each clock and reinvestment setting the checker enumerates all $3^6=729$ observable histories and, at each intermediate row, every free binary label assignment on the issued prefix. The terminal completions represent all $4^6=4{,}096$ complete label/mask histories. The direct calculation uses $\log(r_y/m_y)$ from the issued probabilities. It compares its enumerated maximum with the capital identity after **8,748 partial or full issue/settlement updates per setting**. Each setting attained maximum excess .0875 and minimum free capital .0125.

The enumeration is exhaustive on this fixture. Floating-point comparisons use absolute tolerance `2e-12` for the ledger identity and compare both outcome losses with the analytic row price. The proof above uses exact arithmetic. A numerical implementation must account for rounding in the *emitted* mixture probabilities and the charge, especially at extreme reference probabilities. Returning a feasible bisection endpoint controls search error in the computed price. Comparing recomputed binary loss ratios against the emitted forecasts separately checks that the price covers what was actually served.

Run `python3 -B research/growth_coordination_20261120/round_18/theory/check_invariant.py`. The checker uses only the standard library and runs no registered model.
