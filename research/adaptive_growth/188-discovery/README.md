# Two longer ports suffice · #188

[Paper](ports.pdf) · [TeX](ports.tex) · [Exact bounds](bounds.json) ·
[Protocol](PROTOCOL.md) · [Reproduce](#reproduce)

In the [six-site experiment](../100-discovery/PROTOCOL.md), the minimum
number of permanent receiver upgrades that eliminates the benefit of
rewiring is **one or two**. Both classes choose their own starting
permutation and receiver set before the readings. An upgrade raises
the incoming maximum word length from two to three bits. Every bit
after the first still costs 1/40.

| Upgrades | Proven bounds on the optimized saving from allowing an edit |
| --- | --- |
| 0 | At least 6193569/358400000000 by the [two-bit exclusion](../176-discovery/README.md) and at most 0.003089 |
| 1 | Between 0 and 13765165712996133/280667878482300108800, less than 0.00005 |
| 2 through 6 | Exactly 0 |

## The decisive comparison

Start on 012345. On 111 the best actual change costs 5199/784.
The [placement argument](PLACEMENT.md) shows why it suffices to beat
this price **for every placement**. It uses the other seven logs and
excludes the other starts up to symmetry. It allows both optimizers to
choose different placements. The [verifier](verify.py) works backwards
over all 720 permutations and 64 register masks, checking against the
[forward calculation](../88-discovery/layouts.py). Free unlimited
messages still give valid lower bounds for each receiver set.

* **One port first.** On 111 an even receiver achieves 6.630357562,
  below the switch. Our best odd example costs 6.631601754, above it.
  These are feasible bills rounded to nine places. For a strict overall
  saving the *optimal* odd bill would have to exceed the switch and
  odd retention would have to save more than 0.00079332 over even
  retention on logs with two ones. [Page 6](ports.pdf#page=6) gives
  the exact necessary and sufficient test. The odd case remains open.
* **Any two ports.** Take the [released improved Early program](../164-discovery/README.md).
  Each selected receiver gets one complete report of odd origin at
  request one. Change its four lengths from 2,2,2,2 to 1,2,3,3 on
  masses 7,7,1,1 over 16. Each saves 1/128 with every prediction
  unchanged. Two save enough even when the same report crosses both
  ports. [Page 7](ports.pdf#page=7) proves this pathwise and bounds the
  improvement possible by this substitution alone. [recode.py](recode.py)
  checks both hops for all 64 subsets on both eligible base programs.
* **If maximum accuracy is required** on 111 with that start, even
  five ports fall short. The [exact restricted optimum](ports.pdf#page=8)
  is 6357/1024 plus (36 − 51k/16)/40, where k counts upgrades.
  [full.py](full.py) checks attainment. The six-port
  [Tail](../88-discovery/DESIGN.md) control beats Full at the stated
  price. Allowing some error changes the economic value of an extra bit.

The proof gives equality of optimized expected bills for two or more
ports without identifying their common value. The result is specific
to this timing, source law, loss and actual-length fee. [Reserved
bandwidth](../76-discovery/README.md) has different costs. This is
offline mathematics with exact finite examples. The original
[issue](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100)
and earlier results are unchanged.

## Evidence

[Design](DESIGN.md) and [table format](TABLES.md) specify the local
policies. [design.py](design.py) compares 27 triples per case.
[search.json](search.json) retains all costs and ties, including
unsuccessful choices. The proposed wide terminal packing for two
rules needed nine labels in one context, so those rules use the
two-bit terminal fallback. No optimality over other packings is claimed.
[plans.json](plans.json) contains the selected maps. Each case has
one best triple within this search. The new zero-port rule also
improves the prior Early bill.

[replay.py](replay.py) evaluates the two original orders from local
states on 262144 prefixes, integrating the last flips. It checks
the books, word lengths, decoded bits and six-bit writes.
[replay.json](replay.json) includes each loss and expected extra
length. The [verifier](verify.py) recomputes the bills, checks the
Early and Late controls, and bounds the difference of the two minima.

* [Main seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/3a931102b5972f7561e411a68f83bb89a9474977) preceded direct replay.
* [Full control](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/524c19528bd674d294f6d29b65b5998f47403159) and [recoding control](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/37a0763a86f5b25ddc3b3a0c8bad612c3aea6db8) each preceded their own checks.

[Huang, Tan, Yang and Guang, Sections II–III](https://arxiv.org/pdf/1501.01084#page=6)
motivate fixing the side inputs before counting distinguishable
messages. [Kaspi and Merhav, Theorem 1](https://arxiv.org/pdf/1301.0079#page=9)
give a zero-delay comparison using scalar partitions with decoder
side information. Our two-hop problem also requires compatible
books and paid local memory across requests.

## Reproduce

Run the block here in Bash with Git history through the pinned
base, GNU coreutils, Python 3.12.3 with assertions, NumPy 2.3.5
and Tectonic 0.17.0 for the last two lines. It verifies the
[initial pins](PROTOCOL.md) and [additional inputs](INPUTS.md),
rebuilds the earlier calculations in separate directories, then
recreates the sealed designs and compares the new ledgers and PDF
byte for byte. Expect coverage 3/6 for one port, 15/15 for two
and complete coverage at every larger size. All outputs go to a
fresh temporary directory.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=ef42da8a78ba18c261ada223a4d69506d3b6943f
out=$(mktemp -d)
for spec in PROTOCOL.md INPUTS.md
do
  sed -n '/^~~~text$/,/^~~~$/p' "$spec" | awk 'NF==2 {print $2}' |
  while read -r name
  do
    mkdir -p "$out/prior/$(dirname "$name")"
    git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
  done
  sed -n '/^~~~text$/,/^~~~$/p' "$spec" | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
done
cp *.md *.sha256 plans.json search.json *.py ports.tex "$out/"
(
  cd "$out"
  sha256sum -c seal.sha256
  sha256sum -c full.sha256
  sha256sum -c recode.sha256
  mkdir full_old partial endings boundary
  cp prior/88-discovery/*.md prior/88-discovery/*.py prior/88-discovery/seal.sha256 full_old/
  (cd full_old && sha256sum -c --quiet seal.sha256 && python3 -B replay.py && python3 -B layouts.py)
  cmp full_old/bills.json prior/88-discovery/bills.json
  cmp full_old/layouts.json prior/88-discovery/layouts.json
  cp prior/112-discovery/*.txt prior/112-discovery/certify.py partial/
  (cd partial && python3 -B certify.py)
  cmp partial/lower.json prior/112-discovery/lower.json
  cp prior/164-discovery/{*.md,*.py,seal.sha256,programs.json,search.json} endings/
  cp -r prior endings/
  (cd endings && sha256sum -c --quiet seal.sha256 && python3 -B replay.py && python3 -B audit.py)
  cmp endings/replay.json prior/164-discovery/replay.json
  cp prior/136-discovery/{PROTOCOL.md,certify.py,verify.py} boundary/
  cp prior/148-discovery/certificate.py prior/176-discovery/*.py boundary/
  cp -r prior boundary/
  (
    cd boundary
    python3 -B certify.py
    cmp bound.json prior/136-discovery/bound.json
    python3 -B certificate.py
    cmp certificate.json prior/148-discovery/certificate.json
    python3 -B floor.py
    cmp floor.json prior/176-discovery/floor.json
    python3 -B audit.py
    python3 -B scope.py
  )
  python3 -B design.py
  sha256sum -c seal.sha256
  python3 -B replay.py
  python3 -B recode.py
  python3 -B verify.py
  python3 -B full.py
)
for f in replay.json bounds.json
do
  cmp "$f" "$out/$f"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic ports.tex)
cmp ports.pdf "$out/ports.pdf"
~~~
