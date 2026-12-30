# Two target audits or eight shifted audits?

[Issue #65](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/65) · [Frozen protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/08ac3fadaeb3bf3fb3cc3dde18a25ca4674d62fa/research/adaptive_growth/65-theory/PROTOCOL.md) · [Paper](paper.pdf) · [Source](paper.tex) · [Certificate](bounds.csv) · [Exact checks](verification.txt)

**Spend all eight units on two independent target devices.** Under the
[released drift model](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/12a37eed1cc6fff0fa0bd1453e17028bc5b352e1/research/adaptive_growth/53-theory/PROTOCOL.md)
at radius 1/4, this unique allocation wins even against arbitrary
lotteries. The best lottery over single-source designs ties the
unrestricted optimum exactly. Its worst expected excess bill lies in
**[6.194061699965, 6.194061699966]** per 64 requests.

| Shifted audits | Target audits | Shifted spend | Target spend | Late purchase | Prepay with optional reads | Prepay with all reads |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 0 | 8 | 0 | 6.843328 | 7.014962 | 7.324082 |
| 4 | 1 | 4 | 4 | 6.535233 | 6.711729 | 7.051385 |
| 0 | 2 | 0 | 8 | 6.194062 | 6.403213 | 6.792839 |

Spend constrains each draw separately. The last three columns give
minimax service regret, rounded to six decimals. Service charges
squared errors at the actual fit, 1/2 for installation and 1/32 per
second read. The oracle knows the target mix but cannot see the
device's hidden source. Even when purchase must precede sampling,
the learner may randomize purchase and counts together, decline,
choose the single input after audits and refit. The best early rule
always installs. Allowing optional reads after late purchase gives
an exact tie with charging 5/2 for mandatory use.

## What the learner does

Retain agreements as 0. On disagreement record + when the output
matches X, otherwise −. With two target devices keep X on ++, +0 or
0+. Install both on all other pairs. The six unordered counts give
different fits in [target.csv](target.csv). No p, q, device type or
service labels enter the lookup. Only the adversarial analysis uses
the true rates. Learning whether to install saves about **0.20915**
over paying early with the same ability to adapt reads and fits.

The fitted values in the CSV are rounded down at the left bracket
end for inspection. To implement the certified rational policy, choose
the row for the design and timing in [bounds.csv](bounds.csv). Use
the two exact weights in `left` and `right`. For each weight r and
count take u = 5(1−r)H / (rL + (1−r)H) − 1, where L and H are the
count probabilities at the two specified extreme states. Use the
corresponding squared-loss conditional means in Section 2. Draw the
left table with the probability from Section 5 and otherwise draw
the right table. This coin randomizes the response at **fixed**
counts. The exact optimum uses the equalizing weight in the bracket
with a randomized tie if necessary.

## Decisive checks

From the repository root, run

```sh
python3.12 -B research/adaptive_growth/65-theory/verify.py
```

The verifier reads only two small CSV files. It reconstructs the
experiment from the raw signs and flips, computes actual service
losses and checks all nine upper and lower certificates with rational
arithmetic. Each enclosure has width 10⁻¹². No optimization
convergence assumption, stochastic seed, held panel or empirical
inference enters the result.

* Use a common distribution on (p,q) = (5/8,3/8) and (7/8,1).
  Equation (1) gives the best possible average for each design.
  At the two-target witness every policy pays at least the optimum
  plus 0.623627 times its probability of zero targets and 0.328222
  times its probability of one target. These penalties apply even to
  underspending. Separate maxima for the three allocations would
  miss the possibility of a winning lottery.
* For each fixed p the three oracle branches minus the policy saving
  are cubics or lower. Check Bernstein coefficients throughout the fit
  bracket. Section 5 gives a feasible majority rule whose worst case
  is strictly interior. An endpoint shortcut would fail on that rule.
* For the joint sample, once each of + and − in four shifted audits
  and a target + force a purchase tie at the least favorable weight.
  The probability of keeping X at that count is between 0.23890860
  and 0.23890861. There is also an early optional-use tie on two
  shifted + votes, two agreements and a target agreement.
* The eight-shifted interval lies inside the
  [released row at r = 2, n = 8](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/12a37eed1cc6fff0fa0bd1453e17028bc5b352e1/research/adaptive_growth/53-theory/risks.csv).
  The isolated public arithmetic check in the protocol returned
  359/4096, 201/359 and 32689706/128881. Local enumeration of all
  ordered raw pairs verifies all three. Only that example was replicated.
* An exploratory comparison initially reused the wrong design's
  likelihood keys and stopped. Recompute the likelihood for each
  design. An early decimal formatter also printed incorrect negative
  fits. The verifier rejects the old formatting and a downward shift
  of 10⁻¹² in the winning interval. Both failures were confined to
  drafts or deliberate tests. No frozen rule or earlier evidence changed.

## Reproduce separately

Tested on CPython 3.12.3, one thread, standard library only. Use
Tectonic 0.17.0 for the paper and Poppler for text comparison. A
cached TeX bundle permits adding `--only-cached`. Use ordinary
assertions. The following starts at the repository root.

```sh
set -eu
cd research/adaptive_growth/65-theory
sha256sum -c SHA256SUMS
src=$PWD
build=$(mktemp -d)
cp solve.py verify.py plot.py paper.tex "$build/"
cd "$build"
python3.12 -B solve.py
python3.12 -B verify.py > verification.txt
python3.12 -B plot.py > plot.tex
for item in bounds.csv target.csv verification.txt plot.tex
do
    cmp "$item" "$src/$item"
done
tectonic --untrusted --keep-logs paper.tex
pdftotext -layout paper.pdf rebuilt.txt
pdftotext -layout "$src/paper.pdf" original.txt
cmp original.txt rebuilt.txt
```

The PDF checksum identifies the delivered build. Build timestamps
can change its bytes. Figure 1 is generated from the witness bracket
and the explicit probability model. Its plotted grid illustrates
the result and supplies no bound.

## Relation to prior work and limits

[Section 7](paper.pdf#page=7) compares four primary sources, including
the variance and sensitivity frontier of
[Epanomeritakis and Viviano, Theorem 2](https://arxiv.org/pdf/2510.23434#page=22).
Optimizing the response separately for each design carries over.
The discrete purchase and actual fit produce a different risk
function. The contribution here is a finite decision-specific
certificate. Two target samples cannot even simulate the strongest
likelihood ratios of eight shifted samples on the two witness states.

This is an offline proof with exact finite computation. It assumes
independent devices, known noise, no interim service labels, free
rule storage and computation, and a hard recruitment budget chosen
before observations. It identifies a gain from deciding when to pay
for an extra input under this tariff. Changing prices, drift,
sampling timing or feedback could change the winning allocation.
