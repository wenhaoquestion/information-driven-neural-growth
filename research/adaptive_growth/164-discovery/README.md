# One more bit for the receiver

[Paper](memory.pdf) · [Source](memory.tex) · [Protocol](PROTOCOL.md) · [Issue 164](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/164)

**Both released Joint endings are strictly suboptimal.** On log 111
keep cycle 012345 with all six registers. Each new program reproduces
its own Early or Late prefix through every send, prediction and write
at requests 0 and 1. It also keeps Joint's messages and predictions
at request 2. The improvement comes from changing the writes at 2
and the exchange and estimates at 3.

| Start | Joint bill | New bill | Exact saving |
|---|---:|---:|---:|
| Early | 6.646346692 | 6.645829295 | 74821588899/144611548856320 |
| Late | 6.652379174 | 6.651833565 | 4931335077/9038221803520 |

The [previous lower bounds](../124-discovery/README.md) still cover
all legal continuations from each fixed prefix. Their intervals narrow
by 4.90% and 5.73% respectively.

| Start | Lower endpoint | Achieved upper endpoint | Remaining width |
|---|---:|---:|---:|
| Early | 5202463251021/784000000000 | 96766603098373725800901/14560500850523058995200 | 0.010034332 |
| Late | 1660714821/250000000 | 300603735821463/45191109017600 | 0.008974281 |

Both lower endpoints exceed 5199/784. With the opening free, the
[full-allocation floor](../148-discovery/README.md) is below switching
and the new Early bill remains above it. The unrestricted decision in
[#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100)
remains open.

## What changes in the registers

For a fixed pair of fresh signs the endpoints can agree on one of six
encoder tables. The receiver uses one more bit from its existing
register to distinguish estimates that need exactly the same words.
On [page 5](memory.pdf#page=5), the reply 10 after a first 10
can require estimates 0 or −372/37 in scaled units. The private bit
never selects a prefix book.

[Design](DESIGN.md) · [Table interface](TABLES.md) · [Sealed maps](programs.json) · [Seal commit](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/5603b5567e8b245ed954e3778698467c5fc83c03) · [Design ledger](search.json) · [Direct replay](replay.json)

* [Synthesis](synthesis.py) optimizes the last two requests jointly
  within the class on pages 3–4. Each site may choose any of four
  masks separately in four contexts. Optimizing an isolated edge
  incorrectly gives full reports to one endpoint for free. Minimizing
  over the entire cycle chooses mask 1 everywhere, uniquely among
  mask assignments for either prefix.
* [The rational audit](audit.py) verifies the same restricted optimum
  via 960 strict and 64 equal comparisons per prefix. It checks ties
  over terminal partitions and the two matrices on page 7. Each fixed
  pair of fresh signs requires ten distinct optimal reconstructions
  for Early and nine for Late. A common three-bit label alone can
  realize only eight, within this interface.
* [Replay](replay.py) executes the sealed local tables separately
  from synthesis. It reuses the [released prefix and target scorer](../124-discovery/replay.py).
  It checks the register fingerprints, book selection, capacity and
  exact agreement with all eight design bills. The panel axes are
  request, site, then order 012345 and 014523. Charge their losses
  with weights 1/28 and 27/28, plus 3/4 for storage and 1/40 per
  actual extra bit. Exclude calibration. The experiment is offline.
* Variant 0 reproduces both Joint bills. Variants 1 and 2 use the
  even or odd reference alone on omission. Variant 2 sends fewer
  bits and variant 1 has smaller squared loss than the selected
  variant 3, which uses both. Variant 3 wins at the stated price.

The optimum proved here requires the specified priority masks,
verbatim even relays at two, exact recovery of selected signs,
the stated information sets and register format. All-continuation
optimality is unknown. The feasible improvements apply without
any optimality assumption.

## Reproduce

From this directory in a Git checkout with the pinned release, run
the following in Bash with assertions enabled. Tested with Python
3.12.3, NumPy 2.3.5 and Tectonic 0.17.0. The paper comparison
uses the same TeX bundle. All outputs go to a fresh directory.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=e2f95ad81ee720642aea334b8b6bbd50d3b070d3
out=$(mktemp -d)
mkdir -p "$out"/prior/{100,112,124,148}-discovery
cp PROTOCOL.md "$out/pins.md"
for file in pins.md prior/124-discovery/PROTOCOL.md
do
  sed -n '/^~~~text$/,/^~~~$/p' "$out/$file" | awk 'NF==2 {print $2}' |
  while read -r name
  do
    git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
  done
  (cd "$out/prior" && sed -n '/^~~~text$/,/^~~~$/p' "../$file" | awk 'NF==2' | sha256sum -c --quiet -)
done
cp PROTOCOL.md DESIGN.md TABLES.md seal.sha256 *.py memory.tex "$out/"
(
  cd "$out"
  mkdir release
  cp prior/124-discovery/* release/
  cp -r prior release/
  (
    cd release
    sha256sum -c --quiet seal.sha256
    python3 -B lower.py
    cmp bounds.json prior/124-discovery/bounds.json
    python3 -B boundary.py
    python3 -B crosscheck.py
    python3 -B replay.py
    cmp replay.json prior/124-discovery/replay.json
    mkdir original
    cp prior/100-discovery/* original/
    (cd original && python3 -B replay.py)
    cmp original/bills.json prior/100-discovery/bills.json
    python3 -B audit.py
  )
  python3 -B synthesis.py
  sha256sum -c seal.sha256
  python3 -B replay.py
  python3 -B audit.py
)
for file in programs.json search.json replay.json
do
  cmp "$file" "$out/$file"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic memory.tex)
cmp memory.pdf "$out/memory.pdf"
~~~

For the smallest independent check run **python3 -B audit.py** in
the published directory. It uses only the standard library and
the two local ledgers. The full command above also checks feasibility
and the pinned bounds.

## Related results

[Nayyar, Mahajan and Teneketzis, Theorem 3](https://arxiv.org/pdf/1209.1695#page=19)
give a dynamic program using common information. [Aras, Dutech
and Charpillet, §5.4](https://arxiv.org/pdf/0707.2506#page=11) optimize
decentralized policies over local sequences. [Kaspi and Merhav,
Theorem I](https://arxiv.org/pdf/1108.2881#page=5) fix memory updates
and reproduction functions. [Wood, Linder and Yüksel, Theorem 4](https://arxiv.org/pdf/1606.09135#page=12)
obtain near-optimal finite-memory codes in a stationary setting.
Here the deciding calculation is the number of distinct estimates
compatible with the same two-word exchange under paid local storage.
