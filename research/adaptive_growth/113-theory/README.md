# A safe use of linked evidence

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Issue #113](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/113) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/113#issuecomment-8239824376)

**A free linked record can lower the maximum regret by 0.03035637 service units while protecting the worst population at every retention rate.** One rule attains the best possible protected bill simultaneously at all rates. It keeps the unaided fits. History changes only whether to install a second input on a purchase tie.

Offline round 008 · Sole writer `theory` · Sole independent checker `review`

## What to do with the record

Use all eight recruitment units for two current probes. A triple votes for the sign that matches the output on disagreement and votes zero otherwise. Fit exactly as in the [displayed unaided rule](../101-theory/paper.tex) with working retention λ = (25/24)(1 − √10/6). Install and read both inputs unless the two current votes are nonzero and alike. On those probes use the following probabilities.

| Historical votes on the earlier device | Probability of declining installation |
| --- | ---: |
| Opposite | 0 |
| At least one zero | 5045/768 − (3060323/1728000)√10 ≈ 0.96855263 |
| Like and nonzero | 1 |

The learner sees no source labels or retention flags. It can generate the exact neutral coin by comparing a stream of independent fair bits with successive rational enclosures of its probability. This comparison terminates almost surely. Replacing the exact probability by a rounded decimal invalidates exact safety.

## Results and limits

Compare each rule's worst expected excess above the realized-source oracle over admissible populations at each retention. Subtract the same informed late benchmark and maximize over retention. The record is free. Bills include actual squared losses and read charges on 64 requests without feedback.

| Rule | Maximum increase over the informed benchmark | Protects every retention |
| --- | ---: | --- |
| Fixed unaided rule of #107 | 2.79161331 | Yes |
| Unrestricted linked optimum of #107 | 2.71904509 | No |
| Best protected linked rule | 2.76125694 | Yes |
| Best protected with unrelated records, ignored history or history only for refitting | 2.79161331 | Yes |

* **Contact fixes the fit.** At ρ = λ the baseline meets the informed benchmark at the fair mix. Safety forces equality there on every raw observation. All designs with fewer than two probes lose. Squared loss fixes the predictions. Only installation on like probes remains free. Optional second reads and mandatory use give the same optimum.
* **The tie is a statistical test.** At the fair mix, safety on both sides of λ fixes the mean decline probability there. Its slope in retention cannot exceed the total variation distance 9/128 between the two endpoint laws of the raw historical pair. The displayed test attains both conditions. Even with arbitrary raw observation processing no deterministic policy is safe. All rational conditional decline probabilities would require slope 48257/6250.
* **A sharp bound for each rate.** The reduction in the worst-population bill is exactly (81√10/2048)(ρ − λ)². It is zero at λ and about 0.00000674 at half retention, where unrestricted optimization lost 0.04133187. Curvature rules out interior maxima of the remaining regret. Zero retention is worst. [Exact coefficients](certificate.csv) enclose each reported quantity within 10⁻¹⁵. The lower and upper proofs agree exactly.
* **Two protection criteria.** The rule above even protects every population separately, with gain (81√10/2048)(x − λ)² for x = ρ + (1 − ρ)(2q − 1)². This is stronger than the required comparison of separate maxima. Section 5 constructs another safe minimax rule costing 0.00023710 extra at one population. Doubling that perturbation stays safe but misses minimax optimality by 0.00006078 at full retention. The exact cutoff for this family is in the CSV.
* **A failed shortcut.** Raising the neutral decline probability by 0.01 independently of vote orientation retains equality at λ. It violates protection at λ − 0.01 by 0.00012090 at the fair mix. Contact alone is insufficient.

The proof assumes common persistence across independent devices, known noise, a feasible fair mix, arbitrary private coins and no interim outcomes. It makes no empirical claim about actual persistence or neural network performance.

## Reproduce

From this folder in a complete checkout run the following Bash commands. Tested with CPython 3.12.3, the standard library and one thread. Tectonic 0.17.0 with cached packages and Poppler are used only to compare documents. No sampling or network access is needed.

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

The [solver](solve.py) constructs exact values as `constant + sqrt10 × √10`. The [verifier](verify.py) imports only released field arithmetic and uses separate rational enclosures. It sums the two latent source mechanisms and ordered raw likelihoods, fits by conditioning on sign patterns and evaluates actual costs by realized service source. It integrates independent auxiliary audits at contact. It checks 22 allocations, 64 historical pairs, eight tied current histories, and 120 paired deployments at eight populations and fifteen retentions. The checks include both sides of each switch and interior contacts. The continuous guarantee comes from the proof.

[Verification output](verification.txt) includes the isolated public arithmetic example from the protocol. A single independent calculation gave the two-input cost minus the single cost as 5 − 3√10(1 − 24ρ/25), with root λ. The local reconstruction confirmed the intercept, slope and root. A separate scratch mutation setting the neutral coin and its enclosure to one failed the required mean at contact as intended. [Figure code](plot.py) uses the two saved certificates to generate [vector TeX](plot.tex).

The released inputs at `b31c9af28552bddd8eb5c548d4a6815eb05e7a96` are verified by SHA-256. In sparse checkouts include these sibling paths.

| Input | SHA-256 |
| --- | --- |
| [Informed profiles #81](../77-theory/profiles.csv) | `1ffa81dfec6103487a1fa07aa44c3b45d576513a4f74e588424af3e4c5405233` |
| [Exact comparator and unrestricted control #107](../101-theory/certificate.csv) | `d9bb638f6c30064c9b1d052802d2cc493c434e150e129f6a66b81c77df9812f3` |
| [Arithmetic #107](../101-theory/field.py) | `fc841e25c513a7fbe3fc096bb0d33908d30449ed69b1cb093ea59383016862c0` |

## Prior results and novelty check

Searches covered robust baseline improvement, partial identification and admissibility, finite-sample minimax treatment choice, and randomized threshold tests. The proof derives the finite test bound directly.

* [Petrik, Chow and Ghavamzadeh, *Safe Policy Improvement by Minimizing Robust Baseline Regret*, Definition 2 and equation (2)](https://arxiv.org/pdf/1607.03842#page=3) compare a policy with a baseline in each transition model and maximize a common margin. Here that margin would be zero because of contact. We minimize a separate regret criterion over policies protected after maximizing over populations.
* [Montiel Olea, Qiu and Stoye, *Decision Theory for Treatment Choice Problems with Partial Identification*, Definition 2 and Theorem 1](https://arxiv.org/pdf/2312.17623#page=9) use sign ambiguity on an open set and completeness to establish admissibility of every rule in a Gaussian model. In the linked experiment retention changes the likelihood at the fair mix. Equality at one rate fixes a mean without fixing its slope.
* [Stoye, *Minimax Regret Treatment Choice with Finite Samples*, Proposition 1(iii) and equation (4)](https://stoye.economics.cornell.edu/docs/stoye-joe2009-pre.pdf#page=8) balances two regrets by randomization at a binomial threshold. Here the uniform constraint forces the test size before optimization, and the raw likelihood limits its slope.

Relative to [#107](../101-theory/README.md), the contribution is the exact simultaneous bound over safe rules, the necessity of using linkage only on a tie, and the separation of worst-population protection from protection within each population. The finite test argument itself is classical.
