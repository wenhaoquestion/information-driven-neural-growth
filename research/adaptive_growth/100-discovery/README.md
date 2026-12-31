# What two bits can buy before a wiring change

[Paper and proof](deadline.pdf) · [TeX](deadline.tex) · [Issue 100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) · [Protocol](PROTOCOL.md) · [Sealed programs](DESIGN.md)

**A paid second bit strictly reduces the benefit of editing.** Whether
it eliminates that benefit remains open at the requested price. Here
the saving is the optimized fixed bill minus the optimized optionally
editable bill over four requests. The first bit of every word is
included. Subsequent bits cost 1/40 each.

| Maximum word length | Certified saving |
|---|---:|
| One bit, reproduced control | At least 21063710359/2198486384640 |
| Two bits, arbitrary causal codes | 0 through 635676999/73400320000 |
| Uncapped, reproduced control | Exactly zero |

The two-bit upper bound is about 0.00866042, strictly below the one-bit
guarantee of 0.009581. The reduction is at least
36141301517/39258685440000. The bounds cover arbitrary randomization,
720 starting layouts and all 64 register allocations.

## What would a tie require?

* **Early variable lengths.** Even if the book can change with shared
  history, requiring a single length within each book on just the
  second and third requests makes editing save at least
  1202009/1468006400. A fixed tie on the decisive log needs at least
  1202009/8028160 expected short words from three-leaf books across
  these requests. Exact unlimited-message accuracy on request two
  alone also precludes a tie.
* **More than relaying.** If on requests two through four every second
  send just relabels the first reception injectively given past state,
  editing saves at least 484893/209715200. This allows a lossy first
  word with lengths 1, 2, 2. A second sender that can discard part
  of the reception or introduce its own current sign escapes this proof.

The two restrictions are tested separately on both classes. The
[lower bound](deadline.pdf#page=5) records when a sign cannot affect
the next deadline because the two possible values produced the same
message. It charges a missing register only once, even if its input was
already ambiguous. The [relay proof](deadline.pdf#page=8) also prices
the loss of a signal needed three hops away.

## Where the gap remains

On 111 from 012345 the best real change costs 5199/784. Retention
lies between 6.583805 and 6.670969, rounded outward. That interval
contains the switch. The seven other logs can use the same optimal
retention programs in both classes. Switching the two named cycles
gives the symmetric comparison. The other 718 starts lose even with
unlimited communication.

| Program on 111 | Loss | Registers | Editing | Expected second bits | Bit cost | Total |
|---|---:|---:|---:|---:|---:|---:|
| Early | 5.594088 | 3/4 | 0 | 13389/1024 | 13389/40960 | 6.670968 |
| Late | 5.538158 | 3/4 | 0 | 15825/1024 | 3165/8192 | 6.674510 |
| Switch | 495/784 | 0 | 6 | 0 | 0 | 6.631378 |

Decimals are rounded. Conditional bills exclude 3/16 calibration.
All programs send 48 mandatory bits. Early and Late change which signs
receive priority and combine two signs in the final round. Neither beats
the switch. At a lower price Early proves a tie through
1537603667/69979840000. At 23/500 or above editing strictly saves with
any legal two-bit code. The exact transition remains unknown.

## Reproduce

Run in this directory with assertions enabled. Verified with Python
3.12.3, NumPy 2.3.5 and one CPU thread. The new checks run without
external data.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
cp *.py PROTOCOL.md DESIGN.md seal.sha256 "$out/"
(
  cd "$out"
  python3 -B replay.py
  python3 -B bound.py
  python3 -B relay.py
  python3 -B paths.py
)
for f in bills.json bound.json relay.json
do
  cmp "$f" "$out/$f"
done
~~~

Continue in the same shell for the two released controls. This uses the
pinned Git objects from the baseline checkout. Only the new temporary
directory receives generated outputs.

~~~sh
base=361036c38043250cf9819783d4a91144fa58cf5f
for n in 64 88
do
  d=research/adaptive_growth/$n-discovery
  files="PROTOCOL.md DESIGN.md seal.sha256 replay.py"
  if test "$n" = 64
  then
    files="$files rules.json screen.py certificate.py audit.py"
  else
    files="$files layouts.py"
  fi
  mkdir "$out/$n"
  for f in $files
  do
    git show "$base:$d/$f" > "$out/$n/$f"
  done
done
(
  cd "$out/64"
  python3 -B replay.py
  python3 -B screen.py
  python3 -B certificate.py
  python3 -B audit.py
)
(
  cd "$out/88"
  python3 -B replay.py
  python3 -B layouts.py
)
for path in 64/certificate.json 88/bills.json 88/layouts.json
do
  git show "$base:research/adaptive_growth/${path%/*}-discovery/${path#*/}" | cmp - "$out/$path"
done
(cd "$out" && python3 -B verify.py)
cmp comparison.json "$out/comparison.json"
~~~

Optional rebuild with Tectonic 0.17.0 in the same shell

~~~sh
cp deadline.tex "$out/"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic deadline.tex)
cmp deadline.pdf "$out/deadline.pdf"
~~~

## Evidence and scope

* [replay.py](replay.py) checks the [program seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/eb2dced8073d83b2581e3bdf86bd424678026e3e),
  262,144 prefixes and four final flip combinations per output.
  [Component bills](bills.json) include loss above the unlimited mean.
* [bound.py](bound.py) prices the local partitions, then works backward
  through three requests. In [bound.json](bound.json) each stage triple
  gives the averaged intercept and the two slopes on the full mask.
  Storage arrays are indexed by mask with bit i equipping site i.
  [relay.py](relay.py) checks the [injective relay restriction](relay.json).
* [paths.py](paths.py) deletes each relevant send, checks graph
  dependencies, verifies the partition generator against all labeled
  functions through eight inputs and checks Kraft lengths independently.
* [verify.py](verify.py) derives the two programs' losses and charges
  again by moments and combines the [controls and bounds](comparison.json).
  The [one-bit](../64-discovery/README.md) and
  [uncapped](../88-discovery/README.md) controls are checked at
  [361036c3](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/361036c38043250cf9819783d4a91144fa58cf5f).
* [Baer](https://arxiv.org/pdf/cs/0701012) treats bounded lengths once
  symbols are fixed. [Kaspi and Merhav, Theorem I](https://arxiv.org/pdf/1108.2881#page=5)
  assume a specified decoder and shared state in their encoder reduction.
  Here the sender can lack part of the receiver's state. [Section 8](deadline.pdf#page=9)
  compares these results and describes the unresolved coupling.

Offline finite proof with free local work, no service feedback and an
assumed tariff. No hardware, training or prospective evaluation claim.

Round 007 · Sole writer **discovery** · Independent checker **review**
