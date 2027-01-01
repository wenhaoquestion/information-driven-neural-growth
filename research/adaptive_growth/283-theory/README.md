# Can two predictors chosen in advance make an audit pay?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #283](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/283) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/283#issuecomment-8276994692) · [Protocol frozen before testing](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e3d19464254bdda8f12842ba123ff33f6e4bc3f8/research/adaptive_growth/283-theory/PROTOCOL.md)

Offline round 022 · Sole writer `theory` · Independent checker `review` · Proof and finite checks

**No.** At a cap of 16 replies in two batches, even the best pair chosen before observation ties the best nonbuyer. This holds for arbitrary private mixtures over pairs and purchase rules. The learner sees two raw probes and a warning before deciding whether to buy one record. Both the record fee and each reply cost 0.01. Installing a second input costs 1/2, each second read costs 1/32 and the bill includes all 64 squared losses.

| What can change after delivery and replies? | Best maximum regret versus nonpurchase, every ε > 0 |
| --- | --- |
| Select inputs and installation with the original fits | Tie |
| Select inputs and installation with an optimized advance pair | Tie |
| Use any one bit of paid evidence to choose between two service plans | Tie |
| Refit and choose inputs using the observed history | Strict improvement |

At zero allowance every row ties. The last row reproduces [#275](../270-theory/README.md) at cap 16. Its guaranteed reduction is at least (25/128) × min(ε, 0.01) × 0.00002. It can allow a small increase in the worst bill at some retentions. The minimum sufficient number of service plans remains open. A separate fit for every history may be unnecessary.

## Why two plans fail

1. **Reduce the comparison.** On the common test of Sections 4–6, for each prepayment history the preferred input ordering for either map stays optimal after any paid evidence. Even optional second reads cannot improve on the better of the two service plans. Let the buyer use all available evidence for purchasing and send an arbitrary binary label to service. Allow new optimal fits for both labels given the current probes and warning. Their posterior retention means average to the original working value. The two deviations from that value lie in a bounded rectangle, even for unbounded initial coefficients.
2. **Test every decision with the same laws.** [tests.csv](tests.csv) gives the ordered clean and delivered votes, warning, mass in units of 1/128 and error rate. Use each weight once per endpoint and index and split it equally with the simultaneous sign reversal. [laws.py](laws.py) verifies all 56 components separately and emits [reply biases and masses](atoms.csv). True status, error rates and the chosen law are hidden. The adversary cannot see the buyer's private draw.
3. **Price the rectangle.** [cover.py](cover.py) charges the entire first batch and every continuation at the probability of reaching its prefix. It maximizes over both lengths and terminal choices. Uninformative records still incur the fitting loss. For each fixed decision tree the loss from interpolating its four corner returns is bounded by a constant times the squared side length. Section 9 proves that the same upper bound works when the maximizing tree changes inside a square. [boxes.csv](boxes.csv) gives the 341 squares, coordinates in thousandths and ceilings in millionths.
4. **Recompute from raw losses.** [audit.py](audit.py) reconstructs word probabilities, bills all replies at the leaves, sums over sign outcomes and minimizes conditional bills backward in exact arithmetic with √10. It checks the tiling, 464 corner values across both warnings and every corrected ceiling. See [verification.txt](verification.txt). The last column below bounds the gross return after reply charges, before the 0.01 record fee, under the same test for every buyer.

| Warning | Squares | Corners | Highest corner ceiling | Bound including interiors |
| --- | ---: | ---: | ---: | ---: |
| Absent | 172 | 239 | 0.009767 | 0.009970 |
| Present | 169 | 225 | 0.009900 | 0.009966 |

## Where the earlier test breaks

The [previous test](../270-theory/tests.csv) bounds returns with the original fits at 0.009921 and 0.009911. An advance pair that lowers the dual working parameter by 0.080 at the strongest probes earns more than 0.012144 on that test without a warning. This beats the fee on the old prior. Protection and a worst-case improvement do not follow. [Figure 1](paper.pdf#page=8) shows the [slice](slice.csv) computed by [slice.py](slice.py) and drawn by [plot.py](plot.py). The illustration samples one coordinate. The proof covers both continuously.

[controls.py](controls.py) independently prices the old and new tests and rechecks the [released purchases](../270-theory/buy.csv) and [fits](../270-theory/fits.csv) for the unrestricted buyer. It expands direct service bills in powers of the hidden error rate and tests Bernstein coefficients on 64 intervals. [controls.txt](controls.txt) reports the residuals and margins. Sections 11–12 transfer those bounds to all populations and admissible laws. Actual decisions use observed inputs and private coins only.

Exploratory linear programs varied the law weights against best responses on trial offsets. Aggregate bias measures alone cannot certify that each component has one error rate per tuple and both required status means. Only the complete rational laws and verified covering enter the proof. No optimizer or convergence assumption is needed to check it. Section 13 compares [Jin et al.](https://arxiv.org/pdf/2404.05900#page=13), [Mastin et al.](https://arxiv.org/pdf/1401.7043#page=9) and [Lloyd](https://doi.org/10.1109/TIT.1982.1056489). The separate four-score calculation checks two-level estimation with a fee.

## Reproduce from this folder

Use the repository tree including the sibling `../270-theory/` at the released base `df04b261c139fc503c4996659d95ff707809c18c`. The first three programs below check the impossibility certificate using only this folder. The controls and figure also need the three linked input tables from [#275](../270-theory/README.md). Their digests are checked by the code. [SHA256SUMS](SHA256SUMS) covers every other file here. No original evidence changed. There are no field observations, held inputs or predictions.

Use Bash, CPython 3.12.3 with assertions enabled and its standard library, and GNU coreutils. For the paper use Tectonic 0.17.0 with cached packages and Poppler. Compare extracted text and URLs because PDF timestamps can vary.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B laws.py > "$out/atoms.csv"
cmp atoms.csv "$out/atoms.csv"
python3.12 -B cover.py > "$out/boxes.csv"
cmp boxes.csv "$out/boxes.csv"
python3.12 -B audit.py > "$out/verification.txt"
cmp verification.txt "$out/verification.txt"
python3.12 -B controls.py > "$out/controls.txt"
cmp controls.txt "$out/controls.txt"
python3.12 -B slice.py > "$out/slice.csv"
cmp slice.csv "$out/slice.csv"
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
