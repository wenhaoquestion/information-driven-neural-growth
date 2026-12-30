# Verification notes

The initial two-request formula check failed at c = 801/51200. In Python, `max(0, 9/1024 - c) / 2` with a rational second argument returns floating zero above the cutoff. Adding this term converted the exact comparison to binary floating point. To reproduce the type mismatch in isolation, evaluate `Fraction(141953, 102400) == Fraction(141953, 102400) + 0/2` after importing Fraction. The right side rounds and equality fails. Both positive parts in the check now use Fraction(0). All 14 endpoint, interior and named-price checks pass. This affected only the author's comparison formula. The protocol, policy, seal and raw enumeration were unchanged.

The initial long-run print check compared the text for the two endpoints around exactly zero. The lower endpoint displayed a minus sign, so the string assertion stopped at One's zero second reads. In Python 3.12, compare `format(-4e-40, ".12f")` and `format(4e-40, ".12f")`. The `z.12f` format normalizes rounded negative zero. The check still requires both perturbed endpoints to print identically. No action, error or cost calculation changed.

## What is already known?

- Rahbar, Ye, Chen and Chehreghani, [Efficient Online Decision Tree Learning with Active Feature Acquisition](https://ijcai.org/proceedings/2023/0463.pdf#page=3), §4.1 and Algorithm 2, already update the posterior using the queried features and subsequent label. They sample a model and plan sequential feature queries using a surrogate objective. Here the learner commits to the whole read set before seeing current signs and minimizes the exact finite-horizon bill.
- Krale, Simão and Jansen, [Act-Then-Measure](https://arxiv.org/pdf/2303.08271#page=4), §3.1, Eqs. (3)–(7), compare a measurement charge with its benefit to later decisions under their heuristic. Here the feature also improves the present prediction, and even buying both signs leaves the hidden world uncertain.
- Li and Oliva, [Towards Cost Sensitive Decision Making](https://proceedings.mlr.press/v258/li25h.html), [batch acquisition, Eq. (1)](https://arxiv.org/pdf/2410.03892#page=3), distinguish simultaneous acquisition and a subsequent task decision. Our prediction is that second decision, followed by an outcome audit.

These papers establish the broader setting. The contribution here is the exact two-request interval, the price of provisioning and the checked comparison against optimized single reads under the [released copy-or-swap law](../28-synthetic/PROTOCOL.md). No general novelty claim about the value of information is needed.

## Arithmetic cross-check

A separate calculation of the [public one-step question](PROTOCOL.md#background-and-public-arithmetic-check) gave probabilities 11/16 and 5/16 with posterior probabilities 7/11 and 1/5 for the single read. For both signs the probabilities were 1/2, 1/4 and 1/4 with posteriors 1/2, 7/8 and 1/8. Local enumeration of 2 worlds × 4 initial pairs × 8 equally weighted noise outcomes reproduced every entry. This checks only the likelihoods. The two-request derivation and the 64-request replay are separate author checks.
