# When two changes hide a sign

[Paper](plain.pdf) · [LaTeX](plain.tex) · [Protocol](PROTOCOL.md) · [Opening reduction](REDUCTION.md) · [Issue 176](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/176)

**No legal continuation from plain request zero can match switching.**
On log 111 with cycle 012345 and all six registers, the conditional
retention cost exceeds 5199/784 by at least **6193569/78400000000**.
This covers arbitrary first and second words, predictions and updates
from request one onward, including lossy relays and shared coins.
The plain opening itself is without loss. It delivers all three
reachable signs for free, and a site can reconstruct any earlier
choice of register from those signs.

| Conditional comparison | Bill |
|---|---:|
| [Previous free-opening floor](../148-discovery/README.md) | 6.625523499375 |
| Common books with the parity case priced like other cases | 6.629588732625 |
| Switching with three changed inputs | 6.631377551020… |
| **New retention floor** | **6.631456550625** |
| [Improved Early](../164-discovery/README.md) | 6.645829294731… |
| [Improved Late](../164-discovery/README.md) | 6.651833565411… |

The remaining interval is
[10610330481/1600000000, 96766603098373725800901/14560500850523058995200],
of width about 0.014372744. The optimum program remains unknown.
The computation uses the original 24 squared errors, 3/4 storage,
and 1/40 per actual extra bit. Both classes omit common calibration.

## Why the sign changes

On [page 8](plain.pdf#page=8), a relay can encode the parity of an
initial fair sign and a later sign. Changing either alone changes its
word. Yet when both change, the same word reaches a receiver that
lacks both inputs. Under the timing rules no other route can supply
the missing sign in time. Its conditional variance stays at 7/16.
The proof charges that loss **in place of** the ordinary odd bound.
It pays for any displaced transfer across the two histories.

* [Pages 4–5](plain.pdf#page=4) price the last two words that can
  carry an older sum and the cost of merging histories that differ
  on both inputs. [Pages 6–9](plain.pdf#page=6) check all resulting
  charges. A candidate charge of 0.0511 for one lost sign fails.
  The final certificate uses 0.0507 in that context.
* [Integer certificate](floor.py) and [entries](floor.json) use
  billionths for local minima and fractions for global bills.
  Prices were explored with finite searches and a linear program.
  Verification requires no solver. Both minimizing outer triples are
  recorded by sign context. They are relaxed minima, with no claim
  that a circuit implements them.
* [Rational audit](audit.py) uses the earlier independent verifier's
  labeled maps and pairwise loss formula. It reconstructs local
  margins and outer minima without importing the integer certificate.
  [The appendix](plain.pdf#page=12) shows how the transfers cancel.
  Replaying the sealed [local programs](../164-discovery/programs.json)
  checks both target orders and all eight variants. No new predictions
  or field observations enter the calculation.

## Scope of the structural conclusion

For [the original two-bit question](../100-discovery/PROTOCOL.md),
two additional ingredients are necessary. The [proper allocation
bound](../112-discovery/README.md) is 6.632333971. The [layout
reduction](../100-discovery/deadline.tex) excludes the other 718 starts
and lets the other seven logs cancel. [The scope check](scope.py)
recomputes the comparison over 720 permutations, 64 masks and all
edits. Combining those premises with the new result, the saving
from optional editing is between **6193569/358400000000** and
**30060660943078956243/9508898514627303833600**.
[Page 10](plain.pdf#page=10) gives the derivation. This consequence
uses the specified calibration, topology, horizon, clearing rule and
charges. Earlier results and the [original issue](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100)
are preserved.

[Kaspi and Merhav, Theorem I](https://arxiv.org/pdf/1108.2881#page=5)
fix memory updates and reproductions. [Nayyar, Mahajan and Teneketzis,
Theorem 3](https://arxiv.org/pdf/1209.1695#page=19) optimize prescriptions
based on common information. [Yüksel and Saldi, Theorem 2.3](https://arxiv.org/pdf/1609.07685#page=11)
treat randomization in sequential teams. Here the additional constraints
come from the actual histories at both endpoints when a book is chosen.

## Reproduce

Run here with the pinned Git base present, Python 3.12.3 with
assertions, NumPy 2.3.5 for the archived replay and Tectonic 0.17.0
for the last two lines. The inputs are extracted by SHA and checked
against the nested manifests. The separate pin for the published
missing-register prices supports only the scope check. All writes
go to a fresh temporary directory.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=b56d8452b8ac32de984b550d8690f193e11723b2
out=$(mktemp -d)
for n in 100 112 124 136 148 164
do
  mkdir -p "$out/prior/$n-discovery"
done
cp PROTOCOL.md "$out/pins.md"
for file in pins.md prior/148-discovery/PROTOCOL.md prior/136-discovery/PROTOCOL.md prior/164-discovery/PROTOCOL.md prior/124-discovery/PROTOCOL.md
do
  sed -n '/^~~~text$/,/^~~~$/p' "$out/$file" | awk 'NF==2 {print $2}' |
  while read -r name
  do
    git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
  done
  (cd "$out/prior" && sed -n '/^~~~text$/,/^~~~$/p' "../$file" | awk 'NF==2' | sha256sum -c --quiet -)
done
git show "$base:research/adaptive_growth/112-discovery/missing.txt" > "$out/prior/112-discovery/missing.txt"
cp floor.py audit.py scope.py plain.tex "$out/"
(
  cd "$out"
  echo '893df80a15aeea9d62246b3903e7a4d9440fae9bf627c453f2c00389ce9542b8  prior/112-discovery/missing.txt' | sha256sum -c -
  mkdir partial endings
  cp prior/112-discovery/certify.py prior/112-discovery/*.txt partial/
  (cd partial && python3 -B certify.py)
  cmp partial/lower.json prior/112-discovery/lower.json
  cp prior/136-discovery/PROTOCOL.md prior/136-discovery/certify.py prior/136-discovery/verify.py .
  cp prior/148-discovery/certificate.py .
  python3 -B certify.py
  cmp bound.json prior/136-discovery/bound.json
  python3 -B certificate.py
  cmp certificate.json prior/148-discovery/certificate.json
  cp prior/164-discovery/* endings/
  cp -r prior endings/
  (
    cd endings
    sha256sum -c --quiet seal.sha256
    python3 -B replay.py
    python3 -B audit.py
  )
  cmp endings/replay.json prior/164-discovery/replay.json
  python3 -B floor.py
  python3 -B audit.py
  python3 -B scope.py
)
cmp floor.json "$out/floor.json"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic plain.tex)
cmp plain.pdf "$out/plain.pdf"
~~~
