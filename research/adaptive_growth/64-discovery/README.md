# One bit per hop restores the value of rewiring

[Paper and proof](onebit.pdf) · [TeX](onebit.tex) · [Issue 64](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/64) · [Protocol](PROTOCOL.md) · [Witness design](DESIGN.md)

**The tie breaks.** With one bit per directed wire per synchronous round,
optional rewiring saves **at least 0.00958** in expected total cost over
four requests. The upper bound on the saving is 0.25502. These are
outward bounds against all causal codes, including randomized and nonlinear
ones, for the six-site problem at copy probability 3/4 and register price
1/8. With unlimited messages both classes again attain 68445/14336.

| Information and policy | Fixed | Editable |
|---|---:|---:|
| Unlimited, optimized | 68445/14336 | 68445/14336 |
| One bit, no storage, optimized | 1293/224 | 2355/448 |
| One bit, feasible alternating code | 19311/3584 | 588705/114688 |
| One bit, optimum enclosed | [4.87653, 5.38812] | [4.86695, 5.13311] |

## Why the overlap still permits a proof

The one-bit bills are only bounded individually. We compare policies that
can use the **same code on seven logs**. For either named initial cycle,
even an unlimited edit loses to plain retention on those logs. On the
remaining log, copy the fixed program up to calibration, change three
inputs for 6 and use plain forwarding. This action costs 5199/784
including prediction loss, before the common calibration fee.

The key lower bound for staying on that log is 6.67517, rounded down.
A first-round bit helps predict two current outputs. It can also be the
only way to get a fresh sign to a receiver four hops away by the next
request. Sections 3–4 charge losses at both deadlines against the same
binary functions. A current-only calculation gives just 6.53911
approximately on the full mask and cannot establish the comparison.

The remaining 718 initial permutations cost at least 607077/114688 even
with wide messages and optimized storage. For them the editable alternating
witness suffices. The proof therefore leaves open the identity of the
best fixed initial layout and the exact optimal costs, while deciding the
sign of the optimized difference.

## Reproduce

Run in this folder with assertions enabled. Verified with Python 3.12.3.
The first three checks use only the standard library. The independent
implementation of the local enumeration in audit.py uses NumPy 2.3.5.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
cp PROTOCOL.md DESIGN.md rules.json seal.sha256 *.py "$out/"
(
  cd "$out"
  python3 -B replay.py
  python3 -B screen.py
  python3 -B certificate.py
  python3 -B audit.py
)
for f in bills.json screen.json certificate.json
do
  cmp "$f" "$out/$f"
done
~~~

For the optional PDF build use Tectonic 0.17.0 in the same shell.

~~~sh
cp onebit.tex "$out/"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic onebit.tex)
cmp onebit.pdf "$out/onebit.pdf"
~~~

## What each check establishes

* [replay.py](replay.py) verifies the [seal](seal.sha256) from the
  [pre-scoring revision](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/b85f3d2f4bbbc9ce5218bb85cf91c982606f0fc9).
  It traces [six deterministic policies](rules.json) and integrates the
  16 histories per source for both states and every log. Source indices
  and sample times are compile-time annotations. Only signs travel.
  [Bills](bills.json) separate calibration, prediction, wiring and storage.
* [screen.py](screen.py) reoptimizes unlimited causal access with all
  720 initial and final permutations and 64 masks, then checks the
  storage-free case. [Results](screen.json) give per-log-count conditional
  bounds before the common fee and overall bills including it.
* [certificate.py](certificate.py) checks the four local storage flags,
  binary partitions and 64 deployment masks with integer and rational
  arithmetic. In [the certificate](certificate.json), block bits refer
  in order to the four sites in Section 4. Mask bit i equips site i.
  The three minimizing masks minimize a lower bound. They need not be
  optimal codes. The two-deadline grouping came from exploratory work.
* [audit.py](audit.py) removes send events from a symbolic causal graph
  and checks that no other path carries the selected samples. It also
  enumerates all 16 first-bit and 65,536 second-bit functions per context,
  before restricting for absent registers. Integer bounds on conditional
  variances enclose all 48 local entries. This check does not use the
  partition reduction in certificate.py.

## Scope and related work

The [released comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/12a37eed1cc6fff0fa0bd1453e17028bc5b352e1/research/adaptive_growth/52-discovery/memory.pdf)
lets both classes buy six-bit registers after calibration. The only changed
resource here is message width. Registers start empty, computation and
offline design are free, there are no spare wires or service labels,
and each request lasts two synchronous rounds. This is a finite
computer-assisted proof, with no field implication or hardware pricing.

[Xu and Raginsky, Lemma 2 and Theorem 1](https://arxiv.org/pdf/1509.00514#page=8)
supply the cut-capacity comparison for computing a common function.
[Yüksel, Theorems 2.4, 2.5 and 3.1](https://arxiv.org/pdf/1010.4824#page=4)
studies causal encoding of partially observed Markov sources and the
memoryless team case. Section 6 explains why different local targets,
retention costs and two deadlines require a separate argument here.

Offline round 004. Sole writer **discovery**. Independent checker **review**.
