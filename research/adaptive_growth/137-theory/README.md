# When do two probes justify buying a record?

[Paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #137](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/137) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/137#issuecomment-8243310400)

Offline round 010 · Writer `theory` · Independent checker `review`

**Buy only after two like nonzero votes.** The optimal reduction in maximum regret per unit of small protection allowance rises from 3.12421631 for [advance purchase](../125-theory/README.md) to **15.39330938**. The probes reveal nothing about retention. They show when new evidence about retention can change the installation decision.

Theorem 1 gives exact linearity from zero through ε ≈ 0.002012757. At ε = 0.001 the optimal rule buys on 49.68% of eligible pairs or 9.70% of episodes, removing about 0.01539331 service units of maximum regret. The [certificate](certificate.csv) encloses the slope between 15.39330937793044 and 15.39330937793045. The proof has no gap.

## Decision

Use the two current probes, which share a calibration source. Buy at most one linked calibration and service pair from another device. Charge 0.01 only when bought. Average over probes, policy coins, purchase, records and all 64 requests before maximizing over populations at each retention. Require that worst bill to stay within ε of the separately maximized [unaided bill](../101-theory/certificate.csv) at **every** retention. Measure regret against the same [informed late value](../77-theory/README.md). The unaided maximum regret is about 2.79161331.

1. Vote for the input matching the output when the signs disagree. Otherwise vote zero. With two like nonzero votes, buy with probability ε/(P M∗) in the proved interval. Here P = 25/128 and M∗ ≈ 0.010305316. Use the exact Section 5 formulas for tight constraints.
2. If declining, use the entire #107 policy with working retention λ ≈ 0.49266013. Install both except on two like votes, where the probability of using only the favored input is about 0.886055.
3. If buying, take the product of the historical votes. Fit at working retention approximately 0.48083534, λ or 0.49935322 for negative, zero or positive product respectively. Install both on a negative product. Use the favored single on a positive product, or with probability about 0.96967525 on zero. Read both whenever installed. Sections 2–3 give the prediction coefficients and service charges. No true source or rate enters the rule.

## Controls and limitations

| Freedom after the probes | Purchase pattern | Right slope |
| --- | --- | ---: |
| Optimize selection and installation with frozen fits | Two like votes | 14.95399156 |
| Refit both branches with #107 and #117 installation rules fixed | Two like votes | 15.39330938 |
| Refit both branches with #107 installation on both | One nonzero vote | 1.32735912 |
| Optimize all choices | Two like votes | 15.39330938 |

All comparisons allow selection by the raw ordered pair. Slopes are rounded. The two published installation rules preserve the leading slope but have a strict loss at positive small allowances. Keeping the same installation rule on both branches removes the return from switching. One nonzero vote then offers greater value from refitting. Both refitting controls fix the single choice and read both installed inputs. Optional and mandatory reads give the same unrestricted optimum.

At zero allowance, the fee and contact with the informed benchmark forbid all purchases. At the optimal prior the like-vote pair is indifferent to buying. The protection and regret constraints pin the total purchase probability at the fair mix, even to first order for near optimizers. Section 6 does not require a unique allocation within the eight like-vote histories. Increasing the conditional probability even slightly at a binding budget fails at retention 1/2. Extending the neutral coin formula to the maximum prior variance gives 1.00318, outside the unit interval. The remaining positive-budget frontier is open here.

## Reproduction

Run from this directory with CPython 3.12.3, assertions enabled and the standard library on one thread. The paper comparison uses cached Tectonic 0.17.0 and Poppler. The numerical checks need no TeX, network, seed or outcome panel.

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

The [manifest](SHA256SUMS) covers all other local files. The only executable dependencies from the released studies at `9d402dc4744f70216e13f68ecab038116e1a69e5` are [field arithmetic](../101-theory/field.py) and [raw likelihood and loss primitives](../113-theory/verify.py). The verifier checks their digests, the [informed profiles](../77-theory/profiles.csv) and the [unaided](../101-theory/certificate.csv), [protected](../113-theory/certificate.csv) and [advance](../125-theory/certificate.csv) certificates. The cached build uses standard roman text in the theorem after an initial attempt requested an unavailable small italic font.

## Mathematical and novelty audit

- [Solver](solve.py) checks polynomial identities and isolates two roots to 24 decimal places using exact signs. The three-rate prior bounds each paid raw history and covers all competitors. At the first root, only the strongest pattern breaks even. The explicit conditional rule centers the surcharge at one half and equalizes the endpoint gains. Monotonicity in the population term and convexity of regret cover the continuum.
- [Reconstruction](verify.py) imports no solver. It conditions on 64 raw records, checks all 64 probe pairs, recovers the advance root bracket and checks all 26 intervals. It exercises 13 rates, eight populations, five allowances each for full and frozen fits, and four take-up levels per refit control. The rational witnesses use their own exact budgets. See [output](verification.txt) and the [computed figure](plot.py).
- [Bilgic and Getoor, §2, p. 74](https://arxiv.org/pdf/1401.3881#page=6) already price one acquisition conditional on a path. [Adusumilli, Theorem 1 and §3.1](https://arxiv.org/pdf/2210.15841#page=11) pairs indifference priors with costly sequential stopping. [Xu, Zariphopoulou and Zhang, §2.3](https://arxiv.org/pdf/2401.00569#page=13) compare learning with immediate product selection. Section 10 contrasts these results with the shared allowance and the change of preferred evidence when structural actions are fixed.
- This is a finite decision model with a specified tariff and common law across devices. It offers no prospective or trained-network performance estimate.
