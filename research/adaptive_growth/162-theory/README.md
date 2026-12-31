# When both vote marginals look right

[Paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [Correction](AMENDMENT.md) · [Issue #162](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/162) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/162#issuecomment-8246493931)

Offline round 012 · Writer `theory` · Sole independent checker `review`

**Two individually reliable votes can form an unreliable link.** At 1/32 targeted replacement, waiting for the current probes still improves maximum regret. Paying in advance cannot help even without the protection constraint. At the same budget under independent replacement both timings still help.

| Replacement | Timing | Critical fraction η, lower | Upper | Slope at 1/64 | Slope at 1/32 |
| --- | --- | ---: | ---: | ---: | ---: |
| Targeted | Selective | 0.03301901457603477 | 0.03301901457603478 | 4.28342 | 0.18925 |
| Targeted | Advance | 0.02664133437611909 | 0.02664133437611910 | 1.04496 | 0 |
| Independent | Selective | 0.11576355973181237 | 0.11576355973181238 | 12.35887 | 8.96926 |
| Independent | Advance | 0.09274033032314962 | 0.09274033032314963 | 2.52929 | 1.91978 |

Theorem 1 gives matching bounds for each fixed η. Slopes are reductions in maximum regret per unit of small protection allowance ε, rounded. Below the corresponding cutoff the slope is positive. At or above it the gain is zero for **all** allowances. At zero replacement the [clean slopes](../149-theory/certificate.csv) return, 15.39331 and 3.12422. Zero allowance forbids purchase even with clean data.

## What the buyer can do

As in [study 155](../149-theory/PROTOCOL.md), two probes of the current device share a calibration source and exhaust recruitment. Now both devices have one common hidden retention. The historical offer costs 0.01 once and reveals only the ordered calibration and service votes. The channel is fixed before the probes and coins, independent of this device given the parameters. Both delivered marginals must equal the clean ones, zeros included. Targeting can change particular clean pairs. The independent mechanism draws a replacement without seeing the pair.

At each rate average the whole bill including selection, installation, reads and squared loss on 64 requests before maximizing over populations and channels. Protect the separately maximized [unaided bill](../101-theory/certificate.csv) at every rate and use the same [informed late benchmark](../77-theory/README.md).

For example, at η = 1/64 under targeting the full selective rule works as follows for sufficiently small ε. Use Sections 7–12 for exact constants at tight budgets. Numerical values here are illustrative.

1. Buy only on two like nonzero current votes. On that event buy with probability t = ε / [(25/128) × 0.01917320].
2. If paid and the historical vote product is negative, install both and fit at working retention 0.48196554. For a positive product take the favored single at 0.49979819. For zero fit at λ and use a single with probability about 0.969.
3. When unpaid on that event, use the baseline fit and raise the baseline single probability by t × 0.00779414 / [(1−t)T]. Leave all other cases unaided. No hidden parameter enters the rule.

Keeping fits frozen at λ gives selective slope 4.21155. Keeping unaided installation and allowing refits gives only 0.25444, with purchase on **one** nonzero vote. Allowing the [published paid switch](../113-theory/paper.tex) and refitting ties the full slope, but the loss at small positive allowances is strict for both timings and mechanisms at 1/64.

## Why checking marginals fails

Section 5 gives two tests. An arbitrarily small positive change preserving both marginals can break a clean rule's tight bill at retention 1/2. Even the entire pooled table can agree across two experiments whose conditional Bayes installation decisions after two positive historical votes are opposite. A buyer can still decline safely or optimize with a known bound. The marginal test supplies no such bound.

## Reproduce

Use a complete checkout with the released sibling directories. Run from this folder in Bash with CPython 3.12, standard library, assertions enabled and one CPU thread. The final PDF check uses cached Tectonic and Poppler. It compares text and links since PDF creation metadata may vary.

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

The [manifest](SHA256SUMS) covers all other study files. The solver uses the [interval arithmetic](../149-theory/interval.py) from base `e2f95ad81ee720642aea334b8b6bbd50d3b070d3`. The separate reconstruction uses that study's [verifier](../149-theory/verify.py), [certificate](../149-theory/certificate.csv) and [released dependencies](../149-theory/README.md). Imported inputs are pinned by digest. See [the dated correction](AMENDMENT.md) to reproduce the failure of the initial independent-mixture conversion. Its former upper endpoint still gives a positive net price above 0.0866 in the full selective case.

## Mathematics and novelty audit

- [Solver](solve.py) and [certificate](certificate.csv) bracket a test law on current rates and adverse channels. Sections 8–10 adapt the contact calculation from study 155. Section 11 shows why moving zeros, though strictly worse at some rates, cannot raise the maximal surcharge or spoil the endpoint regret guarantee. The matching rule adjusts unpaid installation or refits. In the CSV, `ends` uses both regret endpoints, `zero` uses endpoint zero and one interior rate, `split` uses endpoint zero and two interior rates, and `off` means no attainable improvement. The two published installation rules share the full leading certificate.
- [Verification](verify.py) constructs all nine ordered cells from triple probabilities, checks both sides of twelve cutoff brackets and minimizes each adverse gain quadratic over the full interval. [Results](verification.txt) cover 72 cases including 23 nulls, eight population settings and neighbors of contacts and switches. Rounded witnesses recover all 49 active slope ratios within 1e-12. Extra take-up of 1e-8 breaks a tight budget. The [figure](plot.py) uses computed slopes.
- [Eckstein, Kupper and Pohl, Theorem 1](https://arxiv.org/pdf/1811.00304#page=8) already cover the inner fixed-marginal transport problem. [Bartl et al., Theorem 2.3](https://arxiv.org/pdf/1709.00641#page=6) study marginal and dependence constraints. [Chen, Gao and Ren, Theorem 2.1](https://arxiv.org/pdf/1511.04144#page=5) give a test under mixture contamination. Section 14 distinguishes these results from pricing one optional record under pointwise bill protection.
- The proof and finite checks concern this observation law, noise, timing and tariff. The full frontier at larger allowances below the cutoff and the prevalence of corruption in real devices remain open.
