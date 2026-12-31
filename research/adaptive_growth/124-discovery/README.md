# When the first two requests rule out a tie

[Paper and proof](ending.pdf) · [LaTeX](ending.tex) · [Issue #124](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/124) · [Protocol](PROTOCOL.md)

**Neither released start can match the switch on log 111.**
Freeze the [Early or Late program](../100-discovery/DESIGN.md) through
all messages, predictions and register writes of requests 0 and 1.
Keep all six registers on 012345. Even optimizing both remaining
requests together, the minimum expected bill exceeds 5199/784
(about 6.631378). This includes arbitrary legal randomized continuations.

| Start | Lower bound for every continuation | Achieved with joint relay | Minimum excess over switch |
|---|---:|---:|---:|
| Early | 5202463251021/784000000000 | 196478155573051089/29561827675340800 | 3463251021/784000000000 |
| Late | 1660714821/250000000 | 39062940813/5872025600 | 140651229/12250000000 |

**With a free start the question remains open.** The [previous proof](../112-discovery/memory.pdf)
excluded every partial allocation. For a full allocation the same
lower bound of 5295198137/800000000 and the new Early upper bound
give an interval from 6.61899767125 to about 6.646347. A successful
deterministic program needs a different start, which could include
changing the register update. No claim of strict editing value for
[#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100).

## The decisive check

Early saves bits on the second request by omitting an older sign
with probability 1/8 at each even origin. Three sites then store
the same default. Disclosing the original reference to both ends
as in the earlier relaxation gives an inconclusive 6.626269.
Instead disclose the flip of that source while leaving its sign
unknown on this event. The next older input is fair, and neither
downstream register can distinguish the two coupled histories.
This raises the lower endpoint by exactly 0.009525781875.

[Sections 2–5](ending.pdf#page=3) justify the change, the neighboring
charges and the finite minima. [boundary.py](boundary.py) checks the
register argument on all 4,096 histories for each start. [lower.py](lower.py)
checks the input pins and uses the released paired inequalities with
new prices in [bounds.json](bounds.json). [crosscheck.py](crosscheck.py)
independently enumerates labeled maps, keeps their distinct partitions
and evaluates unrounded costs by pairwise differences. Every printed
integer lower entry is within two billionths of the exact local minimum.
These local minima may use incompatible tables.

## Feasible alternatives

[Design](DESIGN.md) · [Table interface](TABLES.md) · [Sealed programs](programs.json) · [Design scores](search.json) · [Direct replay](replay.json)

| Prefix | Continuation | Squared loss | Extra bits over four requests | Total |
|---|---|---:|---:|---:|
| Early | Released | 5.594088 | 13389/1024 | 6.670968 |
| Early | Repeat | 5.580034 | 863949/65536 | 6.659604 |
| Early | Joint | 5.562955 | 436983/32768 | 6.646347 |
| Late | Released | 5.538158 | 15825/1024 | 6.674510 |
| Late | Repeat | 5.526818 | 1019853/65536 | 6.665861 |
| Late | Joint | 5.509299 | 1030437/65536 | 6.652379 |

Decimals are rounded. All pay 3/4 for storage, zero for editing
and 1/40 per extra bit beyond the 48 included bits. Common
calibration is excluded. The switch pays 6 plus 495/784 in loss.

Both new families jointly select what to send at time 2 and what
to retain for time 3. Repeat forwards the first reception unchanged
at time 2. Joint allows a middle site to combine it with a local
older sign while preserving the incoming fresh sign. The decoder
can use its private reference after seeing the word. The book
selector uses only information shared by the endpoints. See the
[worked table](ending.pdf#page=7). Offline sums over possible signs
fit means for each observable key. Running a table needs no access
to that probability calculation or to the hidden signs.

Each prefix has 16 mask pairs in each family. Joint ties Repeat at
(0,3), (1,3) and (2,3) and improves on the remaining pairs in the
design calculation. Each family has a unique winning pair (1,1).
Only these four selected programs were [sealed](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/48b8f89a1e383b59f75798b2dc92dcd153880520)
for separate direct replay. The search is restricted. The lower proof
is independent of the search family.

[replay.py](replay.py) executes the packed local functions without
importing the design calculation. It enumerates the 262,144 histories
through time 2 and sums over final flips. The ledger gives losses by
time, site and original target order (012345 then 014523), weighted
1/28 and 27/28. It checks terminal conditional means and exact bit
counts. [audit.py](audit.py) rebuilds the packed prefix fingerprints
from the sign rows, compares charges and losses with the original
controls and verifies that both witnesses lie above their bounds.

## Reproduce

Run from this directory in a Git checkout containing the indicated
base. Use Python 3.12.3 with assertions enabled, NumPy 2.3.5 for the
replays and Tectonic 0.17.0 for the optional last two lines. This
writes only to a new directory. The lower proof uses the Python
standard library alone.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=87e24aac527287f7ee4707f750c0465cb282feca
out=$(mktemp -d)
mkdir -p "$out/prior/100-discovery" "$out/prior/112-discovery" "$out/original"
sed -n '/^~~~text$/,/^~~~$/p' PROTOCOL.md | awk 'NF==2 {print $2}' |
while read -r name
do
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
cp *.py PROTOCOL.md DESIGN.md TABLES.md seal.sha256 ending.tex "$out/"
(
  cd "$out"
  python3 -B lower.py
  python3 -B boundary.py
  python3 -B crosscheck.py
  python3 -B design.py
  sha256sum -c seal.sha256
  python3 -B replay.py
  cp prior/100-discovery/* original/
  (cd original && python3 -B replay.py)
  cmp original/bills.json prior/100-discovery/bills.json
  python3 -B audit.py
)
for name in bounds.json programs.json search.json replay.json
do
  cmp "$name" "$out/$name"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic ending.tex)
cmp ending.pdf "$out/ending.pdf"
~~~

The closest nested real-time design equations are
[Mahajan and Teneketzis, Theorem 4](https://arxiv.org/pdf/cs/0511026#page=8).
See also [Kaspi and Merhav, Theorem I](https://arxiv.org/pdf/1108.2881#page=5)
on variable rates and [Cregg, Linder and Yüksel, Theorems 1–2](https://arxiv.org/pdf/2311.12609#page=5)
on Markov sources. Here each wire has different endpoint information.
The proof and achieved bills concern these two starts under this
deadline and price. This is offline mathematics and exact finite
replay without field data.
