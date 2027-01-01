# Three audit labels without a shared random draw

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Decision rule](RULE.md) · [Issue #308](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/308) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/308#issuecomment-8280030393) · [Frozen protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e33fb6eef18acd0f35e1f274feff1b823f814908/research/adaptive_growth/308-theory/PROTOCOL.md)

Offline round 024 · Sole writer `theory` · Independent checker `review` · Proof and finite checks

**Three labels still suffice.** A buyer and a predictor with independent coins can reduce maximum regret strictly below the best nonbuyer for every positive protection allowance ε. Two labels still tie nonpurchase. At zero allowance every class ties.

The buyer pays 0.01 for a historical record and 0.01 per audit reply in at most two batches, with at most 16 replies on each path. The bill includes installation at 1/2, each second read at 1/32 and all 64 squared losses. The guarantee holds for mandatory and optional reads. Both stages see the two ordered raw calibration probes, the warning and whether the record was bought. After purchase only one digit carries paid evidence. On a skip there is no digit.

| Information available after purchase | Guaranteed reduction in maximum regret for ε > 0 |
| --- | --- |
| At most two labels, even with a shared draw, [#289](../283-theory/README.md) | Exactly zero |
| Three labels, independent coins, this study | At least (25/128) × min(ε, 0.01) × 0.000010 |
| Three labels and a shared draw, [#302](../296-theory/README.md) | At least (25/128) × min(ε, 0.01) × 0.000030 |

The new floor is about **1.95 × 10⁻⁸** in total bill units at ε = 0.01. At fair source probabilities and retention L, the policy increases the bill. Protection limits this deterioration at every retention. The two positive floors leave open whether shared coins improve the optimum.

## How the predictor knows what the digit means

1. **Use the raw signs.** Buy only when the two calibration votes agree and are nonzero. Conditional even on their orientation, both current sources and the historical tuple, the two ordered X signs are uniform on four patterns. These signs contain no further source information there. They can coordinate which fitted service choices the buyer may select.
2. **Share a menu through the observations.** The warning and pattern select one of [five menus](menus.csv). Each has three service choices. The buyer privately chooses among [28 strategies](trees.csv) restricted to that menu. The predictor uses the digit and common observations. It never learns a strategy index, spending or lengths through another channel. The previous rule used 11 and 13 distinct menus at the two warnings. Four patterns cannot reproduce that particular pre-message lottery at a fixed orientation.
3. **Account for selection.** Purchase can bias the pattern frequencies. Section 7 shows how to change the purchase and skip probabilities together, preserving the bill under every law. [Figure 1](paper.pdf#page=8) illustrates two assignments. [Enumeration](coordination.py) verifies [all 504 pairs](coordination.txt) of assignments that use every menu at each warning. Only 48 have constant purchase probabilities within both warnings. The [separate example](example.py) checks an exact [3/4 acceptance limit](example.txt) for a different target mixture.

## Why the gain survives the whole uncertainty set

- [Count proof](prove.py) · [Certificate](certificate.txt). Rational Bernstein subdivision checks 16 polynomial inequalities over the full allowed interval for the hidden error rate. Both batches use the same tuple and rate. No decision receives that rate. Section 10 uses the preserved expected number of zero votes to pay for changes that produce a zero product.
- [Separate implementation](audit.py) · [Verification](verification.txt). Enumerate the 64 raw probe pairs per calibration source, reconstruct buyer probabilities through the decoder and price 523,158 ordered leaves. Check full charges at commitment against charges at the leaves. Sum service losses over sign outcomes and bound polynomials by direct expansion on intervals. Both programs give normalized endpoint floors of 0.000013514 and 0.000013500. Section 11 uses curvature 88111557/128000000 to prove protection and strict improvement.
- [Binary test](../283-theory/verification.txt) · [Shared draw](../296-theory/verification.txt). The common binary test permits both stages to see both independent coin streams. Even a selective purchase rule is covered. Its returns after reply charges and before the 0.01 record fee are bounded by 0.009970 and 0.009966. Both calculations for the released shared draw also reproduce.

Section 14 compares [single-bit estimation](https://arxiv.org/pdf/2010.02331#page=4), [remote channel synthesis](https://arxiv.org/pdf/2507.15757#page=3) and [rejection sampling](https://proceedings.mlr.press/v195/block23a/block23a.pdf#page=1). A coarse search with two menus per warning lost its positive margin on refinement. Fewer menus and access to votes alone remain open. The certificate needs no search optimizer. This experiment assumes free fitting, storage and computation.

## Reproduce from this folder

Use Bash, assertion-enabled CPython 3.12.3 with the standard library and GNU coreutils. The first three scripts need only this folder. The assignment check reads the released [plan table](../296-theory/plans.csv) and validates its digest. Keep the two sibling control folders from base `6ac405c64ee49ece83f59b979d7dd96a3b13a891`. The paper uses Tectonic 0.17.0 with cached packages and Poppler. Compare extracted text and links because PDF timestamps can vary.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B prove.py > "$out/certificate.txt"
cmp certificate.txt "$out/certificate.txt"
python3.12 -B audit.py > "$out/verification.txt"
cmp verification.txt "$out/verification.txt"
python3.12 -B example.py > "$out/example.txt"
cmp example.txt "$out/example.txt"
python3.12 -B coordination.py > "$out/coordination.txt"
cmp coordination.txt "$out/coordination.txt"
(
  cd ../296-theory
  sha256sum -c --quiet SHA256SUMS
  python3.12 -B prove.py | cmp certificate.txt -
  python3.12 -B audit.py | cmp verification.txt -
)
(
  cd ../283-theory
  sha256sum -c --quiet SHA256SUMS
  python3.12 -B laws.py | cmp atoms.csv -
  python3.12 -B cover.py | cmp boxes.csv -
  python3.12 -B audit.py | cmp verification.txt -
)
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

[SHA256SUMS](SHA256SUMS) covers every other file here. Earlier evidence is unchanged. No field observations, held inputs or forecasts enter this result.
