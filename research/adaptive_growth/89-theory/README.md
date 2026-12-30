# The price of hidden persistence

[Issue #89](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/89) · [Frozen protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/3f1530ebae30b6ea4e73df6a05d627215ed97b2b/research/adaptive_growth/89-theory/PROTOCOL.md) · [Paper](paper.pdf) · [LaTeX](paper.tex) · [Certificates](certificates.csv) · [Checks](verification.txt) · [Hashes](SHA256SUMS)

**Probe the device twice, then randomize on two matching votes.**
The probes tell the learner about the calibration source. They cannot
tell it whether this source will survive into service. Even though
the best sample allocation remains available, hiding the retention
probability raises worst expected regret by **2.79161331** service
units for late purchase.

| Access when retention is hidden | Maximum increase against the same informed benchmark | Working retention | Probability of one input on two matching votes |
| --- | ---: | ---: | ---: |
| Late, mandatory or optional reads | 2.79161331 | 0.49266013 | 0.88605464 |
| Prepaid, optional reads | 2.85507291 | 0.55062029 | 0.38571501 |
| Prepaid, mandatory reads | 2.86641255 | 0.58757716 | 0 |

For each true retention ρ first take the worst expected excess bill
over admissible populations. Subtract the unrestricted **known-ρ**
minimax value from [#81](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/83756df678655f695bfa9cd8f2bff0d36073464f/research/adaptive_growth/77-theory/README.md)
at that same ρ. Then maximize over ρ. All three rows use this order
and the same additive comparison. The realized-source oracle
pays 28 for 64 requests. Every additional loss includes actual fitted
squared error, 1/2 per installation and 1/32 per second read.

## Using one rule across all retention laws

1. Before observing data, spend 0 on shifted audits, 0 on fresh
   targets and 8 on two probes of the same device. All 22 integer
   count allocations, including underspending, and every private
   lottery are allowed. This allocation is uniquely optimal for
   the hidden-retention criterion.
2. Label each disagreement + when the noisy output matches X and
   − otherwise. Label each agreement 0. Let d be the number of
   plus votes minus the number of minus votes. Compute
   M = (7^d − 1)/(7^d + 1). Multiply M by the row's constant
   working retention to obtain v. This constant is chosen before
   sampling and uses no estimate of ρ.
3. For ++ and −− only, use a private coin with the tabulated
   probability to decline late installation or skip second reads
   after prepaying. Otherwise use both every time. When prepaying,
   install for sure. Fit the terms 3(1+v)X/8 and 3(1−v)Z/8. With
   both inputs add the terms. With one use the X term for ++ and
   the Z term for −−.
4. For exact attainment use equations (4) and (5) of the paper.
   For a finite rational implementation take `left` and `skip_left`
   together from the row of `certificates.csv` with reference
   `late`. The table above is rounded. The rational policies are
   certified within 2 × 10⁻¹⁵ of the corresponding optima.

## What forces the cost

At p = 5/8, q = 1/2, complete persistence and independent redraw
produce identical calibration records. On ++ they require different
optimal fits and purchases. Giving full persistence weight λ and
redraw weight 1−λ yields precisely the service law with retention
λ. That average loss bounds any policy, including every fit and
sampling lottery. Subtract the **average of the two benchmarks**.
Optimizing the resulting bound selects the first purchase or use
tie, except when prepaid reads are mandatory.

The matching policy equalizes the two endpoint increases. At a fixed
population its expected loss is affine in true retention. Equation (2)
shows why moving away from the fair mix only improves the achieved
bill. Convexity of the increase then rules out a larger interior
value. There is no unresolved interval. The only worst retention
laws for the displayed policies are 0 and 1.

The required fractions on ++ and −− are irrational for late purchase
and optional prepaid use. Neither the order of raw triples nor the
fair service signs can generate those probabilities deterministically.
A separate finite lower certificate excludes every deterministic
late rule by more than 0.00001, allowing it to retune all predictions.
Mandatory prepayment admits a deterministic optimum.

## Timing and prior work

With hidden retention, waiting for the evidence saves **0.06345960**
over the optimized optional prepaid rule against the same benchmark.
With known retention that saving can reach 89/256. Against each
timing's own informed benchmark, the prepaid ignorance costs are
2.66364632 with optional reads and 2.075625 with mandatory use.
These diagnostics reoptimize the policy. Adding the maximum known
timing penalty to a separately optimized ignorance cost overstates
the answer.

[Section 7](paper.pdf#page=7) compares the proportional adaptation
criterion in [Armstrong, Kline and Sun, equation (3)](https://arxiv.org/pdf/2305.14265#page=10),
the mixture identity in [Grünwald and Dawid, equation (124)](https://arxiv.org/pdf/math/0410076#page=52)
and randomization under Gaussian partial identification in
[Montiel Olea, Qiu and Stoye, Theorem 3](https://arxiv.org/pdf/2312.17623#page=13).
The mixture argument is standard. The specific results here are the
uniform guarantee for a rule tuned to the wrong retention, the paid
timing comparison, and necessity of randomization with unrestricted
finite histories. The reasoning requires the feasible fair mix,
known flip law, independent redraw, no service feedback and free
memory and computation. It establishes no field performance claim.

## Reproduce

From the repository root the smallest check is

```sh
python3.12 -B research/adaptive_growth/89-theory/verify.py
```

The verifier reconstructs raw likelihoods and conditional squared
losses independently of the solver. It checks all 22 designs at
the lower witnesses, the nine deterministic purchase counts on the
eight tied records, both sides of each switch, and 455 service
comparisons at seven drift states and thirteen retentions. The paper
handles the continua. A single isolated public arithmetic replication
agreed with local enumeration on 25/256, 1456/25 and 3824/125 for the
example in the protocol. Scratch tests changing one numerator of the
coin probability and lowering a bound both failed as intended.

For the recorded final line of [verification.txt](verification.txt)
also supply the released #81 table as below. CPython 3.12.3, standard
library, one thread, assertions enabled. Use Tectonic 0.17.0 for
the PDF and Poppler for text comparison. The figure uses the saved
certificates. No random trials, hidden data or fitted grids.

```sh
set -eu
cd research/adaptive_growth/89-theory
sha256sum -c SHA256SUMS
src=$PWD
build=$(mktemp -d)
cp solve.py verify.py plot.py paper.tex "$build/"
cp ../77-theory/profiles.csv "$build/"
cd "$build"
python3.12 -B solve.py
python3.12 -B verify.py profiles.csv > verification.txt
python3.12 -B plot.py > plot.tex
for item in certificates.csv verification.txt plot.tex
do
    cmp "$item" "$src/$item"
done
tectonic --untrusted --keep-logs paper.tex
pdftotext -layout paper.pdf rebuilt.txt
pdftotext -layout "$src/paper.pdf" original.txt
cmp original.txt rebuilt.txt
```

In a sparse checkout the released file can be materialized with
`git show 83756df678655f695bfa9cd8f2bff0d36073464f:research/adaptive_growth/77-theory/profiles.csv > "$build/profiles.csv"`
in place of the second copy. Its SHA-256 is
`1ffa81dfec6103487a1fa07aa44c3b45d576513a4f74e588424af3e4c5405233`.
Use `--only-cached` with a cached TeX bundle. PDF timestamps can vary.
