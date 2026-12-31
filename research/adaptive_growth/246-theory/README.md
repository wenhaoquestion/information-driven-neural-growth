# When three audits distinguish and four guide installation

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Issue #246](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/246) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/246#issuecomment-8262325253) · Offline round 019 · Writer `theory` · Independent checker `review`

**Three replies rule out an exact match between two individual laws. Four are needed to guarantee a better decision with free disclosure. At 0.01 for the record and 0.01 per reply, every advance lottery ties or loses to the best nonbuyer.**

The same historical vote pair and warning persist across replies. Each reply independently flips true change status conditional on the clean pair, delivered pair and warning. One unknown error probability per tuple lies in [0, 1/4] and averages 1/10 separately on each status. Nature fixes this law before the current probes and purchase coins. The learner commits to a count before seeing the votes. It pays for installation, second reads and 64 service losses. At each retention protect the worst expected bill relative to the original unaided bill. The objective is maximum regret versus the same informed late benchmark.

## Evidence and decision

| Replies | Fair endpoints at retention zero and one | Free disclosure at positive allowance |
| --- | --- | --- |
| 0–2 | One pair of admissible laws agrees on every observation | Tie |
| 3 | Every individual pair differs by at least 1/3200 in total variation. Two mixtures still match | Tie |
| 4 or more | A common score separates even the mixtures | Strict gain |

At three replies the cubic distinguishing statistic uses the two candidate laws. A learner that knows neither cannot use it directly. The exact mixture witness rules out every strategy with at most three replies. Each component independently satisfies all constraints. The mixture is used to average risks in a lower bound.

At four replies Section 7 uses just the delivered product and reply count. Changing installation while keeping fits fixed suffices. Refitting with the original installation also works for free. Zero protection allowance gives a tie even with free disclosure.

With a record price of 0.01, fifteen replies at 0.00034 each suffice for any positive allowance. At 0.009327 per reply and above, a single adverse experiment covers all count choices, including randomized counts with unbounded support. Its tuple rates stay in [0.09, 0.11]. This contrasts with the gain at [constant 10% error](../222-theory/README.md) and with [truthful verification](../210-theory/README.md) at the assigned prices. The exact price threshold and optimal gain below it remain open.

## Decisive check

Run `python3.12 -B check.py` here with just [endpoints.csv](endpoints.csv), [mixture.csv](mixture.csv) and [prices.csv](prices.csv). It imports no construction or search code. It computes clean laws from signs, validates every tuple and both error budgets, and sums exact probabilities of ordered words through four replies. It also prices decisions from squared service losses at a rounded prior. [Verification output](verification.txt) · [Continuum score checks](scores.txt)

In both law files, probability is conditional on the listed law and endpoint. The weight is repeated for convenience and applied once per law. Expand each base law in the mixture into four equally weighted images by simultaneously reversing signs and exchanging coordinates on both pairs, independently choosing each operation or the identity. This gives 36 components at zero and 32 at one. The two individual experiments named `two` and `paid` require no expansion.

## Reproduction

From this study directory in the repository, use Bash, CPython 3.12.3 with assertions enabled, Tectonic 0.17.0 with a cached bundle, and Poppler. Python uses the standard library. Only the prior-example check in [laws.py](laws.py) needs an external study file, the hash-pinned [released witness](../234-theory/witness.csv). The PDF comparison uses text and URLs because metadata may change.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B check.py > "$out/verification.txt"
cmp verification.txt "$out/verification.txt"
python3.12 -B laws.py > "$out/endpoints.csv"
cmp endpoints.csv "$out/endpoints.csv"
python3.12 -B mixture.py > "$out/mixture.csv"
cmp mixture.csv "$out/mixture.csv"
python3.12 -B price.py > "$out/prices.csv"
cmp prices.csv "$out/prices.csv"
python3.12 -B score.py > "$out/scores.txt"
cmp scores.txt "$out/scores.txt"
python3.12 -B discount.py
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

## Mathematical and computational audit

- Repeating the previous one-audit witness fails at two despite its maximum error of 17/90 meeting the cap. The `two` witness uses two distinct changed origins for the same delivery. The intact origin is unique, which makes the cubic bound possible.
- A search that pooled hidden errors by delivered product could assign several biases to the same intact tuple. Such a table alone cannot certify an admissible law. The search was reformulated over complete candidate functions, with changes among zero-product cells allowed at one. Exploratory linear programs used SciPy 1.15.3. No numerical search result is needed for verification.
- [basis.txt](basis.txt) stores the 17 selected components. Each line gives the endpoint, 22 error numerators over 320, a mask selecting positive variables and a mask selecting tight intact limits. In [mixture.py](mixture.py), the first nine pairs of numerators are intact rates by warning in the listed cell order. The last two pairs control same-sign changes and zero-product changes. The opposite sign uses rates 0 and 1/4 on distinct flows. The 118 selected variables encode weights and weighted flows. Exact elimination followed by direct checks regenerates all 339 rows. Several narrower searches were infeasible. This certificate proves existence without asserting minimal support.
- The four-reply polynomial uses rational Bernstein bounds on 64 intervals per side. A draft overstated one lower bound as 0.00003. The actual coefficient minimum is 31110929/1342177280000. [score.py](score.py) now asserts the corrected bound above 0.00002. Only nonnegativity enters the proof. The grid checks complement the analytic protection argument.
- [price.py](price.py) bounds posterior branch gains using rational enclosures, then bounds all larger counts by a derivative estimate for Bernoulli product laws. In an exploratory discount calculation, omitting the possibility of zero changed arrivals on disagreements let a constant score appear informative. [discount.py](discount.py) uses zero as the lower contribution and proves a positive result using a bounded fifteen-reply score.

## Precedents

Section 13 compares the [coin and moment equivalence](https://arxiv.org/pdf/2007.08101#page=2), [grouped mixture identification](https://arxiv.org/pdf/1502.06644#page=5), [three informative noisy labels](https://proceedings.mlr.press/v202/liu23g/liu23g.pdf#page=5), [polynomial approximation under moment constraints](https://arxiv.org/pdf/1504.01227#page=21) and [testing convex hulls](https://www.stat.berkeley.edu/users/binyu/ps/LeCam.pdf#page=2). Here the learner gets a single group and must choose a feasible service policy under unknown targeting. The results are offline proofs and finite checks.
