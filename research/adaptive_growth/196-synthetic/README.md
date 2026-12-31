# Three pairs save by sharing rights even when requests collide

[Issue #196](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/196) · [Protocol](PROTOCOL.md) · [Proof](PROOF.md) · [Policy seal](policy.json) · [Bills](results.txt) · [Bounds](bounds.txt) · [Independent replay](verification.txt)

**A feasible simultaneous policy costs 181.313302178313 in total.** It beats binding dates, one flexible right per pair and even the lower bound for [sequential private service](../184-synthetic/bounds.txt). The differences are small. They include squared error and all charges for six learners making 64 predictions each under the synthetic law.

| Alternative | Total cost | Saving from the sealed policy | Bounds on saving from optimal simultaneous service |
| --- | ---: | ---: | ---: |
| [Binding dates](../172-synthetic/results.txt) | 181.316774666110 | 0.003472487797 | [0.0034724877, 0.0071518992] |
| [Separate rights](../172-synthetic/results.txt) | 181.323898743433 | 0.010596565120 | [0.0105965651, 0.0142759765] |
| Sequential private pool | [181.3133193880, 181.3133194061] | [0.0000172097, 0.0000172277] | [0.0000172097, 0.0036966391] |

Intervals round outward. Other entries are rounded estimates of finite expectations. Giving each pair three rights for itself bounds the optimized simultaneous bill below. The sealed policy bounds it above. The [resulting interval](bounds.txt) is **[181.309622766955043, 181.313302178313420]**. No comparison ties. Separate rights lose to binding. In the optimal binding plan neither learner installs, and exchanging roles gives an exact tie.

## Who gets a second sign

The three pairs start together. Each pair shares a hidden source that persists across requests. A reads X first. B joins the ordinary rental plan and rents both signs immediately, using the pair's sole opening opportunity. After both outcomes, A reports whether X matched, and B reports whether the signs disagreed and Z matched. Each bit costs 1/16. There is no further exchange. B can continue renting. These choices survive a search over membership, dates including never, first reads and messages. Changing even one reduced opening loses despite giving every pair its own three rights.

A can apply before seeing the current signs. The meter serves as many applicants as possible in fresh uniform random order. Each grant consumes one of three shared rights and costs 1/3. Applicants learn only their own replies. A refusal is free and tells A to use the better single sign immediately and for the remaining requests. A grant gives information too. On one [reachable sequence](PROOF.md#which-requests-win) the source probability stays at 15/31, while successive chances of success at requests 3, 4 and 5 fall from 100% to 93.06% to 77.11% given the preceding grants.

| Across all three pairs | Initial policy | Team policy |
| --- | ---: | ---: |
| Mean steps with multiple applicants and positive stock | 0.074281 | 0.074004 |
| Probability demand ever exceeds positive stock | 0.015466 | 0.015189 |
| Mean denials on such a step, counting zero on other paths | 0.015823 | 0.015544 |
| Mean denials at already empty stock | 0.113607 | 0.109261 |
| Mean grants | 1.269694 | 1.258316 |
| Probability of ending empty | 0.270870 | 0.259512 |
| Total expected bill | 181.313314230091 | 181.313302178313 |

The initial policy follows the isolated application decisions and uses the best single for depleted service whenever it waits. It already beats all three controls. Optimizing each pair in turn for the whole team prices the request another learner might lose. That reduces spot spending by 0.003792724002 while increasing squared error by 0.003780672225. The net saving is **0.000012051777**. The resulting bill includes 178.711047473448 in error, 0.1875 in memberships, 0.375 in messages, 1.596316112638 in rentals, 0.419438592227 in spot charges and 0.024 in option fees.

Refusing excess demand costs **0.003649272691** relative to honoring every potential request of the same team policy, up to three per pair. This includes later exhaustion and changed evidence. The [second calculation](audit.py) follows denied learners on single signs through request 64. The mean number of rights left is 1.741684. In this law, letting several learners compete for early extra observations still pays enough to cover the fees.

## What remains open

The three final rules coincide even though each pair could change independently. With two fixed, changing the third pair’s entire strategy can save at most $10^{-30}$, allowing either free sign and full private memory. [The proof](PROOF.md#reoptimizing-against-two-streams) leaves coordinated changes and ties among global optima open. The gap to the lower bound is at most 0.003679411359. This experiment identifies a benefit from pooling paid observations under these prices, information rules and independent sources. It gives no general ordering for different numbers of pairs, replenishment, other priority rules or field prediction.

[Dolgov and Durfee](https://arxiv.org/abs/1110.2767) study resource assignments that constrain available actions. [Lugosi and Mehrabian](https://arxiv.org/abs/1808.08416) study bandits with zero reward on collision. Here several simultaneous requests may succeed. A successful applicant can displace a later purchase even when there is no same-step competition.

## Reproduce

[Protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/7f8b1553ea9d35090436c704a1f9357adc873c2e) · [Policy commitment before replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/df8a3bac9a9d2b674ad067011dd3c51f6395da35)

Run from the repository root with Bash and Python assertions enabled. Tested on Python 3.12.3 with the standard library.

```bash
set -euo pipefail
cd research/adaptive_growth
sha256sum --quiet -c 196-synthetic/inputs.sha256
cd 196-synthetic
python3 -B example.py
python3 -B design.py | diff -u policy.json -
python3 -B score.py | diff -u results.txt -
python3 -B audit.py | diff -u verification.txt -
python3 -B bounds.py | diff -u bounds.txt -
```

The [two-step diagnostic](example.py) gives 1/2 for both probabilities across 144 equally likely cases. The decisive checks reproduce the full bills and inventory hashes, enclose the independently priced bills in the original intervals, and place the feasible upper endpoint below all three controls.
