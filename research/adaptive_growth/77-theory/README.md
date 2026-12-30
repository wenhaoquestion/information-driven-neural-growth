# When should a learner probe its own device?

[Issue #77](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/77) · [Frozen protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/45623cff3dc15eb69f0426646c5f5b2a7dc2887d/research/adaptive_growth/77-theory/PROTOCOL.md) · [Paper](paper.pdf) · [LaTeX](paper.tex) · [Checks](verification.txt) · [Hashes](SHA256SUMS)

**Probe the future device twice for every positive retention probability.**
This is the unique minimax count distribution, even against arbitrary
lotteries. At zero retention all 22 affordable allocations tie,
including no sampling. The best no-probe lottery has value 20.5
throughout. Access to the second input strictly helps at every
retention. Waiting for evidence before paying for it helps only above
the first threshold below.

| Known retention | No probes | Unrestricted | One port with all sampling options | Prepaid with optional reads |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 20.5 | 20.5 | 27 | 20.5 |
| 1/2 | 20.5 | 18.41140625 | 20.8996875 | 18.424375 |
| 1 | 20.5 | 10.74328125 | 12.72375 | 11.0909375 |

Each entry is worst expected excess bill per 64 requests. All columns
use an oracle that knows the **realized service source** and pays 28.
Squared losses charge actual fits. Installing costs 1/2, each second
read 1/32. Prepayment permits deciding whether to install jointly with
the counts, then refitting with all evidence. The best prepaid policy
always installs. Optional reads after late installation tie mandatory
use exactly.

## What to buy

Choose counts before any observations. Each independent shifted device
costs one, each fresh target four and each probe four. Every realization
must spend at most eight. With positive retention spend 0, 0 and 8
respectively. With zero retention, spending 0 on all three also suffices.
Recruitment is separate from service loss. Repeated probes share the
same calibration source even when it cannot persist.

On disagreement add one if the noisy outcome matches X, subtract
one if it matches Z. Agreements count zero. Let d be the sum and use
the known retention ρ to set

    M = (7^d − 1) / (7^d + 1)
    v = ρ M
    L = 9(1 − |v|)^2

Buy both inputs if L exceeds 5/2. With the installation fee already
paid, read both if L exceeds 2. Use the better single input otherwise.
The two prediction terms are 3(1+v)X/8 and 3(1−v)Z/8. Add them if
both are read. For one input take X at positive v and Z at negative
v, using a fair coin at zero. This rule never reads p, q, the
retention event, a source identity or interim outcomes.

| Retention, approximately | Changed action at this point and above |
| ---: | --- |
| 0.4926601284 | Decline installation on two votes for the same source |
| 0.5506202908 | If prepaid, skip the second read on those votes |
| 0.6306049644 | Decline installation on one vote and one agreement |
| 0.7047939723 | If prepaid, skip the second read on that pair |

Exact thresholds are (1 − √c / 3) / |M| with c equal to 5/2 or 2.
A symmetric mixture at equality also works. [switches.csv](switches.csv)
encloses each switch to width 10⁻¹². There is no unresolved interval.
Two agreements and opposite votes remain inconclusive. Their combined
probability is 39/128. This preserves a gain of **at least 507/256**
over the optimized one-port policy. The bound is tight from the third
threshold onward. The gain from waiting to install against prepaid
optional reads levels off at **89/256** from the fourth.

## How to challenge the result

The [released #72 model](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/5c3d6a077363bfa3df57028995ca9d580d1a17aa/research/adaptive_growth/65-theory/PROTOCOL.md)
used a population oracle. Section 6 derives the state-dependent
benchmark change. Carrying over its numerical guarantee would be
incorrect. The [repeat study](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/49)
examined an independent service device.

1. Give nature the admissible fixed state p = 5/8, q = 1/2. At that
   state fresh devices are independent of the service source and the
   probe record. Conditional means bound all randomized responses.
2. Check equation (1) in Section 3. For a symmetric probe experiment
   and the stated service menus, moving away from the fair mix adds
   a nonnegative correction to expected savings. Thus the same
   state certifies all designs over both continuous drift intervals.
   Conditioning on the initial draw handles arbitrary lotteries.
3. With one probe, probability 1/2 moves from zero evidence to
   magnitude 3/4. With the second, another 25/128 moves from zero
   to 24/25. The optimized savings increase strictly with magnitude
   for positive ρ. Early commitment and optional use are separate
   controls in Section 5.

The [coefficients](profiles.csv) encode the entire range. Phase is
the number of thresholds reached, starting at zero. The labels
`late`, `one`, `mandatory`, `optional` in the menu field denote
late purchase, a single port, early installation with mandatory
use, and early installation with optional use. Each fixed design
with k probes has optimal worst regret c0 + c1 ρ + c2 ρ². For ρ > 0
subtract (1−ρ)(2q−1)²(d0 + d1 ρ) for the actual regret of the
displayed rule. At ρ = 0 the fair single-input coin makes the
correction zero for every menu.

## Reproduction

The smallest check from the repository root is

```sh
python3.12 -B research/adaptive_growth/77-theory/verify.py
```

The verifier independently enumerates histories of 0, 1 and 2 raw
triples, integrates retention and redraw, fits conditional means
from raw signs and computes both service losses. Independent
shifted and target factors sum out. It checks every count triple,
60 coefficient rows, four strict brackets and 1,932 risk comparisons
covering seven states and 23 retention values. The proof covers
the continua. Deliberately changing a coefficient or shifting a
switch bracket down by 10⁻¹² failed the check as intended.
One isolated arithmetic replication of the frozen public example
returned 25/256, 49/50, 37/50 and 1/16. The separate raw enumeration
verified all four. No external calculation enters the proof.

Tested on CPython 3.12.3 with the standard library and one thread.
For the vector plot and paper use Tectonic 0.17.0 and Poppler.
Rebuild separately, starting at the repository root.

```sh
set -eu
cd research/adaptive_growth/77-theory
sha256sum -c SHA256SUMS
src=$PWD
build=$(mktemp -d)
cp values.py verify.py plot.py paper.tex "$build/"
cd "$build"
python3.12 -B values.py
python3.12 -B verify.py > verification.txt
python3.12 -B plot.py > plot.tex
for item in profiles.csv switches.csv verification.txt plot.tex
do
    cmp "$item" "$src/$item"
done
tectonic --untrusted --keep-logs paper.tex
pdftotext -layout paper.pdf rebuilt.txt
pdftotext -layout "$src/paper.pdf" original.txt
cmp original.txt rebuilt.txt
```

With a cached bundle use `--only-cached`. Compilation timestamps
may change PDF bytes. Figure 1 uses the saved coefficients with
bracket midpoints for drawing only.

## Scope and prior work

[Section 6](paper.pdf#page=6) compares the individual prediction
criterion of [Prus, Section 4.2](https://arxiv.org/pdf/1812.09514#page=4),
the linear design criterion of [Epanomeritakis and Viviano, Theorem 1](https://arxiv.org/pdf/2510.23434#page=19),
the binary posterior representation of [Goela and Raginsky](https://arxiv.org/pdf/1809.05073#page=3)
and the prior oracle in [Polyanskiy and Wu, Section 1.1](https://people.lids.mit.edu/yp/homepage/data/2021_embayes.pdf#page=3).
The specific contribution is the redraw correction, its sign and
the resulting separation of sampling, port access and timing here.

This is a proof with exact finite checks. It assumes known noise
and retention, a feasible fair target mix, independent redraw,
free memory and computation, and no service labels. It establishes
a conditional value for changing a paid input decision. It does
not establish a field result or a general need to grow a network.
