# Why buy a record that raised a warning?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #174](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/174) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/174#issuecomment-8251013573)

Offline round 013 · Writer `theory` · Sole independent checker `review`

**Filtering out every warned record destroys the benefit.** Buying only after a warning also has zero guaranteed value. At the same price and corruption budget, the option to buy in either case strictly improves on the best learner with just the flag and current probes.

Theorem 1 gives the exact reduction in maximum regret for **0 ≤ ε ≤ 0.00074**. Multiply ε by a coefficient between **0.17168234185040929** and **0.17168234185040930**. Here ε is the extra expected bill allowed at each retention rate. Both classes tie at zero, where no purchase is possible. The result also holds if the adversary need not preserve vote marginals.

| Policy class | Reduction per unit of small ε | Result |
| --- | ---: | --- |
| Flag alone | 0 | Unaided maximum regret for any allowance |
| Buy only on clear records | 0 | One legal coupling erases the signal on that branch |
| Buy only on warnings | 0 | A different coupling erases this signal |
| Purchase without a flag | 0 | Recovers [study 168](../162-theory/README.md) |
| Either branch, keep unaided installation and refit | 0 | Even the best purchase loses over 0.009 on an endpoint test |
| Either branch, freeze all fits | 0.16320700 | Exact line through ε = 0.00070 |
| Either branch, all choices free | 0.17168234 | Exact line through ε = 0.00074 |

Slopes in the table are rounded. If changes are prohibited, the bit is an independent coin and the [clean full slope](../149-theory/certificate.csv) returns at 15.39331. The clean comparison has a different uncertainty set.

## Experiment

Keep the [targeted protocol](../162-theory/PROTOCOL.md) and [prior correction](../162-theory/AMENDMENT.md). Before current probes and private coins an adversary may change a historical device's ordered vote pair with probability at most 1/16, preserving both vote marginals. A free warning fires with probability 3/4 after an actual change and 1/8 otherwise. Both classes see the bit and two ordered current calibration triples sharing one draw. The selective learner may then pay 0.01 once for just the delivered votes. Both devices have a common unknown retention. Declining keeps the bit.

Average the entire bill including selection, installation, second reads and squared loss over 64 requests before maximizing over populations and kernels at each rate. Protect each class relative to the separately maximized [unaided bill](../101-theory/certificate.csv). Compare regret against the same [informed late value](../77-theory/README.md).

## How the full policy works

Use Sections 7–10 for the exact constants. The example uses rounded values for illustration.

1. Consider buying only when both current votes agree and are nonzero. Otherwise keep the unaided action.
2. In this group buy with probability τ after silence and 0.33861929 × τ after a warning. For the example τ = 0.1. Section 10 shows the ratio is necessary for exact optimality, averaging over the raw probe orientations at the fair population.
3. On a clear purchase, favor one input when the historical votes agree and install both when they disagree. Reverse these choices after a warning. For a historical zero vote, take a single with probability 0.48360813. Fit at the working retention in Section 8.
4. When declining in this group raise the unaided single probability using the prescribed bit-dependent adjustment. This keeps the aggregate adjustment independent of how often the adversary changes records.

At τ = 0.1 the full policy needs ε about 0.000746469 and saves about 0.000128155 in maximum regret. It attains the bound there too. The stated interval uses a rounded-down endpoint. The learner sees neither the true retention nor the actual change.

## Reproduce

Run in this folder from a complete checkout with sibling studies present. Use Bash, CPython 3.12 with assertions, standard library and one thread. The final PDF check requires cached Tectonic and Poppler. Compare text and URLs since PDF metadata may vary.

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

The [manifest](SHA256SUMS) covers every other file here. At base `b56d8452b8ac32de984b550d8690f193e11723b2`, the [solver](solve.py) imports [interval arithmetic](../149-theory/interval.py). The [reconstruction](verify.py) imports the [previous verifier](../162-theory/verify.py), [certificate](../162-theory/certificate.csv) and their [released dependencies](../162-theory/README.md). These inputs are pinned by digest. The [figure](plot.py) uses the reconstructed bills and posteriors.

## Mathematics and checks

- The flag distribution depends on the coupling. Section 4 gives the same delivered table and even the same flag rate with different conditional probabilities after a warning. The best flag-only comparison follows from one admissible experiment with no changes. For purchase, a three-rate test law prices both bit states at zero simultaneously. Its mean keeps the unaided action optimal on unpaid paths.
- The [certificate](certificate.csv) encloses a fixed point by outward interval arithmetic. The full and frozen blocks use the notation of Sections 6–9. Columns are quantity and bounds within each block. Entries `p,q,pp,qq` give the positive and negative masses first for clear records and then for warnings. Entries `r,s,t,y` give the magnitudes of the favorable and unfavorable fit shifts in that same bit order. Entries `vertex0` through `vertex3` and the corresponding slacks refer to positive, negative or neutral outflow and no change. The remaining fixed-point equalities follow algebraically.
- The [raw checks](verification.txt) condition on all 18 bit and ordered-pair outcomes and price actions from actual service losses. They reconstruct the slope ratios to within 1e-12, minimize all nine product transitions and the unchanged quadratic, check eight populations and exercise contact neighbors. Extra take-up of 1e-8 breaks tight protection. During development integer zero introduced floating division in a witness and in a call to the prior checker. Rational zeros and exact multiplication fixed those failures. Two-sided comparisons handle the exact quadratic field's lack of an absolute-value method. All final checks use exact arithmetic on the rounded witnesses.
- [Natarajan et al., Lemma 1](https://dept.stat.lsa.umich.edu/~tewaria/research/natarajan13learning.pdf#page=3) already give inverse binary noise correction. It explains the frozen ratio 1/3. [De Oliveira, Ishii and Lin, Theorem 1](https://arxiv.org/pdf/2106.00088#page=13) treat unknown dependence with known marginal experiments. [Liu, Cheng and Zhang, Theorem 5](https://arxiv.org/pdf/2202.02016#page=5) study identification from repeated noisy labels. [Chen, Gao and Ren, Theorem 2.1](https://arxiv.org/pdf/1511.04144#page=5) bound testing errors under independent mixture contamination. Section 13 relates these to the shared targeted mechanism, paid acquisition and protection requirement here.
- This is a proof and finite computational check in a specified model. The largest interval of exact linearity, the remaining frontier and performance with an estimated detector remain open.
