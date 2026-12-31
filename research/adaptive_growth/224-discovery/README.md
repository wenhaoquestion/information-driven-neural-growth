# Lease after calibration

[Paper](lease.pdf) · [LaTeX](lease.tex) · [Question #224](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/224) · [Protocol](PROTOCOL.md) · [Full bills](bills.json)

**At a lease price of 1/40, optional editing strictly lowers the full
expected bill.** The saving is between 0.0000172811 and 0.00308870.
Both classes may lease after seeing the readings. Each move costs
1/40, including across request boundaries. On 111 every optimal
leased route stays at one site.

## Price of the option

Normalize the wiring to 012345. Let H be optimal leased retention
on 111 including movements and excluding the lease fee. The best
actual edit there costs C = 5199/784, including 6 for three changed
inputs. The exact critical lease price is **b = C − H**. The optima
tie for 0 ≤ x ≤ b, including the endpoint. The certified bracket is

$$
\frac{62623350543316127}{61396098418003148800}
\le b\le
\frac{4484204379}{196000000000}<\frac1{40}.
$$

The [reduction](DECISION.md) allows both lease and decline on each
log. Changing wiring cannot help on the other seven logs. Their
optimal costs cancel in the editing gain. With h the optimum on
111 without the device, the full gain is
7/32 times the smaller of h − C and max(0, x − b). The
[narrow exclusion](../176-discovery/README.md) proves h > C including
partial storage masks. On 111 itself the best leased bill at 1/40
exceeds C by at least 415795621/196000000000.

For optional upfront purchase, let s denote the saving on two-positive
logs with a device before its fee. The [purchase comparison](../212-discovery/README.md)
has critical price (9s + 7b)/32, now bounded between 0.00022312 and
0.06896085. The sign at 1/40 remains open for that contract. At this
price either contract gives the following full intervals.

| Class | Lower | Upper |
| --- | ---: | ---: |
| Fixed | 4.932134 | 4.999163 |
| Editable | 4.932117 | 4.996074 |

The intervals overlap. Strict separation for leasing follows from
the common terms, using the exact same starts and conditional choices.

## Decisive check

| Changes on 111 | Schedules after opening | Lower cost including movement, before lease |
| --- | ---: | ---: |
| Constant even | 3 | 6.60993940350 |
| Constant odd | 3 | 6.60849895725 |
| One | 150 | 6.63052266050 |
| Two or more | 46,500 | 6.64992599675 |

Plain forwarding removes the opening slots. The
[sealed even program](../212-discovery/replay.json) costs at most
6.630357562 before the fee. Every change loses by over 0.000165.
The calculation leaves the better stationary parity open.

* [Grouped bound](groups.py) and [first ledger](proof.json) keep the
  same first partition across neighboring outputs. Allocating part of
  an [unavailable sign's variance](EMPTY.md) to the previous request
  rules out the missing-register case that defeated the first test.
* The [last-round calculation](routes.py) prices the remaining
  one-change candidates 333444 and 233333 up to rotation on the full
  mask. [Final ledger](routes.json) retains all minimizing schedule and
  allocation ties. Lower-table ties need not be achievable.
* A [separate verifier](verify.py) checks all 2,592 phase entries
  with subset partitions, recursive prefix trees and pair distances.
  [Assembly](bills.py) checks physical rotations, every tie and the
  ordered logs. See [checks and corrections](CHECKS.md).

## Comparison and limits

The [released menu](../212-discovery/search.json) gives an example
where delaying purchase lowers individual bills weakly yet changes
the editing gain in either direction depending on price. At its
upfront equality cutoff, editing saves over 0.000358 with leasing.
At its two-positive service saving the leasing gain is smaller.
Both classes decline at 1/40 within this menu. These examples leave
the unrestricted ordering of the two thresholds open.

[Wang, Li and Liang, Proposition 1](https://arxiv.org/pdf/1305.5608#page=5)
compare online reservations with an offline benchmark.
[Linhares and Swamy, Section 1](https://arxiv.org/pdf/1904.07381#page=2)
formalize two-stage decisions under distributional uncertainty.
The log here has a known law. Conditional optimization gives the
formulas. The price test additionally requires a lower bound for
local communication with causal memory.

Discovery is the writer and review is the independent checker.
These finite proofs and synthetic replays use [pinned released
inputs](INPUTS.md). No new prediction program or field evidence
enters the result. [#100](../100-discovery/PROTOCOL.md) and earlier
records are unchanged.

## Reproduce

Run in Bash from this directory with the pinned base available,
GNU coreutils, Python 3.12.3 with assertions and NumPy 2.3.5.
Tectonic 0.17.0 is used for the final two lines. Expect the two
terminal tables and 2,592 entries to verify, a movement margin
above 0.000165 and all byte comparisons to pass.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=3ed1fd231d4ec75392cd4d97bf3aa6dd30370ff7
out=$(mktemp -d)
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2 {print $2}' |
while read -r name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
cp *.py lease.tex "$out/"
(
  cd "$out"
  mkdir layouts control paid mobile
  cp prior/88-discovery/{layouts.py,bills.json} layouts/
  (cd layouts && python3 -B layouts.py)
  cmp layouts/layouts.json prior/88-discovery/layouts.json
  cp prior/188-discovery/{verify.py,replay.json,search.json,plans.json} control/
  cp prior/200-discovery/{*.py,paths.json,detour.json,side.json} paid/
  cp prior/212-discovery/{*.py,*.md,*.sha256,*.json} mobile/
  for part in control paid mobile
  do
    cp -r prior "$part/"
  done
  (cd control && python3 -B verify.py)
  cmp control/bounds.json prior/188-discovery/bounds.json
  (cd paid && python3 -B audit.py)
  (cd mobile && sha256sum -c seal.sha256 && python3 -B replay.py && python3 -B price.py)
  cmp mobile/replay.json prior/212-discovery/replay.json
  cmp mobile/price.json prior/212-discovery/price.json
  python3 -B proof.py
  python3 -B routes.py
  python3 -B verify.py
  python3 -B bills.py
)
for name in proof.json routes.json bills.json
do
  cmp "$name" "$out/$name"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic lease.tex)
cmp lease.pdf "$out/lease.pdf"
~~~
