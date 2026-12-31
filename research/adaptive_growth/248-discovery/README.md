# One bit for wiring and service

[Eight-page paper](bit.pdf) · [LaTeX](bit.tex) · [Protocol](PROTOCOL.md) · [Exact results](decision.json) · [Issue #248](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/248)

**The optimized editing gain is exactly zero.** With three mandatory
readings and one public bit for every subsequent decision, both
learners choose majority. Either cycle can be the starting layout.
Every optimum keeps its initial wires. Inverting the bit is the
only other optimal deterministic encoding.

The answer changes if the sites can use the full log for service.
A single bit for topology then preserves the whole [positive
full-log saving](../236-discovery/README.md) of between 0.00001728
and 0.003089. Send whether the readings unanimously favor the
opposite cycle.

## Why the two answers differ

For every one of the 256 prescribed Boolean maps, the saving from
allowing edits agrees across the two experiments after optimizing
starts. Exactly four maps preserve the full gain. They are the
indicators of 111 and 000 and their complements. The other 252
give equality.

Optimizing the message changes which map wins. From 012345, the
111 bit tells an editable network exactly when to switch. In the
shared-bit problem it also forces one service program to handle
the other seven logs. The optimal editable bill for this indicator
exceeds the feasible fixed majority bill by **more than 0.710875**.

| Evidence available for wiring and service | Fixed | Editable |
| --- | ---: | ---: |
| None | [6.73368, 6.93750] | Same optimum |
| Indicator of 111 | [5.87867, 5.88175] | 65841/11200 |
| Majority | [5.03785, 5.16779] | Same optimum |
| Optimized shared bit | [5.03785, 5.16779] | Same optimum |
| Optimized bit for wires, full log for service | [4.93193, 4.99917] | [4.93191, 4.99608] |
| Full log | [4.93193, 4.99917] | [4.93191, 4.99608] |

All bills include 3/16 for calibration. The brackets are outward
bounds. Equalities follow from feasible policy inclusion or common
terms cancelling. The full-log comparison uses the published
[narrow](../176-discovery/README.md) and [lease](../224-discovery/README.md)
exclusions. We use our own slightly wider service interval at 3/4.

## Decisive checks

- **Which map wins?** The [map calculation](maps.json) grants
  unlimited free messages to every competing partition. The best
  nonmajority floor is 172521/32768, above 5.26492. A fixed
  majority witness costs less than 5.167785. Both actual edit
  floors exceed retention on its two cells. Every unnamed start
  that edits loses to a named fixed alternative under the same map.
- **Which service is feasible?** On start 012345 the low majority
  cell gives posterior 5/32 for 014523. Forward fresh signs then
  relay, with posterior means and no storage. At 27/32 use the
  [released program](../212-discovery/policies.json) under count 2,
  schedule `------`, unchanged for all four high logs. It uses six
  registers and declines the lease. [maps.json](maps.json) lists
  a legal program for each of 45 pooled posteriors. The code
  reweights the original two target losses and charges actual
  lengths, registers, lease and moves.
- **Why start on 012345 for the 111 indicator?** The opposite
  orientation looks competitive under free messaging. The
  [paid bounds](prices.json) make plain service exact at 37/100
  and give at least 7.135020 at 63/100. Both classes strictly
  prefer 012345. The 000 indicator reverses the choice.
  [Check notes](CHECKS.md) include the failed scaling test.
- **How much does service disclosure buy?** Keeping majority for
  the wiring choice, allow the sites to refit using the log.
  The low cell alone saves 729/14336 in expectation.
  [Page 8](bit.pdf#page=8) gives the cancellation and the
  [topology-only control](../182-scheduler/README.md).

The threshold reduction follows the convex partition idea of
[Burshtein et al.](https://doi.org/10.1214/aos/1176348789).
[Nguyen, Wainwright and Jordan](https://arxiv.org/pdf/math/0608556#page=13)
and [Zou et al.](https://arxiv.org/pdf/2209.15347) provide related
comparisons. The calculation here settles the finite message choice.
Exact high-cell codes, some lease choices and the best zero-bit
start remain unresolved. This offline result preserves [#100](../100-discovery/README.md)
and all earlier evidence. It implies no field or biological result.

## Reproduce

Use Bash in this directory, Git with the base below, Python 3.12.3
with assertions enabled, NumPy 2.3.5 and coreutils. The last two
commands optionally rebuild the PDF with Tectonic 0.17.0. All
outputs go to a new directory. The [manifest](INPUTS.md) pins
the released inputs. The independent [path check](recheck.py)
uses subset partitions and pairwise variance. The [decision check](verify.py)
reconstructs the order losses and map comparisons by interpolation
at three nodes per mask before minimization. For a short rerun
using the pinned released replay, omit the sealed directory block
through the first cmp.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=bcc4e16e1c445e8dba3f2a72962a099886a65055
out=$(mktemp -d)
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2 {print $2}' |
while read -r name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
cp *.py bit.tex "$out/"
(
  cd "$out"
  mkdir sealed
  cp prior/212-discovery/* sealed/
  mkdir -p sealed/prior/124-discovery
  cp prior/124-discovery/replay.py sealed/prior/124-discovery/
  (cd sealed && sha256sum -c seal.sha256 && python3 -B replay.py)
  cmp sealed/replay.json prior/212-discovery/replay.json
  python3 -B maps.py
  python3 -B prices.py
  python3 -B recheck.py
  python3 -B compare.py
  python3 -B verify.py
)
for name in maps.json prices.json decision.json
do
  cmp "$name" "$out/$name"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic bit.tex)
cmp bit.pdf "$out/bit.pdf"
~~~
