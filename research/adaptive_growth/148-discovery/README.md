# One relay rule for the same view

[Paper](relay.pdf) · [Source](relay.tex) · [Frozen protocol](PROTOCOL.md) · [Method and correction](METHOD.md) · [Certificate](certificate.json) · [Issue 148](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/148)

After log 111, a relay on cycle 012345 sometimes has to use the same
reply in two contexts that look different to an analyst. Enforcing two
necessary consequences raises the lower certificate by **0.0008922**,
or **13.225%** of the gap from the [released bound](../136-discovery/README.md)
to switching. There is no proof that switching wins.

| Quantity | Exact value |
|---|---:|
| Published lower bound | 10599410079/1600000000 |
| New lower bound for all six registers | 10600837599/1600000000 |
| Shortfall from 5199/784 | 458957649/78400000000 |
| Best released retention bill | 196478155573051089/29561827675340800 |

This offline inequality keeps all openings, the [original costs and target
weights](../100-discovery/PROTOCOL.md), and the [other relaxations](../136-discovery/METHOD.md).
It does not price every equality or produce a retention program. The
[partial allocation result](../112-discovery/README.md) and [fixed-start
bounds](../124-discovery/README.md) retain their own domains. The general
[question](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100)
remains open.

## How to challenge the result

* On page 5 the common first book control can reply 0 and 11 to the
  same received 0 by consulting an unavailable sign. For every second
  partition, [the audit](audit.py) matches first cells across sign
  values inside each second cell. This checks the positive margin
  against all choices of labels, including ties.
* On page 6 a repeat row appears in two parts of an expectation.
  Force only its second length to agree. The audit recomputes the
  weights from the joint law of the reference and its successor.
  The earlier equal weighting of transitions is withdrawn in
  [the correction](METHOD.md#correction-to-the-overlap-check).
* On pages 7–8 check the disjoint charges and minimize over all
  openings again. The overlap test alone leaves the old floor intact.
  Lost sign alone adds 0.000560415. Reduced prices using only the
  local increments give 0.000741255. The joint calculation uses
  slack available above the released lower entries as well.
  Its opening minimum is 94249224 billionths for either orientation
  with two tied triples per orientation. The increase of 4461/5000000
  compares downward-rounded certificates. Subtracting unrounded
  opening minima gives 2148822997/2408448000000 after scaling.
* Replaying the six published bills checks both starts. All preserve
  the fresh sign at request one. The stronger opening inequality holds
  for each. No new predictions or field outcomes are used.

The [integer calculation](certificate.py) writes the margins in
**routes** and **overlap** and all minimizing opening triples in
**tests**. Prices and local entries are in billionths. Global fractions
use actual bill units. The rational audit uses the earlier verifier for
labeled maps and exact pairwise losses. It checks the local floors,
ties and global arithmetic without importing the integer calculation.

## Reproduce

Run in this directory with the pinned base available in Git. Tested
with Python 3.12.3, NumPy 2.3.5 for the archived replays, and Tectonic
0.17.0 for the PDF. Keep assertions enabled. The two manifests below
pin the inputs. All writes go to a new temporary directory. The final
two lines check the paper with the same TeX bundle.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=82862b189820e440597a250b934ab08bf0d73db7
out=$(mktemp -d)
for n in 100 112 124 136
do
  mkdir -p "$out/prior/$n-discovery"
done
cp PROTOCOL.md "$out/new.md"
for file in new.md prior/136-discovery/PROTOCOL.md
do
  sed -n '/^~~~text$/,/^~~~$/p' "$out/$file" | awk 'NF==2 {print $2}' |
  while read -r name
  do
    git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
  done
  (cd "$out/prior" && sed -n '/^~~~text$/,/^~~~$/p' "../$file" | awk 'NF==2' | sha256sum -c - --quiet)
done
cp certificate.py audit.py relay.tex "$out/"
(
  cd "$out"
  cp prior/136-discovery/*.py prior/136-discovery/PROTOCOL.md .
  python3 -B certify.py
  cmp bound.json prior/136-discovery/bound.json
  python3 -B verify.py
  python3 -B certificate.py
  mkdir original continuations
  cp prior/100-discovery/* original/
  cp prior/124-discovery/* continuations/
  cp -r prior continuations/
  (cd original && python3 -B replay.py)
  cmp original/bills.json prior/100-discovery/bills.json
  (cd continuations && python3 -B replay.py)
  cmp continuations/replay.json prior/124-discovery/replay.json
  python3 -B controls.py
  cmp controls.json prior/136-discovery/controls.json
  python3 -B audit.py
)
cmp certificate.json "$out/certificate.json"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic relay.tex)
cmp relay.pdf "$out/relay.pdf"
~~~

The closest general result is [Yüksel and Saldi, Theorem 2.3](https://arxiv.org/pdf/1609.07685#page=11)
on deterministic policies and mixtures in team problems. [Dhingra
and Kulkarni, page 3](https://arxiv.org/pdf/2402.16862#page=3) distinguish
independent shared randomness from informative coordination. Fixing
coins is sufficient here. The quantitative step is the consistency
cost of a lost reference and a duplicated history under the same book
and transmission charges.
