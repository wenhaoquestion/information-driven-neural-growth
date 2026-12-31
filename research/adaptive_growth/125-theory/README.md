# When is a paid record worth the risk?

[Paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #125](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/125) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/125#issuecomment-8241555924)

**The optimal reduction in maximum regret is exactly linear near zero, with slope 3.12421631 (rounded).** A record costs 0.01 only when bought. At an allowance of 0.001, the best rule buys on about 8.04% of episodes and removes about 0.00312422 service units of maximum regret. The published mixture buys on 10% and removes about 0.00203564.

Offline round 009 · Writer `theory` · Independent checker `review`

## Decision and controls

Take the expectation over purchase and service before maximizing over populations at each retention rate. Allow that worst expected bill to exceed the displayed unaided bill by at most ε at every rate. Compare maximum regret against the same informed late benchmark. The original unaided maximum is 2.79161331. No policy can buy at ε = 0 because the unaided rule already meets the informed benchmark at its working retention λ.

| Change permitted | Leading reduction per unit ε | Status |
| --- | ---: | --- |
| Optimize take-up of the published #117 rule versus #107 unaided | 2.03563742 | Exact slope |
| Change installation decisions, keep fits at λ | 2.12465840 | Exact slope |
| Refit only when buying, keep both installation rules and the unpaid branch | ≥ 2.68550261 | Constructive lower bound |
| Refit both branches, keep both installation rules | 3.12421631 | Exact slope |
| Full class including all pre-data lotteries | 3.12421631 | Exact slope and full curve |

All displayed slopes are rounded. The [certificate](certificate.csv) encloses the unrestricted coefficient between **3.12421630773937 and 3.12421630773938**. Upper and lower proofs agree. The paid-only control shows a strict gain without changes to any installation probability. Its own optimum is not claimed. Holding both installation rules fixed and adjusting both fits costs only second order in ε, although these fixed decisions cannot attain the exact full optimum at small positive ε.

## Implementing the full policy

Use two probes of the current device. Both branches use the same eight recruitment units and the same service tariff over 64 requests. On disagreement between signs, vote for the sign matching the output. Vote zero on agreement. Keep the [unaided policy](../101-theory/paper.tex) when declining the record. It observes no history.

1. Up to the first allowance threshold M∗ ≈ 0.01243632, buy with probability ε/M∗. Use v = v∗ ≈ 0.06056370 on purchase. Above M∗ always buy. Increase v by solving equation (5) for the allowance until v reaches U ≈ 0.24994613. At allowance 0.05133187 (rounded) the gain reaches its plateau, 0.06256822.
2. On the paid branch take the product of the historical votes. Use equation (3) to fit on the current probe evidence. Initially the working retentions for negative, zero and positive products are about 0.44553316, 0.49266013 and 0.51933503.
3. Install and read both inputs except on two like nonzero current votes. There, install on a negative historical product, decline on a positive one, and decline with probability z(v) on zero. Section 4 specifies this probability exactly. Initially it is about 0.97591593. Use the exact formulas for tight constraints.

**Why three rates suffice.** Endpoint bills constrain the improvement. The bill at half retention limits the allowance. A prior on those three rates preserves λ as its mean, which makes the unaided rule optimal on the unpaid branch. Conditional on buying, the prior value of the information is linear plus quadratic in prior variance. Its equality with the fee identifies the first policy. Matching the two endpoint improvements puts the highest surcharge at half retention. Monotonicity in the population term and convexity of regret certify the continuum, including both sides of λ.

**Ties and failures.** There is a prior tie between buying and declining at v∗. The hard constraints pin the optimal take-up. All 22 allocations tie at zero retention in the informed fair problem. Two probes are uniquely optimal under the bound's conditional means. Optional and mandatory late use tie. Unrelated records give zero gain. Slightly overbuying at a binding budget violates protection at half retention. A guarantee on each realized purchase would exclude this strategy for ε below the fee.

## Reproduction and audit

Run in Bash from this directory with the released siblings below. CPython 3.12.3, standard library, one thread, assertions enabled. The document comparison uses Tectonic 0.17.0 with cached packages and Poppler. No network, random seed or held input is required.

```bash
set -eu
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B solve.py > "$out/certificate.csv"
cmp certificate.csv "$out/certificate.csv"
python3.12 -B verify.py > "$out/verification.txt"
cmp verification.txt "$out/verification.txt"
python3.12 -B plot.py > "$out/plot.tex"
cmp plot.tex "$out/plot.tex"
cp paper.tex "$out/"
(cd "$out" && tectonic --untrusted --only-cached --keep-logs paper.tex)
pdftotext -layout paper.pdf "$out/original.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/original.txt" "$out/rebuilt.txt"
pdfinfo -url paper.pdf > "$out/links"
pdfinfo -url "$out/paper.pdf" > "$out/rebuilt-links"
cmp "$out/links" "$out/rebuilt-links"
```

[solve.py](solve.py) uses exact arithmetic in the quadratic field generated by √10. It isolates the positive root at width 10⁻²⁴ and checks the neutral probabilities throughout the interval using a quadratic Bernstein expansion. [verify.py](verify.py) imports no solver functions. It uses released raw sign primitives and solves the three-state problem by summing ordered record probabilities, reoptimizing conditional actions, then equalizing endpoint costs. It recovers upper and lower slopes within 10⁻²⁰, checks all 25 intervals and compares 22 designs, 64 historical pairs, eight population settings and eleven retentions. The [verification report](verification.txt) includes four allowances, three take-up probabilities in the refitting control and the separate minimum for refitting only when buying. The [figure code](plot.py) draws [vector TeX](plot.tex) using saved enclosures.

The first refitting check estimated a slope using a zero working fit. At zero, the released tie helper chooses X even on a negative probe orientation. This changed the single-input rule and failed the constant-penalty check. The final verifier uses working values 1 and 1/2 and checks the same slope with 1/4. No policy, protocol or result changed. One isolated check of the public like-vote example gave 41/256, 173/328 and 9/328. Local enumeration reproduced all three fractions.

Inputs at `87e24aac527287f7ee4707f750c0465cb282feca` remain unchanged. All are checked by SHA-256.

| Released input | SHA-256 |
| --- | --- |
| [#81 informed profiles](../77-theory/profiles.csv) | `1ffa81dfec6103487a1fa07aa44c3b45d576513a4f74e588424af3e4c5405233` |
| [#107 field arithmetic](../101-theory/field.py) | `fc841e25c513a7fbe3fc096bb0d33908d30449ed69b1cb093ea59383016862c0` |
| [#107 unaided and unrestricted rules](../101-theory/certificate.csv) | `d9bb638f6c30064c9b1d052802d2cc493c434e150e129f6a66b81c77df9812f3` |
| [#117 raw sign primitives](../113-theory/verify.py) | `467b3311ab36aa5b12c407d7dc80d45cbb359fca30d568c0de26cf40421822ea` |
| [#117 protected rule](../113-theory/certificate.csv) | `5fdbb6108a4f26a53ee5cb7dbd8359f1d9d92b693282bf63f4cb0a37e03001d6` |

## Literature and scope

Searches covered constrained risk, adaptation regret, minimax experiment choice, and information as expected risk reduction. Section 8 compares the primary results inspected.

* [Duchi and Ruan, Theorem 1 and §5.1](https://proceedings.mlr.press/v130/duchi21a/duchi21a.pdf#page=2) transfer a risk constraint between two distributions. Our bound combines the baseline constraint at an interior state and regret constraints at two other states, allowing the observation law to depend on purchase.
* [Armstrong, Kline and Sun, equation (3) and Theorem 4.1](https://arxiv.org/pdf/2305.14265#page=10) study proportional adaptation regret in estimation. The criterion here is additive and constrains a second, fixed comparator.
* [Duchi, Khosravi and Ruan, equation (3)](https://arxiv.org/pdf/1603.00126#page=4) give the established prior-to-posterior uncertainty reduction. The contribution here is a matching constrained policy, an exact three-rate bound, and the separation of refitting from changes to installation probabilities.

The proof depends on the common persistence law across independent devices, known noise, a feasible fair mix, no feedback, and a fee in the checked regime. Other fees or constraints imposed after a purchase require a new analysis. These are population calculations and proofs, with no claim of measured network performance.
