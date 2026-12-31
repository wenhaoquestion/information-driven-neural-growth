# What survives two hops?

[Paper and proof](views.pdf) · [TeX](views.tex) · [Issue #136](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/136) · [Frozen protocol](PROTOCOL.md)

**Every six-register start on 012345 costs at least 6.624631299375
over four requests on log 111.** This releases both complete opening
requests, including messages and all register writes. It allows
randomization, lossy relays and correlated omissions that depend on
the signs. It closes 45.5% of the shortfall from the [previous
lower bound](../112-discovery/memory.pdf) to switching.

| Conditional comparison | Exact bill | Approximate |
|---|---:|---:|
| Previous lower bound | 5295198137/800000000 | 6.618998 |
| New lower bound | 10599410079/1600000000 | 6.624631 |
| Change to 014523 | 5199/784 | 6.631378 |
| Best released retention program | 196478155573051089/29561827675340800 | 6.646347 |

The lower bound still falls short by **528906129/78400000000**.
It neither proves the need for an edit nor exhibits a tie.
The [partial allocation result](../112-discovery/README.md) and
[both fixed-start exclusions](../124-discovery/README.md) stand.
The comparison in [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100)
remains open.

## How much does the second word tell the next site?

Pair histories by reversing an older sign and its next sample while
keeping the flip fixed. The pair has equal probabilities. If the first
word coincides, the site two hops away cannot distinguish the sign.
The immediate neighbor can still learn it through the second word.
The [opening inequality](views.pdf#page=6) tests both words and charges
only the uncertainty that survives the relevant comparisons.

* With agreement for either value of a neighboring fresh sign, give
  the source flip to the next calculation. The older input then has
  equal sign probabilities. This pays 0.025 per unit of event mass.
* With agreement only on the neighbor's repeat, split weights (7,1)
  into (6,0) and (1,1). The first component permits the same disclosure.
  The second grants the original reference. Keep the adjacent odd
  account on the original law and pay 0.016 per unit of event mass.
* Exclude overlapping reservations and reduce the first blocked-route
  charge to seven eighths. See [Sections 3–7](views.pdf#page=4) and
  the [certificate design](METHOD.md). Granting the older sign
  throughout the odd opening and removing the event charges at these
  prices gives only 6.618319617375.

These prices are accounting terms in a lower proof. The only actual
fees in retention are 3/4 for six registers and 1/40 per second bit.
The bill includes squared losses at all 24 outputs and excludes common
calibration. The proof grants extra history and can select incompatible
tables on different disclosed groups. Its minima need not be feasible.

## Reproduce

Run from this folder in a Git checkout with the base below. Tested
with Python 3.12.3 and assertions enabled. The lower proof needs only
the standard library. The archived replays use NumPy 2.3.5. The last
two optional lines use Tectonic 0.17.0. Output goes to a new directory.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=9d402dc4744f70216e13f68ecab038116e1a69e5
out=$(mktemp -d)
mkdir -p "$out/prior/100-discovery" "$out/prior/112-discovery" "$out/prior/124-discovery"
sed -n '/^~~~text$/,/^~~~$/p' PROTOCOL.md | awk 'NF==2 {print $2}' |
while read -r name
do
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
cp PROTOCOL.md *.py views.tex "$out/"
(
  cd "$out"
  python3 -B certify.py
  python3 -B verify.py
  mkdir original continuations
  cp prior/100-discovery/* original/
  cp prior/124-discovery/* continuations/
  cp -r prior continuations/
  (cd original && python3 -B replay.py)
  cmp original/bills.json prior/100-discovery/bills.json
  (cd continuations && python3 -B replay.py)
  cmp continuations/replay.json prior/124-discovery/replay.json
  python3 -B controls.py
)
cmp bound.json "$out/bound.json"
cmp controls.json "$out/controls.json"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic views.tex)
cmp views.pdf "$out/views.pdf"
~~~

[certify.py](certify.py) checks all input hashes, reuses the pinned
paired calculation and writes [bound.json](bound.json). The decisive
checks compare each coupled cost with the ordinary average over the two
reference signs. In billionths the smallest margins are 25,950,696 and
16,557,825 before the charges of 25,000,000 and 16,000,000.

[verify.py](verify.py) independently enumerates labeled maps and
minimizes exact rational costs using pairwise differences. It checks
the rounded entries and both event margins without importing either
certificate implementation. An initial development check missed the
first incoming word's fee on a fresh change. The final calculation
counts that fee on both branches. The opening entry is 93,951,824
in billionths per site pair.

[controls.py](controls.py) rebuilds 4,096 histories per opening.
In [controls.json](controls.json) each row lists the immediate
register, second register and joint observation in order. For an
Early even origin their mean conditional variances are 2/9,
3235/21344 and 3235/21344. The collision test gives 1/8 for all
three. Late retains the sign exactly. Both [original schedules](../100-discovery/bills.json)
and the [four subsequent programs](../124-discovery/replay.json)
reproduce byte for byte. No new predictions or held data enter this
offline proof.

## Closest results

[Kaspi and Merhav, Theorem 1](https://arxiv.org/pdf/1301.0079#page=9)
convexify scalar zero-delay costs with decoder side information.
[Santi, Soleymani and Gündüz, Section II](https://arxiv.org/pdf/2401.17999#page=2)
account for information conveyed by a decision to withhold a transmission.
Here every word is mandatory. The two downstream histories can differ,
so the test uses equality of the actual words available along each path.
