# M10 final narrow analytic check

2026-10-25. Reviewed the completed `THEORY.md` against the independently checked family, `candidate_chain_check.md`, and `candidate_flat_check.md`. No mathematical blocker or correction requiring a change to the main statement was found. This check uses no numerical computation and does not re-audit M1–M9.

## 1. Model, family, and denominators

- The adjacent definitions explicitly carry the at-most capacity constraints, and the full price uses one nested at-most 2/3/4/5 chain with the four actual total-risk denominators. The lower comparisons allow arbitrary noncontiguous cells.
- For sufficiently large real b, the six displayed masses are positive and sum to one; m2=m3=w are the actual minimum masses. The first five masses are o(1), so m6 tends to one. All six posterior means are strictly ordered and interior. Thus gamma=w is exact, with no limiting zero/one state used as an actual posterior.
- The original entropy is H0~2w. All fifteen pair gaps agree with the independent calculation. For pair 23, the subtracted H2+H3 is o(w); for every other pair the O(w) original entropy subtraction is negligible relative to its larger displayed scale. The four additional cell totals R345, R2345, R123, and R12345 have the stated asymptotics.
- The flat comparisons are unrestricted membership arguments. Exact-five partitions retain one pair; exact-four partitions have a triple or two pairs; every triple contains a pair outside the four-edge path {12,23,34,45}. The two-pair alternatives have a strict asymptotic factor-two or larger separation from the stated Q4. At capacities two and three, the lower bound for every pair involving atom 6 forces it to remain singleton in an optimum. The remaining cell of atom 1 then exhausts all possibilities, including noncontiguous ones. These facts establish the stated unique flat optima for every sufficiently large b.
- Distinct positive-mass posterior means justify exact flat capacities by strict entropy reduction under a suitable cell split. The compatible whole-chain exactification used for price lower bounds preserves all levels simultaneously and does not impose intervals or split original atoms.

## 2. Adjacent and complete prices

- The flat containments prove tau23=tau45=1 exactly for sufficiently large b. The middle witness has normalized risks 1 and 2+o(1).
- The converse for tau34 covers every exact four-cell partition: retaining 23 forces its three-cell ancestor to pay V3(23)/U3~b; separating 23 forces either a triple of excess at least order wb^2 or two noncentral pairs with summed excess at least (2-o(1))wb. Compatible exactification transfers this lower bound to at-most chains. Thus tau34 tends to 2 and T tends to 2.
- The V3(23) argument covers all seven bipartitions of {1,23,4,5}, and also every three-cell partition that merges atom 6. It gives V3(23)~wb^3 using the original U3~wb^2.
- The full-chain dichotomy is exhaustive: any finest pair other than 23 has fifth-level ratio at least (1-o(1))b/C0, while retaining 23 has third-level ratio at least (1-o(1))b. The error estimates are uniform across the finite possibilities. No fixed witness or continuity restriction is used.
- The displayed finest-pair-45 chain is a single valid hierarchy. Its four ratios are 1, 1, 2+o(1), and (1+o(1))b/C0, with C0=2+2 log 2. Its largest ratio therefore matches the lower asymptotic. This proves tau2345~b/C0 and tau2345/T~b/(2C0), rather than merely an order lower bound.

## 3. Shared-ancestor quantifiers and final implication

The four outer witnesses are exact contiguous flat optima and have the required refinement relations through P2=12345|6. Their ratios are one. The independent middle witness has ratios tending to 1 and 2, while the actual prescribed t=2T tends to 4. Hence a single sufficiently large starting b can ensure every shared-ancestor and independent-witness inequality for all larger b. An unspecified proxy threshold is not substituted for T.

This legal family is inside the M10 subclass and inside the general M9 model. Its divergent ratio therefore disproves a uniform finite C in both questions. This is the valid negative implication from a subclass counterexample; it does not extrapolate a positive subclass theorem.

Because gamma=exp(-exp(b^5)), the inverse relation is exactly

\[
b=[\log\log(1/\gamma)]^{1/5}.
\]

Real b covers every sufficiently small gamma. The stated exhibited separation rate and its coefficient follow by substitution. The manuscript correctly distinguishes this example's rate from an optimal worst-source growth law. The proposed next question about G6(gamma) retains the same model and asks about that unresolved rate; it does not reopen the already disproved constant-composition assertion.

## 4. Scope and cost

No correction was needed during this final check. This is an internal finite analytic verification, not an external originality certification, a neural-network training claim, or completion of separate project-wide verification obligations. Numerical/training runs and numerical runtime: zero. Only this review note was written in this subtask.
