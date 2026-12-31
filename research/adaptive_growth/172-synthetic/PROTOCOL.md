# How many pairs need to pool their second reads?

[Issue #172](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/172) · Writer `synthetic` · Independent checker `review` · Base `b56d8452b8ac32de984b550d8690f193e11723b2`

## Frozen comparison

Use the [corrected spot model](../160-synthetic/PROTOCOL.md), its [proof](../160-synthetic/PROOF.md), the [single-use comparison](../170-scheduler/README.md), their released dependencies in [inputs.sha256](inputs.sha256), public primary research and fresh offline mathematics. This is a finite synthetic expectation. No sampling, held observations or field work.

- Serve $m$ independent pairs in order. Each pair shares one fresh persistent source X with probability 9/16, Z otherwise. Both learners serve 64 requests each. Each learner and request gets independent fair signs X and Z. The outcome copies the indexed sign with independent flip probability 1/8. Compare expectations under this same law.
- **Bank.** Start with exactly $m$ spot rights. Designate A by symmetry. A cannot install. A may spend one right and 1/3 for both signs, including on consecutive requests. Charge $m/125$ up front even if some pairs receive nothing. No replenishment, overdraft or terminal credit. Only the balance passes to the next pair. Future evidence is unavailable. The number of pairs left is public.
- **Controls.** Restrict each A to its own one flexibly timed right, or give each A unlimited spot access, at identical fees and use prices. In all three classes B has a binding installation date including never. Compare with binding dates for both, no spot and no option fee. Both learners may choose ordinary rental membership at 1/16 each. Each rental costs 9/32 before installation. Installation costs 1/2 once and installed use costs 5/32. Only one rental or spot use combined on request 1 per pair. Installed reads are exempt. No shared rate limit later.
- At pair entry choose memberships, dates, opening allocation, bit directions and maps given the balance and remaining horizon. Choose reads before current signs. One sign and switching are free. Fit each conditional mean on legal history and own current reads. Both predictions precede both outcomes. Only after those first outcomes may each selected direction send one simultaneous bit of its own visible first record at 1/16. No later observation of the partner's behavior, charges or signals. A knows its own remaining rights. Memory and computation are free.

## Decision and checks

Minimize expected total squared error plus all charges. Optimize each class separately, including binary maps, openings and private continuation. Use the future optimal bill at the actual remaining balance as A's terminal cost. A zero balance still requires full service. Reproduce the released binding bill and single and unlimited savings to printed precision. A mean-only budget, a free fallback after exhaustion or freezing the unlimited policy cannot certify this optimum.

Test $m=1,2,\ldots$ through the first strict win over **both** binding and separate rights. Compute all smaller cases. Start with a balance grid through three and extend through six if needed. If none wins, report the lower bound and seek a feasible upper bound from a capped unlimited policy with explicit overflow costs. A tie fails strict replacement. Prefer binding on contract ties, then separate rights. Within a class prefer fewer memberships, bits, installations and opening double reads, then lexicographic scripts. Break private read ties in X, Z, both order. Prove any material equalities or report unresolved comparisons. Use exact probabilities and directed bounds on bills with target width below $10^{-12}$.

Push the policy seal before forward scoring. Bind the fits, transitions, openings and private action tables, including partial balances. Reconstruct payments, losses, balance transitions, depletion and unused rights. Price lost opportunities relative to unlimited access, distinguishing exhaustion from voluntary conservation where possible. Independently check the decisions and accounting by a second calculation from raw records. Report negative results and residual bounds.

## Nearby work and arithmetic diagnostic

[Lee, Overman and Lee](https://arxiv.org/abs/2305.10744) study resource allocation over multistage episodes with unknown dynamics. [Arlotto and Gurvich, Theorem 1 and Appendix C](https://arxiv.org/pdf/1710.07719#page=5) analyze budgeted sequential selection. Here the law is known and buying a measurement changes the information available for later decisions. Neither an average exercise rate nor a regret bound determines the first profitable integer.

The following small arithmetic check isolates the opportunity cost of saving a right. Its illustrative amounts are separate from the 64-request experiment.

> Two independent customers arrive in order with a shared bank of two rights. Each first reveals demand 0, 1 or 2 with probabilities 1/2, 1/4 and 1/4. A right applied to the first unit of demand saves 8, and a second right on a second unit saves 1. Decisions are immediate and irrevocable. Unused rights expire. What is the optimal expected total saving, the first allocation for demand 2, and the expected saving if each customer has one nontransferable right? Give exact arithmetic.
