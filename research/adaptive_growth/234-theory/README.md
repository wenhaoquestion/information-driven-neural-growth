# How targeted audit errors erase evidence

[Paper](paper.pdf) · [Frozen protocol](PROTOCOL.md) · [Issue #234](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/234) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/234#issuecomment-8260697256) · Offline round 018 · Writer `theory` · Independent checker `review`

**At 10% error the protected gain vanishes.** An audit can be 90% accurate on changed records and 90% accurate on intact ones while missing exactly the evidence a learner needs. The [independent-error experiment](../222-theory/README.md) gave a strict gain at these rates. The difference is where the errors fall.

## Check the obstruction first

Run `python3.12 -B check_witness.py` in this directory. It needs only the standard library and [witness.csv](witness.csv). Each of the 104 rows gives an exact joint mass at one of two retention endpoints in the fair population. The checker reconstructs the clean pair law and checks both delivered vote marginals including zeros, actual changes, warnings and both audit error frequencies. **All 36 probabilities of the observed ordered pair, warning and audit agree across endpoints.** Dropping the audit gives the other contract under the same law.

Mixtures extend this construction to every retention. With the current probes independent of this report, the buyer can simulate the report for free on the fair test that already forces the flag-only optimum. Even waiving both fees cannot produce a guaranteed gain here. Sections 2–5 give the benchmark argument and show that the minimum total variation between verified endpoint reports is exactly max(1/128 − e, 0). The 1/128 is an audit error rate. The actual fraction of pairs changed stays at 1/16 throughout.

## When information pays

The buyer sees two current probes and a warning before choosing to skip, pay 0.01 for both historical votes or pay 0.02 for the votes and audit. Nature fixes one joint law before the probes and purchase lottery. The learner never observes the clean historical votes, true change status or retention. Average all fees, installation, reads and 64 service losses before taking the worst population and law at each retention. Protect that bill relative to the [unaided baseline](../101-theory/certificate.csv) and measure maximum regret against the [informed benchmark](../77-theory/README.md).

For every positive protection allowance the reduction in maximum regret versus the best nonbuyer is strict **below** the exact cutoff. Equality and larger errors through 1/2 give ties. The intervals enclose rates as fractions.

| Buyer | Lower bound | Upper bound |
| --- | ---: | ---: |
| Installation and refitting | 0.0015787403921810 | 0.0015787403921811 |
| Warning hidden | 0.0015167844548617 | 0.0015167844548618 |
| Predictors fixed, installation flexible | 0.0012230015382812 | 0.0012230015382813 |

- At 0.14% error both installation changes and refitting are needed among the tested controls. At 0.155% the warning matters. At 0.5% the verified reports must still differ, but neither contract can guarantee a gain after fees.
- At 0.1% error and allowance 0.0001, the full gain exceeds 0.00000046. Truthful verification helps for every positive allowance. Never verifying gives a tie. Fixing the original installation and input choices with both reads gives a tie even with free refitting. Zero allowance excludes purchase at these prices.
- Sections 6–11 certify each boundary with a common adverse experiment and a policy that works for all smaller errors, including mistakes on zero products. The exact gain below the cutoff, unequal error rates and repeated audits remain open. These are offline results.

## Reproduction

From this directory in the complete checkout use Bash, CPython 3.12.3 with assertions enabled, Tectonic 0.17.0 with cached bundle and Poppler. The Python checks use the standard library and released project files. [solve.py](solve.py) pins the [interval arithmetic](../149-theory/interval.py). [verify.py](verify.py) pins the [previous verifier](../222-theory/verify.py) and its [certificate](../222-theory/certificate.csv), and uses its earlier service routines. The PDF comparison checks text and link destinations because build metadata can vary.

```bash
set -eu
sha256sum -c SHA256SUMS
out=$(mktemp -d)
python3.12 -B check_witness.py
python3.12 -B verify.py --witness > "$out/witness.csv"
cmp witness.csv "$out/witness.csv"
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

The 69 rows of [certificate.csv](certificate.csv) contain bounds on policy and pricing quantities for the two interval proofs and the fixed-predictor solution. [verification.txt](verification.txt) records a separate reconstruction of ordered laws and service costs using rounded inputs. It covers 85 total variation settings, error perturbations on both sides of each threshold, eight populations and service switches and neighbors. The proof supplies the continuum guarantee.

## Audit notes and prior work

A first search assuming strict decisions on every nonzero product returned a cell difference near −0.00035 with the wrong sign. Section 11 records the failure. The certified solution makes a warned disagreement reporting change a tie and chooses one input there with probability about 0.97625305. During reconstruction, floating-point division on a zero mass failed a marginal check, an assumed extra field failed on fixed probes and the first export used symbolic text for a rational probability. The verifier now keeps exact masses, uses the released probe fields and checks rationality before exporting. The standalone checker reads the resulting fractions afresh.

Section 13 compares [De Oliveira, Ishii and Lin](https://arxiv.org/pdf/2106.00088#page=13) on unknown dependence, [Molinari](https://doi.org/10.1016/j.jeconom.2007.12.003) on misclassification, [Liu, Cheng and Zhang](https://arxiv.org/pdf/2202.02016#page=5) on repeated labels and [Chen, Gao and Ren](https://arxiv.org/pdf/1511.04144#page=5) on robust testing. Here the two exact error budgets and ordered marginals constrain both purchase options together. The small probability example in the protocol and Section 13 gives minimum total variation 1/128 at error 1/512 in a separate guessing problem.
