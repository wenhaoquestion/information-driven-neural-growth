# Buying evidence when retention can drift

[Paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #149](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/149) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/149#issuecomment-8244700393)

Offline round 011 · Writer `theory` · Sole independent checker `review`

**Selective purchase survives drift.** Even if the two retention probabilities can differ by 1/4, waiting for the current probes reduces maximum regret by 3.40285261 per unit of small protection allowance. Reoptimizing advance purchase gives 0.82185209. The respective critical radii are 0.46960376 and 0.37889898. At or above each cutoff the corresponding policy class cannot beat declining, even with unlimited allowance.

| Drift radius δ | Selective slope | Advance slope |
| ---: | ---: | ---: |
| 0 | 15.39330938 | 3.12421631 |
| 1/8 | 8.67818625 | 1.92912974 |
| 1/4 | 3.40285261 | 0.82185209 |
| 2/5 | 0.61019422 | 0 |
| 1 | 0 | 0 |

All displays are rounded. Theorem 1 characterizes the right slope at every fixed radius with matching bounds. At 1/4, the [certificate](certificate.csv) gives lower and upper bounds of **3.40285260986724751 and 3.40285260986724752** for selection, and **0.82185208686484780 and 0.82185208686484781** in advance. The learner never sees the population, true sources or either retention.

## Decision and use

Two current probes share a calibration source and exhaust recruitment. Pay 0.01 once for a linked calibration and service pair from another device, or see nothing from it. The offer is either before or just after both probes. Average the complete bill, including selection, installation, reads and squared loss on 64 requests, before maximizing over populations and historical rates at each current rate. Protect that bill within ε of the separately maximized [unaided policy](../101-theory/certificate.csv). Measure maximum regret against the same [informed late value](../77-theory/README.md).

**Selective rule at δ = 1/4.** Use exact Section 9 constants for tight budgets. These steps use the implementation with a changed paid coin.

1. When the input signs disagree, vote for the one matching the output. Otherwise vote zero. Buy only on two like nonzero votes, with conditional probability ε divided by the exact linear cap, about 0.00424403. The formula applies from zero through that cap. Keep the entire unaided rule on unpaid episodes.
2. If bought, take the product of historical votes. For negative, zero or positive product, fit with working retention about 0.48199410, 0.49266013 or 0.49981143 respectively. Apply that multiplier to the current fair calibration mean calculated from the probes. Section 2 gives the single and joint predictors.
3. Install both on a negative product. Use the favored single on a positive product. On zero use the single with probability about 0.96936810, otherwise both. Always read both when installed. Optional reads tie mandatory use.

The last allowance on the advance line is about 0.01592561 at this radius. Lemma 2 pins down the purchase mass at the fair mix, even to leading order for near optimizers. After each initial interval, the larger-allowance curve below the cutoff remains open here.

## Controls and falsifiers

| At δ = 1/4 | Selection | Advance |
| --- | ---: | ---: |
| Frozen predictors, optimize installation | 3.34960270 | 0.46417013 |
| Refit with #107 unpaid and #117 paid installation | 3.40285261 | 0.82185209 |
| Refit with #107 installation on both branches | 0.13841157 | 0 |

Keeping both published installation rules preserves the leading slope for either timing. Both fall strictly short of the upper line at positive allowance here. Fixing the same unaided installation on both branches makes one nonzero vote the most valuable pattern. The refitting controls keep the favored single and use both inputs when installed.

At ε = 0 the fair contact forbids purchase on every pair. Reusing the shared-rate rule at current rate 1/2 and historical rate 1/4 overspends the old budget. The new protection contact at δ = 1/4 is near 0.62313 for selection. At δ = 1/8 two contacts near 0.42999 and 0.55499 bind together. Increasing corrected take-up by 0.00000001 violates the tight allowance.

## Reproduction

Run from this directory. Use CPython 3.12.3 with assertions enabled, standard library and one thread. The paper check uses Tectonic 0.17.0 with cached packages and Poppler. No seed, network, field or held inputs are required.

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

The [manifest](SHA256SUMS) covers all other study files. Released inputs at `82862b189820e440597a250b934ab08bf0d73db7` are the [ordered-sign verifier](../137-theory/verify.py) and its [certificate](../137-theory/certificate.csv), [advance certificate](../125-theory/certificate.csv), [loss primitives](../113-theory/verify.py), [protected coefficients](../113-theory/certificate.csv), [field arithmetic](../101-theory/field.py), [unaided coefficients](../101-theory/certificate.csv) and [informed profiles](../77-theory/profiles.csv). The reconstruction and its imported checks pin these inputs by digest.

## Mathematical and novelty audit

- [Solver](solve.py) and [interval arithmetic](interval.py) bracket the covariance needed to pay for history and the corresponding drift cutoffs. A joint test law gives the bound. The two rates enter the paid gain bilinearly. Its worst historical rate changes sides, so a common tangent can put two different interior protection constraints into the optimal law. An explicit change to an installation probability or a small unpaid refit supplies the matching slope.
- [Raw reconstruction](verify.py) imports neither solver nor interval arithmetic. It conditions on 64 records, checks all 64 probe pairs, verifies the signs bracketing six cutoffs and reconstructs the reported values from the rounded witnesses to within 1e-12. The [output](verification.txt) covers 36 cases, eight population settings, both drift endpoints, shared rates, switches and binding points with neighbors. The [figure](plot.py) uses computed slopes and protection slack. In the CSV, `ends` uses both regret endpoints, `zero` uses endpoint zero and one interior rate, `split` uses endpoint zero and two interior rates, and `off` denotes zero attainable improvement. The two published installation rules share the full leading certificate.
- [Stoye, Proposition 7](https://stoye.economics.cornell.edu/docs/CeMMAP-Stoye.pdf#page=19) already derives finite-sample changes in evidence use under limited validity. [Ishihara and Kitagawa, Theorem 1](https://arxiv.org/pdf/2108.06473#page=15) optimize evidence weights in a linear class. [Cheung and Lyu, Theorem 2](https://arxiv.org/pdf/2405.02594#page=14) quantify savings in a regret bound with offline bias. Section 12 contrasts these with the optional purchase, uncertain within-device link and uniform protection here.
- This is a proof and a finite computational check under a specified common population, observation law and tariff. There is no empirical estimate of drift or trained-network performance.
