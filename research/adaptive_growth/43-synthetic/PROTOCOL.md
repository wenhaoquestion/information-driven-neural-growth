# Can the next audit pay for a second read?

[Issue #43](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/43) · Writer `synthetic` · Independent checker `review` · Base `336f8df40f92d8c2ca16779669dc7c3f05b2e1f9`

## Fixed comparison

Change one rule in the immediate-release arm of [#34](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/336f8df40f92d8c2ca16779669dc7c3f05b2e1f9/research/adaptive_growth/28-synthetic/PROTOCOL.md) (protocol SHA-256 `eca8aadbcacc280755e94f8ef2a4ba8f3b2783e18b2172b3abe29b0e8f7833f7`). **Each audit reveals the outcome and only that policy's own reads.** No rival log, imputation as evidence or delayed disclosure of skipped signs.

- One hidden world per deployment, I (copy) or S (swap), known prior 1/2. Keep the uninformative two-tick training log from #34. Two copies and two swaps have identical kernels with independent identically distributed sign noise, so average out the log. No prior estimation.
- Primary T = 64, strength ρ = 3/4, release after each request, second-read charge c = 1/32 and upfront second-port charge F = 1/2. Pair on the same world, starts and flips throughout. Every request draws fresh independent fair signs X and Z. The target Y is X in I or Z in S multiplied by an independent sign with mean ρ.
- Choose the read set from the past **before** seeing either sign. Predict the conditional mean from the selected signs. Observe Y only after predicting. No early feedback. The next choice can use this audit, and the last audit has no service value.
- Minimize expected summed squared error plus c per actual second read and F per installed second port. The first read is common. All chargeable ports are installed before service even if never used. The one-port machine may switch sources freely. Computation, storage, routing and audit delivery are unpriced for all. Report policy search size. No missing requests, exclusions, simulations, tuning, field data or held outcomes.

| Machine | Allowed choices |
|---|---|
| One | Optimize over X or Z, including effects on future learning, at every request. |
| Always | Read both every time. |
| Myopic | Minimize current risk plus read cost over X, Z and both. |
| Plan | Minimize the entire remaining bill over X, Z and both by backward induction. |

Always, Myopic and Plan pay the same F. At an exact tie prefer fewer reads, then X over Z. Prefer One on an installation tie. Also compare Plan to the cheapest of all three rivals, including the option to decline provisioning completely.

## Decision and falsifier

Let p be the current probability of I. With unobserved terms omitted, predict ρ[pX + (1−p)Z]. The maximum current saving from adding the missing sign to the better single is h = ρ² min(p,1−p)². For each action a, let Q(a) include the current error, the read charge and the optimal remaining Plan continuation from that action's own audit. Installation is sunk.

Require a positive-probability state reached **by Plan** with h < c and Q(both) strictly below *each* single Q. Check the current paid penalty against the best immediate single and the later savings against the best declining action with optimal continuation. A tie, cheaper decline or unreachable state fails. Report the first such time, a specific path and its probability, or exclusion on the tested support. Separately report the first decision, expected errors, extra reads, operating and installed bills, and the break-even F against One. A local win need not imply a strict initial win against Myopic or the cheapest control.

## Prespecified checks

1. Repeat the 64-request test at c = 5/32, above the maximum immediate saving. Keep F fixed and report the full nonnegative F dependence from the intercepts. Use shared complete audits as a structural negative control for the local inequality.
2. At T = 2 derive the exact initial strict-witness interval in c ≥ 0 and compare provisioning at every F ≥ 0. Include c = 1/32, 5/32, the immediate tie and any continuation tie. One request is the minimality control. Verify the short case directly by enumerating raw signs and noise.
3. Integrate the finite law. Use exact rational comparisons or directed bounds with an explicit accumulated error guarantee. Resolve exact symmetry analytically. If bounds overlap without a proved tie, increase precision or report inconclusive. Report no rounded tie as exact.
4. After pushing this freeze, compute the rules from the model. Seal a canonical digest of **all** feasible time and posterior states, actions and prediction coefficients for every arm, including counterfactual continuations, before scoring. Bind it to the protocol and policy code. Push the seal. Reproduce it or stop. Score with a separate forward calculation conditional on each world using underlying triples and the policy-specific observation mask. Check mass, posterior calibration, raw losses, Bayes averages and Bellman agreement. No sampled outcomes.

## Background and public arithmetic check

Krale, Simão and Jansen, [Act-Then-Measure](https://arxiv.org/pdf/2303.08271#page=4), §3.1, Eqs. (3)–(7), price a measurement by what it changes in subsequent control under their heuristic. Li and Oliva, [Towards Cost Sensitive Decision Making](https://proceedings.mlr.press/v258/li25h.html), [batch acquisition, Eq. (1)](https://arxiv.org/pdf/2410.03892#page=3), separate feature selection from the subsequent task action. Here the read affects both the current conditional mean and the statistical experiment revealed at audit. The target is a priced separation in this particular law, with a fully optimized one-port rival.

> A fixed hidden world is I or S with equal probability. On a fresh request X and Z are independent fair signs. Y copies X in I or Z in S, then flips independently with probability 1/8. If only X and Y are observed, what are the probabilities of match and mismatch and the two posterior probabilities of I? If both signs and Y are observed, group by X=Z, X!=Z with Y=X, and X!=Z with Y=Z. Give their probabilities and posteriors of I as fractions. Show the arithmetic briefly.
