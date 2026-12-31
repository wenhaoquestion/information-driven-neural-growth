# When a fixed cycle needs every register

[Paper and proof](memory.pdf) · [LaTeX](memory.tex) · [Issue #112](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/112) · [Frozen protocol](PROTOCOL.md)

**Every deterministic retention strategy that matches the switch on
111 must equip all six sites.** With at least one register missing,
the conditional bill is at least 6.632333971. Switching costs 5199/784,
about 6.631377551. Randomizing among partial allocations also fails.
If a mixture meets the switch, some deterministic full design does.

**Whether a full design succeeds remains open.** The new lower bound
on retention is 5295198137/800000000, or 6.61899767125. The better
released code costs 107111196999/16056320000. This removes 40.38% of
the [previous interval](../100-discovery/README.md), improving its
lower endpoint by 0.0351918464. The argument still discloses references
that a real six-bit update may have lost. It permits different programs
across some disclosed histories. No new feasible code or global sign
claim for [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100).

## How the bound changes

A sender cannot change its first word when a neighbor's simultaneous
sign changes. If that neighbor sends the same first word in two
histories, its second send must also use one prefix book there. We
price those choices together, allowing the second sender to combine
signs or discard some of the first reception. When a sign disappears
we check which paths could still deliver a sum needed one request
later. [Sections 2–6](memory.pdf#page=3) give the exact constraints,
the relaxation and the correction for a displaced credit.

| Restricted domain within the retained cycle | Lower bound |
|---|---:|
| Four or fewer registers | 6.642161822 |
| Five, missing an odd site | 6.645975420 |
| Five, missing an even site before the extra test | 6.6305253885 |
| Same case with a binary or smaller first incoming book | 6.63866051825 |
| Same case with three or more leaves | 6.632333971 |
| All six | 6.61899767125 |

The third row leaves a gap. At request t = 2 a receiver with no memory
can see at most one short first word in a book of three or more
leaves. After that word an estimate has to distinguish three possible
older sums using a single second book. The [empty receiver inequality](memory.pdf#page=8)
prices either the extra bit or the resulting error. For a book with at
most two leaves we separately restrict the enumeration. The smaller
bound still beats the switch by 46864579/49000000000.

## Reproduce

Run from this directory in a Git checkout containing the base below.
Use Python 3.12.3 with assertions enabled, NumPy 2.3.5 for the two
schedule replays, and Tectonic 0.17.0 for the optional PDF check.
All outputs go into a fresh directory. The verifier uses the proposed
prices as data and needs only Python's standard library.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=b31c9af28552bddd8eb5c548d4a6815eb05e7a96
out=$(mktemp -d)
mkdir "$out/prior" "$out/released"
for name in PROTOCOL.md DESIGN.md seal.sha256 deadline.tex replay.py bills.json bound.py bound.json
do
  git show "$base:research/adaptive_growth/100-discovery/$name" > "$out/prior/$name"
done
cp certify.py checks.py schedules.py prices.txt missing.txt PROTOCOL.md "$out/"
(
  cd "$out"
  python3 -B certify.py
  python3 -B checks.py
  python3 -B schedules.py
)
cmp lower.json "$out/lower.json"
cmp audit.json "$out/audit.json"
cp "$out/prior/"* "$out/released/"
(
  cd "$out/released"
  python3 -B replay.py
  python3 -B bound.py
)
cmp "$out/prior/bills.json" "$out/released/bills.json"
cmp "$out/prior/bound.json" "$out/released/bound.json"
~~~

Optional PDF rebuild in the same shell

~~~sh
cp memory.tex "$out/"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic memory.tex)
cmp memory.pdf "$out/memory.pdf"
~~~

## What to audit

* [certify.py](certify.py) computes all 64 conditional bounds and the
  two book cases from [prices.txt](prices.txt) and [missing.txt](missing.txt).
  Prices are witnesses. Their discovery by floating optimization is
  unnecessary for the proof. [Design notes](DESIGN.md) record the
  earlier failed screen and corrections. [lower.json](lower.json) indexes
  allocations by bit mask. The representative is the least rotation
  by pairs. The keys in each intercept table give t and i. Each value
  lists the even and odd minima in billionths, before averaging over
  signs. The separate book test affects only the orbit of 47.
* [checks.py](checks.py) deletes transmissions from the time-expanded
  graph, generates labeled functions independently, tests lengths by
  Kraft's inequality and verifies joint rows using pairwise differences.
* [schedules.py](schedules.py) verifies the input hashes and uses packed
  state to check the [sealed Early and Late rules](../100-discovery/DESIGN.md)
  over all 262144 three-request prefixes and four final flips per output.
  [audit.json](audit.json) records even and odd charges by request and
  six nonnegative slacks for each program. Their actual second bits
  are 13389/1024 and 15825/1024 respectively, at 1/40 each. Both pay
  3/4 for storage. Both still lose to the change on this log.
* [Nayyar, Mahajan and Teneketzis, Proposition 3](https://arxiv.org/pdf/1209.1695#page=18)
  relate common histories to local prescriptions.
  [Kulkarni and Coleman, Section III-B](https://arxiv.org/pdf/1309.3745#page=6)
  relax a joint law by data processing.
  [Jose and Kulkarni, equations 64–68](https://arxiv.org/pdf/1608.03165#page=23)
  enforce network marginal consistency. [Section 9](memory.pdf#page=10)
  compares their scope with the present calculation.

Offline round 008 · Writer **discovery** · Independent checker **review**.
The results concern the specified six-site service law and tariff only.
