# Three service choices are necessary and sufficient

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Rule](RULE.md) · [Plans](plans.csv) · [Issue #296](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/296) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/296#issuecomment-8278457750) · [Frozen protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/70cac7ea5f8260a1c40197f503e5a5ec7c5a60af/research/adaptive_growth/296-theory/PROTOCOL.md)

Offline round 023 · Sole writer `theory` · Independent checker `review` · Proof and finite checks

**Three labels suffice for every positive allowance. Two cannot help.** The learner can buy a historical record and audit it in two batches with at most 16 total replies on every path. The record and each reply cost 0.01. The bill includes installation at 1/2, each second read at 1/32 and all 64 squared losses. The result holds with mandatory or optional use of installed inputs.

| What service knows about the paid history | Best maximum regret versus the best nonbuyer, ε > 0 |
| --- | --- |
| One or two labels, [#289](../283-theory/README.md) | Tie |
| Three labels, this study | Strict improvement |
| Unrestricted history, [#275](../270-theory/README.md) and this study | Strict improvement |

At zero allowance every class ties. The three-label rule guarantees a reduction of at least **(25/128) × min(ε, 0.01) × 0.000030**. At ε = 0.01 this is about 5.86 × 10⁻⁸ in total bill units. At the fair population with retention L the record costs more than it saves. The protection budget permits this deterioration. We establish the minimum alphabet for strict improvement under these terms. The number needed to attain the unrestricted optimum remains unknown.

## What the labels do

Purchases can use the entire available history. Service keeps the two raw probes, warning and independent private randomness. All paid information, including delivery, replies, spending and stopping, must pass through a single digit. The 24 rows in [plans.csv](plans.csv) are randomized alternatives drawn **before** purchase. Nature knows the strategy and cannot see the draw. Each realized row has only three service choices. Storing the table and sharing independent randomness are free.

[Figure 1](paper.pdf#page=6) shows two complete decisions on negative products. In the first, two ones in the first four replies commit the buyer to twelve more. On the last batch, four ones select the dual fit with shift −0.0804, two select the dual fit with shift −0.0266, and seven select the single with shift +0.0015. The installation decision alone loses the distinction between the two dual fits. See [RULE.md](RULE.md) to decode every branch.

## Proof and checks

1. [Count calculation](prove.py) · [Certificate](certificate.txt). Sections 7–10 price the entire rule relative to always sending the row's zero-product digit on purchase. For nonzero products, 16 polynomial inequalities cover the full flip-rate interval at both service endpoints. They hold by rational Bernstein subdivision. The calculation uses the same hidden tuple for both batches. No policy decision accesses its hidden error rate.
2. **Changed zeros matter.** The lower line for a changed nonzero delivery can be positive. A zero delivery earns no incremental saving. Section 8 uses equality of the expected number of zero votes before and after delivery to cover these missing gains. Ignoring zero deliveries or applying the positive line to them would leave a gap.
3. [Separate calculation](audit.py) · [Output](verification.txt). This implementation enumerates 617,496 ordered leaves in 48 trees, sums service losses over signs, compares charges at commitment to charges at the leaves and checks all distinct clean and delivered pairs. It bounds the polynomials independently by expansion about interval midpoints. Both calculations give normalized endpoint margins of at least 0.000034772 and 0.000034792. Section 9 uses curvature 11016729/16000000 to transfer the margins to all admissible populations and laws.
4. [Binary control](../283-theory/verification.txt) · [Unrestricted control](../283-theory/controls.txt). The released binary test still bounds returns before the 0.01 fee by 0.009970 without a warning and 0.009966 with one. A fresh replay of the unrestricted cap-16 control from the released tables confirms both original margins above 0.000024. The new rule is also feasible in the unrestricted class.
5. [Separate arithmetic](example.py) · [Exact answers](example.txt). The five-score example in the protocol illustrates label selection under two different payoffs.

Section 12 describes the search over mixtures of complete purchase rules. Trials with a few fixed shifts were inconclusive. Relaxing the law constraints lost the balance of zero votes. Margins also shrank on finer grids. The final policy is given exactly so its verification requires no optimizer, grid assumption or reproduction of that exploratory search. Section 13 distinguishes [constrained communication](https://link.springer.com/article/10.1007/s00199-026-01734-z), [sequential detection](https://arxiv.org/pdf/math/0608556#page=9) and [quantized priors](https://arxiv.org/pdf/1109.2567#page=3). The result concerns which fitted service choices are worth making available under this experiment. It does not imply a need for permanent growth.

## Reproduce in this folder

Use Bash, CPython 3.12.3 with assertions enabled and the standard library, and GNU coreutils. The first three programs need only this folder. The parenthesized block reruns the controls with the released siblings `../283-theory/` and `../270-theory/` from base `af9ddd2aca314c7fe4ac019492a46666d425f5a9`. The paper uses Tectonic 0.17.0 with cached packages and Poppler. Compare extracted text and URLs because PDF timestamps can differ.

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
(
  cd ../283-theory
  sha256sum -c --quiet SHA256SUMS
  python3.12 -B laws.py | cmp atoms.csv -
  python3.12 -B cover.py | cmp boxes.csv -
  python3.12 -B audit.py | cmp verification.txt -
  python3.12 -B controls.py | cmp controls.txt -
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

[SHA256SUMS](SHA256SUMS) covers every other file here. No prior evidence changed. No field evidence, held inputs or forecasts were used.
