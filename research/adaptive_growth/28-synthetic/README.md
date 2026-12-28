# When faster feedback makes a second input too expensive

[Issue #28](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/28) · [Frozen protocol](PROTOCOL.md) · [Decision seal](seal.json) · [Full ledger](grid.csv) · [Proof](BOUND.md)

A predictor can pay to read a second signal on every request. At first it cannot tell which signal matters. The second input reduces prediction error while that uncertainty lasts. Once feedback identifies the better source, a fixed selector can use it for the price of one read.

**On the primary law, the permanent input saves 6.5 units if feedback arrives only after all 64 requests. It costs 2.097590 extra units if feedback arrives after each request.** The first favorable batch size is 18. A fixed network that can decline the second read matches or beats permanent access in every prior-average comparison, even when both pay the same initial fee.

These are exact expectations under a constructed process. They refute the proposed extrapolation from an initial improvement to a paid deployment. The comparison leaves open how often such a process occurs in practice.

## What the learner knows

A hidden world remains fixed for one deployment. In I each tick copies two signs. In S it swaps them. Each resulting sign then flips independently with probability $(1-\rho)/2$. The prior probability of I is $\pi$. The primary case has $\rho=3/4$ and $\pi=1/2$.

Training observes both signs every **two** ticks. Let $K$ be independent sign noise on each coordinate and $S$ the swap. They commute, and $S^2$ is the identity, so $(SK)^2=K^2$. The initial distribution is uniform in both worlds. Every coarse path therefore has the same probability in both, however long the log. At one tick a starting pair with opposite signs gives different laws whenever $\rho>0$. An informed single read would choose X in I and Z in S.

Service uses fresh independent uniform pairs $(X,Z)$ and predicts the first sign $Y$ **one** tick later, in the same world. Each arm sees only its chosen current signs. After every batch of $b$ predictions an external audit reveals the complete triples to all arms, even for skipped signs. A final short batch counts in full. The paired unit is the whole deployment, including its hidden world and all random draws.

When the two signs agree, the audit says nothing about the world. On a disagreement, a match to X multiplies the copy-world odds by $(1+\rho)/(1-\rho)$ and a match to Z applies the inverse. At $\rho=1$ one disagreement settles the question. The adaptive selector needs only the running difference between the two vote counts. No policy sees the world.

## How the bill changes

The **One** policy selects the more likely source before seeing either sign, choosing X on a tie. It multiplies the selected sign by $\rho\max(p,1-p)$, where $p$ is the current posterior probability of I. **Add** pays once for permanent access, always reads both, and predicts $\rho[pX+(1-p)Z]$. Both update from the same completed batches. These are the optimal conditional means for their respective read limits.

Expectations below sum squared error over 64 requests. The bill adds 1/2 for installation and 1/32 per extra read. One makes 64 reads and no installation. Add makes 128 reads and one installation, so it pays 2.5 units. Each arm uses $\lfloor63/b\rfloor$ feedback updates for future predictions. Routing, computation and shared logging are free by assumption. Positive savings favor Add.

| Batch b | One error and bill | Add error | Add bill | One minus Add bill | Break-even installation fee |
|---:|---:|---:|---:|---:|---:|
| 1 | 29.597586 | 29.195175 | 31.695175 | −2.097590 | −1.597590 |
| 17 | 35.280966 | 32.871270 | 35.371270 | −0.090304 | 0.409696 |
| 18 | 35.686996 | 33.139518 | 35.639518 | +0.047478 | 0.547478 |
| 64 | 55.000000 | 46.000000 | 48.500000 | +6.500000 | 7.000000 |

The extra input's initial expected reduction is $\rho^2/4=9/64$ per request. Extrapolating gives 9 units before costs. With immediate feedback the actual gross saving is just 0.402410, below the installation fee alone. A negative break-even fee means that even free installation would leave the extra reads too expensive.

**The cost threshold depends on signal strength.** At a balanced prior, the table covers all 64 integer batch lengths for each strength. Each crossing reports the two adjacent net savings. No One versus Add tie occurred.

| Signal ρ | Keep One | Buy Add over One | Last loss | First gain |
|---:|---:|---:|---:|---:|
| 0 | 1–64 | none | −2.500000 | — |
| 1/2 | 1–39 | 40–64 | −0.045807 | +0.014773 |
| 3/4 | 1–17 | 18–64 | −0.090304 | +0.047478 |
| 1 | 1–9 | 10–64 | −0.245597 | +0.002444 |

The [sharp bound](BOUND.md) also covers untested signal strengths. For immediate feedback the maximum gross saving over any finite deployment is strictly below 1/2. For 64 requests no strength can cover 2.5 units at any batch size below 10. The noiseless law attains the bound, including when the last batch is short.

## A fixed rival can decline an extra read

**Skip** has two ports already available. It uses both only when $\rho^2\min(p,1-p)^2>1/32$. That expression is the expected squared prediction component discarded by One. The current read never changes the future audit, so the cheaper choice in each state is also optimal over the deployment. Skip makes no new installation. The last column charges it 1/2 for its initial capacity to remove the sunk-cost advantage.

| Primary batch | Expected total reads | Skip error | Skip bill | Skip bill with fee |
|---:|---:|---:|---:|---:|
| 1 | 66.666664 | 29.222586 | 29.305919 | 29.805919 |
| 17 | 81.114462 | 32.874245 | 33.409072 | 33.909072 |
| 18 | 82.097335 | 33.142059 | 33.707600 | 34.207600 |
| 64 | 128.000000 | 46.000000 | 48.000000 | 48.500000 |

On the 256 balanced-prior comparisons, Skip with the fee beats Add in 253 and ties it in three, precisely $b=64$ at positive strengths. With immediate feedback One is cheaper than paying to provision even Skip on the primary law. At $b=18$ Skip with the fee beats both. Any case for adding physical capacity depends on the available hardware, especially whether unused reads can actually be suppressed.

## Which decision is identifiable?

Knowing the prior suffices to price the actions, even though the coarse log cannot identify the world. The prior average can mask opposite conditional outcomes. These figures keep the balanced-prior policies fixed, including One's tie rule.

| Primary batch | World | One bill | Add bill | One minus Add |
|---:|---|---:|---:|---:|
| 1 | I | 28.847587 | 31.695175 | −2.847589 |
| 1 | S | 30.347585 | 31.695175 | −1.347590 |
| 64 | I | 37 | 48.5 | −11.5 |
| 64 | S | 73 | 48.5 | +24.5 |

If **the prior itself is unknown**, identical coarse logs permit opposite optimal purchases between One and Add. Consider two populations, each using the same transition kernels with $\rho=3/4$, $b=64$. Each population's best coefficients use its own prior. With no feedback before the last prediction, the expected net saving is $36\min(\pi,1-\pi)^2-5/2$. It equals **+41/16** for $\pi=5/8$ and **−31/16** for $\pi=7/8$. Both prefer X as a single read. Every mixture of the two worlds induces the same coarse path law. Any decision based on that log alone therefore has the same purchase probability under both populations and cannot always take the strictly better action. This witness does not rely on a tie or finite sampling error.

## What was checked

The [protocol](PROTOCOL.md) was committed at `4642eec7` and the [policy](policy.py) and digest at `d3e943a5` before scoring. The seal covers 510 summaries, each with explicit read sets and coefficients for all arms. A zero coefficient still incurs a read when its key is present. The table includes every vote difference from −63 to 63 at each registered strength and the two additional initial priors. Repeated histories and clocks share identical actions at identical summaries.

[score.py](score.py) verifies that seal, checks both squared transition matrices and sums all eight possible request triples in each world at each reachable state. It propagates exact vote-count probabilities and prices each batch at its most recent release. [check.py](check.py) independently counts placements of disagreements and X votes with binomial coefficients, recovers the posterior from both masses and verifies all 256 balanced-prior means. It also exhausts raw three-request histories for 24 settings, checks the two extra priors, verifies ties and compares the finite ceiling with 2,080 deterministic sums. All decisions use rational arithmetic. Only display values are rounded.

[grid.csv](grid.csv) contains I, S and prior-average rows for each of 258 settings. Use the `mean` rows for decisions. The `result` field compares One and Add at the specified fee. Conditional rows are diagnostics. Both Skip variants have the same error and read count. Separate bill columns show the two fee conventions. The exact finite law needs no sampling intervals or tuning data.

From the repository root, with CPython 3.12.3 and its standard library, run

```bash
set -euo pipefail
D=research/adaptive_growth/28-synthetic
python3 -B "$D/policy.py" | cmp - "$D/seal.json"
python3 -B "$D/score.py" | cmp - "$D/grid.csv"
python3 -B "$D/check.py"
```

## Relation to published work

[Das and Kempe, Definition 3.1 and Theorem 3.2](https://icml.cc/2011/papers/542_icmlpaper.pdf#page=4) analyze forward regression at a fixed feature budget. This stress test concerns the extra cost of continuing to read the added variable while the value of each source changes with feedback. [Trapeznikov et al., §2.1](https://proceedings.mlr.press/v25/trapeznikov12/trapeznikov12.pdf#page=6) price optional measurements in classification. Here a fixed read policy can adapt to the information already released without seeing either current sign.

[Zhao et al., Theorem 5](https://www.jmlr.org/papers/volume26/23-1188/23-1188.pdf#page=18) bound interval dynamic regret with one projection per round, bounded domain and gradients, and nonnegative smooth losses. Quadratic loss on bounded predictions shares those regularity features. Their algorithm uses timely loss and gradient feedback over a convex set. Our one-read constraint is a discrete choice before seeing the current input, and audit feedback can be delayed. Their projection count does not price our observations.

The [source notes](PROTOCOL.md#public-starting-points) place nonunique transition roots and observational aliasing in prior work. The result here ties a paid input decision to the release schedule in this specific process. It assumes known reliability, independent restarts, one static world and a complete common audit. With selective logging or a moving world, current actions could affect future information and the ceiling would need a new argument.

## Independent arithmetic check of the clock

One isolated DSH `gpt-6.2-sol` calculation at `xhigh` used only the public tick rule at $\rho=3/4$ from the [frozen protocol](PROTOCOL.md). The question asked for one and two ticks starting from $(+1,-1)$ and equality of the full two-tick matrices. It covered no deployment scores. One dispatch completed within the 600-second limit, exit 0. A monetary cost was unavailable.

In column order $(++,+-,-+,--)$, the one-tick rows are $(7,49,1,7)/64$ in I and $(7,1,49,7)/64$ in S. Both two-tick rows are $(175,625,49,175)/1024$. Independent local enumeration of all flip sequences agreed with all 16 probabilities. Each original sign changes with probability $2(1/8)(7/8)=7/32$ after two ticks. [The local check](check.py) verifies the rows by matrix multiplication and checks all starting states without an external call.
