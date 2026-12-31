# The price of keeping the wiring fixed · #200

[Paper](choice.pdf) · [Source](choice.tex) · [Exact results](decision.json) ·
[Protocol](PROTOCOL.md) · [Reproduction](#reproduce)

**At 1/40 per permanent upgrade, both optimizers can rule out buying
four, five or six.** A fixed design buying none costs at most 5.003383
including all fees. Every design buying at least four costs more than
5.009455, even with optional rewiring. This leaves counts zero through
three in contention. The exact comparison at 1/40 remains open.

With free log inspection the [single price threshold](../194-scheduler/README.md)
for editing now lies in

$$
\left[\frac{2344631}{734003200},\,
      \frac{38392684028741003}{458752000000000000}\right]
\ \approx\ [0.00319431,\,0.08368941].
$$

The previous bracket was approximately [0.0029567, 0.345738].
The optimized bills tie through the lower endpoint. Above the upper
endpoint optional editing strictly helps. The threshold itself is a
tie. The bit tariff stays at 1/40 throughout.

## Why the two-positive logs matter

[Pages 2–3](choice.pdf#page=2) minimize the full bills over each
class's own hardware choices. The two-positive logs weigh 9/32
and 111 weighs 7/32. At the test price, a strict gain requires an
editable winner with zero upgrades or one odd receiver after normalizing
to 012345. The latter has to save **at least 4/45** on two-positive
service over no upgrade, and beat the even placement there by more
than 0.00079332. The overall gain remains between zero and 0.003089
with the upper endpoint excluded. [Page 10](choice.pdf#page=10)
gives the sharper limit when the odd choice wins.

* [Paired paths](CHAINS.md) charge each word once and carry three
  restrictions on what the next first send can know. Resetting these
  restrictions gives the weaker local control in [paths.json](paths.json).
* [When an even sender lacks memory](DETOUR.md), one relay can be
  essential to both a current and a later estimate. A [separate
  calculation](SIDE.md) varies an extra sign when the relay lacks
  memory. Take the maximum of whole bounds for each register mask.
  The [combined floor](side.json) on two-positive service rises from
  7.0517578125 with free messages to 7.283440646072 for every placement.
  The three minimizing masks are ties in a relaxation.
* The [sealed rules](PROGRAMS.md) reduce the zero-upgrade two-positive
  upper bound from 7.9517578125 to about 7.525847. Sending the full
  lag at odd origins and omitting it on certain flips at even origins
  beats the other three opening choices. At six upgrades a different
  last exchange cuts the [Tail](../88-discovery/DESIGN.md) bill on
  111 from about 6.550279 to 6.543762. That improves the guarantee
  for cheap hardware. Earlier [placement evidence](../188-discovery/README.md)
  still supplies important alternatives.

This is a finite offline calculation. The [two-bit lower bound](../176-discovery/README.md)
is used as a prior theorem with its published dependencies.
The [original issue](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100)
and all earlier evidence are unchanged. The results do not identify
an optimal code, establish a benefit from adding neurons or evaluate
a field deployment.

## Checks and closest comparisons

[The seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/a7392fc45e19b73f1057200c7c96d16706feb5b5)
precedes [local execution](execute.py) on 262144 histories through
request two. [execution.json](execution.json) gives both orders,
per-output losses, expected paid bits by round and origin, and
register checks. [bills.py](bills.py) verifies each request by
analytical expectation. [audit.py](audit.py) checks the local menus
with another partition enumeration, pairwise distances and binary
tree recursion. It tests the proposed transfer inequalities and all
mask ties. [confirm.py](confirm.py) recomputes the price comparisons
from all eight logs. [Checks during development](CHECKS.md) records
the failed fee normalization, scorer interface fix and reflection
correction.

[Basciftci, Ahmed and Gebraeel, Section 4](https://arxiv.org/pdf/1906.03513#page=15)
study when capacity can be revised. [Griner and Avin, Corollary 2](https://arxiv.org/pdf/2402.09115#page=8)
bound completion time under routing constraints. [Wood, Linder and
Yüksel, Theorem 2](https://arxiv.org/pdf/1606.09135#page=5) present a
finite-horizon Markov coding comparison. Here both receiver memory and
the particular information available before a prefix word matter.

## Reproduce

Run this block in Bash from this directory with the pinned Git base
present, GNU coreutils, Python 3.12.3 with assertions, NumPy 2.3.5
and Tectonic 0.17.0 for the last two lines. It extracts only the
pinned files, rechecks the prior layouts, local programs and bounds,
then rebuilds the five new ledgers and the PDF in a fresh directory.
Expect all comparisons to pass and upper crossing masks 1, 4, 16.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=fe4de96eeecbc198f6a5939223d4020d29b01386
out=$(mktemp -d)
for spec in PROTOCOL.md PROGRAMS.md INPUTS.md
do
  sed -n '/^~~~text$/,/^~~~$/p' "$spec" | awk 'NF==2 {print $2}' |
  while read -r name
  do
    mkdir -p "$out/prior/$(dirname "$name")"
    git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
  done
  sed -n '/^~~~text$/,/^~~~$/p' "$spec" | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
done
cp *.md *.sha256 *.py choice.tex "$out/"
(
  cd "$out"
  sha256sum -c seal.sha256
  mkdir layout earlier
  cp prior/88-discovery/{layouts.py,bills.json} layout/
  (cd layout && python3 -B layouts.py)
  cmp layout/layouts.json prior/88-discovery/layouts.json
  cp prior/188-discovery/{*.md,*.py,plans.json,search.json,seal.sha256} earlier/
  cp -r prior earlier/
  (
    cd earlier
    sha256sum -c --quiet seal.sha256
    python3 -B replay.py
    python3 -B verify.py
  )
  cmp earlier/replay.json prior/188-discovery/replay.json
  cmp earlier/bounds.json prior/188-discovery/bounds.json
  python3 -B execute.py
  python3 -B bills.py
  python3 -B paths.py
  python3 -B detour.py
  python3 -B side.py
  python3 -B audit.py
  python3 -B decision.py
  python3 -B confirm.py
)
for f in execution.json paths.json detour.json side.json decision.json
do
  cmp "$f" "$out/$f"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic choice.tex)
cmp choice.pdf "$out/choice.pdf"
~~~
