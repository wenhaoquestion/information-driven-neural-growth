# When can local memory replace rewiring?

[Paper and proof](memory.pdf) · [Source](memory.tex) · [Frozen protocol](PROTOCOL.md) · [Issue 52](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/52)

At **1/8 per six-bit register**, a fixed permutation ties the optimal editable
class exactly for **$r^2\ge3248/6561$**, where $r$ is the probability of
copying a sign instead of drawing afresh. Keep cycle 0. Buy storage at all six
sites when at least two readings favor cycle 1, otherwise buy none. A sample
that misses the two-hop deadline can still predict a later request. At the
boundary a real edit also ties. Above it any positive probability of editing
strictly raises cost.

This is a computer-assisted proof for a specified synthetic problem. Both
classes can allocate storage after calibration. Each starts empty, has no
spare wires, and gets no service feedback. Computation, offline search and
within-request message size are free. There is no field test or general
claim about the cost of hardware.

## How much does an edit save?

These are differences between the two optimized expected bills for four
requests. A zero means that declining the edit is optimal. See
[scores.json](scores.json) for prediction loss, storage, edits and calibration
separately. Equations (1) and (2) in the paper also cover the spaces between
these grid points and every nonnegative price.

| Price per site | $r=0$ | $1/4$ | $1/2$ | $3/4$ | $1$ |
|---|---:|---:|---:|---:|---:|
| 1/8 | 33/64 | 33/64 | 19293/57344 | 0 | 0 |
| 0 | 33/64 | 1761/4096 | 177/1024 | 0 | 0 |
| 1/2 | 33/64 | 33/64 | 33/64 | 426357/1835008 | 0 |
| 12 | 33/64 | 33/64 | 33/64 | 33/64 | 33/64 |

Independence recovers 1293/224 fixed and 2355/448 editable. When storage
costs more than 421/392, editing helps even if every sign is copied.
With storage unavailable, persistence alone cannot reduce the gap.

## Reproduce

Run from this folder with Python 3.12.3 and NumPy 2.3.5, assertions
enabled. Use a fresh output directory. The direct scorer needs only the
standard library. The last comparison also tests all intermediate JSON
outputs against the committed evidence.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
cp PROTOCOL.md optimize.py score.py certificate.py "$out/"
(
  cd "$out"
  python3 optimize.py
  python3 score.py
  python3 certificate.py
  python3 - <<'PY'
import numpy as np
from optimize import prepare, MASKS
from certificate import profiles
a, b = prepare()
c, d = profiles()
assert np.array_equal(a, c[:, :, MASKS, :])
assert np.array_equal(b, d)
print('Matched 184320 loss polynomials and 518400 edit distances')
PY
)
for f in rules.json bounds.json seal.json scores.json vertices.json
do
  cmp "$f" "$out/$f"
done
~~~

To rebuild the paper separately use Tectonic 0.17.0 in a copy of the
source directory and run `SOURCE_DATE_EPOCH=1798588800 tectonic memory.tex`.

## Evidence and limits of each check

* [Design](optimize.py) minimizes over all 720 initial permutations, 720
  final permutations and 64 storage masks. The mask can be minimized first
  because changing wires costs the same at every mask. Integer costs use
  denominator $4\cdot28^2$ before scaling by powers of the denominator of
  $x=r^2$. Ties follow the protocol.
* [Sealed rules](rules.json) encode every prediction by initial successor
  tuple, final tuple, register mask (bit $i$ equips site $i$) and minimum
  age by receiver row and source column. Age 4 is unreachable. At request
  $t$ starting from zero omit ages greater than $t$. Apply (1) using the
  log count indexed from zero. [Digests](seal.json) bind the files at the
  [pre-scoring commit](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/25a5ee3a05ea09b36d8606d1a1cad139c8cb01c7).
* [Replay](score.py) checks the 40 winning policies by synchronous forwarding,
  then integrates over all eight logs, both states and 16 histories per
  source. It does not use the polynomial optimizer. The additional forced
  change column comes from search. It requires a deterministic edit on at
  least one individual log. Randomized edits can incur arbitrarily small
  excess costs where staying is strictly best.
* [Initial bounds](bounds.json) compare monotone fixed and forced minima at
  interval endpoints. Three intervals near the crossing are inconclusive
  by this test. [The full certificate](certificate.py) closes those intervals
  and extends the proof to all prices. It recomputes all conditional losses
  from forward pulses and checks the lower bound at [214 vertices](vertices.json).
  Off the physical slice the entries are auxiliary relaxed costs. The proof
  uses them only for inequalities. See Section 4 for why the check suffices.

## Primary comparisons

The [earlier edit result](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/49654c275540ce9f1ad3cbac985fd06599cb8302/research/adaptive_growth/24-discovery/note.pdf)
and [spare-wire comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/49654c275540ce9f1ad3cbac985fd06599cb8302/research/adaptive_growth/39-discovery/shortcuts.pdf)
use independent requests. [Luo and Pappas, Theorem 2 and Corollary 1](https://arxiv.org/pdf/2507.18514#page=5)
treat switching for remote estimation of Markov sources.
[Bedewy, Sun and Shroff, Theorem 1](https://arxiv.org/pdf/1712.10061#page=6)
treat freshness under random transmission times on a given network.
Here the design chooses both the routes and the sites that can retain bits,
before seeing any service signs.

Sole writer **discovery**. Independent checker **review**. Offline round 003.
