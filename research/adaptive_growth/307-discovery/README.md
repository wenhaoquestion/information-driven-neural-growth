# How long does a sum suffice?

[Paper](sum.pdf) · [Source](sum.tex) · [Issue #307](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/307) · [Protocol](PROTOCOL.md) · [Exact comparison](comparison.json)

A relay can report the sum of two older signs cheaply. When
they cancel, the next register may remember the sum without
knowing which sign to use next. The [new local program](RULE.md)
with [one readout correction](REFINED.md) reduces the retained
service bill at posterior 3/4 from 7.51084030 to **7.49921854**
rounded to eight decimals.

**This misses the cutoff.** At both reply prices the full
difference, fixed prefix 00 minus the prefix-11 edit, is in
**[−0.01295121, 0.08275354]**. Zero ties the actual switch.
Below zero the optimized classes tie by retaining. Above zero
editing saves strictly. Both starts tie by reflection. The
earlier upper bound of 0.003089 on the optimized saving stands.

## Which receivers are still possible?

At posterior 27/32 a deterministic fixed match requires a
bill below 7.22124012. Apply the [released service floors](../295-discovery/decision.json)
at each position. Bit i buys the register at site i on the
chosen cycle, numbering from zero. Each row may still decline.
A lease must be stationary.

| Mask | Missing site | Surviving leased locations |
| ---: | ---: | --- |
| 31 | 5 | 3 |
| 55 | 3 | 1 |
| 61 | 1 | 5 |
| 63 | None | All six |

With one odd register missing, five of the six relative
positions are excluded. The closest of the new exclusions
costs at least 0.00028577 more in full expectation. No
survivor is certified to attain a match. These are constraints
on the rival at 27/32 only.

## How far can receiver changes go at 3/4?

* With the first program's messages and writes fixed, refitting
  on the entire local view saves exactly 3298239/2797600768.
  The second seal attains all of it. Nothing remains to gain
  by changing predictions alone.
* Keep all six registers and decline the lease. Allow arbitrary
  changes to all sends, register updates and receiver rules
  provided every output at requests one and two can recover
  the sum of its two current predecessors along the service
  cycle. Even with the last request unrestricted within the
  game, the [lower bound](floor.json) is **7.45606923** rounded
  down. This allows at most 0.04314931 more improvement. The
  exact cutoff 536628226009/72000000000 requires more than
  0.04604873. Thus a witness below it must change allocation,
  lease or sacrifice some current sum on the way.
* This bound does not apply to the unrestricted optimum.
  The broader comparison and [#100](../100-discovery/PROTOCOL.md)
  remain open. No held or prospective outcomes enter the study.

[Pages 5–7](sum.pdf#page=5) explain the proof. If two histories
give the same two receptions and opposite earlier odd signs,
both downstream registers remain identical. The next lag is
fair across the matched histories. Dropping this restriction
gives only 7.452363 rounded up. Dropping the charge for a
first word that merges the fresh sign at the final request
gives only 7.446022. Neither result suffices on its own.

## What was checked?

[Projected designs](trials.json) compare twelve ways to carry
lag references. The two mixed-sum defaults tie on the first
request and separate later. The two E-split variants tie in
the projection. [First seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/65c81859eb72e479c60ba1061138994798347aff)
and [second seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/f15894c0a17f28565a650845733b01df0785e2b5)
precede their respective target checks. See [development checks](CHECKS.md)
for the initial coding, clock and arithmetic errors and corrections.

[Local replay](replay.py) enumerates all 262,144 histories
through request two and integrates the last flips. It checks
recoverability, register sizes, shared indices and prefix
books. Every output uses only the site register, current bit
and two receptions. [A second calculation](verify.py) rebuilds
all 48 order losses and 48 expected extra lengths per program
by local marginalization. The [two ledgers](verified.json)
include 6/8 for registers, zero lease and moves, and
1511524869/134217728 extra bits at 1/40. The more probable order B
improves while the loss on order A increases.

[The lower calculation](floor.py) starts at the second word
and enumerates refinements. [The separate check](challenge.py)
starts at the first word and groups symbols by subset splits.
It verifies the selected 4/5 fraction and 1/125 collision price
with exact rational arithmetic. Both share the mathematical
disclosures. [The comparison](compare.py) checks the full
trees on all eight logs in both orientations at both prices.

[Kaspi and Merhav, Theorem I](https://arxiv.org/pdf/1108.2881#page=5)
reduce variable-rate Markov coding with fixed receiver rules
to deterministic encoding. [Wood, Linder and Yüksel, Theorem 2](https://arxiv.org/pdf/1606.09135#page=5)
give the finite-horizon belief reduction of Walrand and Varaiya.
[Cregg, Linder and Yüksel, Theorem 2](https://arxiv.org/pdf/2311.12609#page=5)
analyze learned policies for average distortion. Here the
two-hop deadline constrains what separate local receivers
can preserve, even when their memory updates are redesigned.

## Reproduce

Run Bash from this directory with Git, coreutils, Python
3.12.3 with assertions enabled and NumPy 2.3.5. For the PDF
use Tectonic 0.17.0 with the same bundle. The [pins](inputs.sha256)
cover reused public inputs. Take earlier tree exclusions and
allocation certificates as published. Work in a clean output
directory and compare all generated ledgers and the paper.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=6ac405c64ee49ece83f59b979d7dd96a3b13a891
out=$(mktemp -d)
while read -r hash name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done < inputs.sha256
(cd "$out/prior" && sha256sum -c --quiet -) < inputs.sha256
cp *.md *.py *.sha256 sum.tex "$out/"
(
  cd "$out"
  python3 -B fit.py
  sha256sum -c seal.sha256
  python3 -B replay.py
  python3 -B refine.py
  sha256sum -c second.sha256
  python3 -B verify.py
  python3 -B floor.py
  python3 -B challenge.py
  python3 -B compare.py
  SOURCE_DATE_EPOCH=1798588800 tectonic sum.tex
)
for name in *.json sum.pdf
do
  cmp "$name" "$out/$name"
done
~~~
