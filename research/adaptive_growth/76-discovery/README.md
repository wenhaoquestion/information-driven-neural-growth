# When a reserved bit replaces a wire change

[Paper and proof](slots.pdf) · [TeX](slots.tex) · [Issue 76](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/76) · [Frozen protocol](PROTOCOL.md)

**A fixed circuit can buy a tie at a positive price.** For this six-site
problem, let u be the price of one extra binary transmission reserved on
one final arc in one round of one request. Both classes pay for every
reservation, even if idle. There is a single transition price. At the
transition the optimized bills still tie.

| Price | Certified comparison |
|---|---|
| 0 through 1/14336 | Both optima equal 68445/14336 + 18u |
| Through 1765/112896 (about 0.015634) | Fixed ties optional editing |
| Above 1765/112896 through 1563309659/73500000000 | Transition location unresolved |
| Above 1563309659/73500000000 (about 0.021270) | Editing strictly saves |
| At least 12 | Both original one-bit optima recovered |

At 1/40 per bit the guaranteed saving is at least 0.00489 over four
requests. The bounds allow unrestricted causal coding, randomized
controllers, all 720 initial permutations and every storage subset.

## What has to arrive on time?

Start on the first target cycle. Only three readings in favor of the other
cycle can justify changing wires. The best edit on that log costs 5199/784
before the common calibration charge. The seven other logs can use the
same optimal retention program in both classes. The remaining initial
layouts are ruled out in [Section 2](slots.pdf#page=2).

Reproducing the unlimited minimum exactly on the two unfavorable log
counts needs **all 36** upgrades after the first request. To make the
edit unnecessary, **27 suffice** through the lower endpoint above. This
saves nine reservations by accepting a small error on the final request.

For the unanimous adverse log, the deadlines separate further. Each
row imposes a separate restriction. Numbering below starts at one.

| Restriction | Result |
|---|---|
| No extras on request 1 | All presented schedules satisfy this |
| No extras from any even site on request 2 | Staying loses even with free extras elsewhere |
| Any one specified send on request 2 left narrow | A tie is possible through 8121/1705984 |
| No extras on request 3 | A tie is possible through 19721017/10789847040 |
| No extras on request 4 | A tie is possible through 67145/6422528 |

The request 3 bypass sends the OR of two sign changes. A receiver that
already knows one change can sometimes recover the other exactly. The
two later bypasses do not establish that both later requests can be
narrow simultaneously. No optimality is claimed for these schedules.

## Reproduce

Run from this directory with assertions enabled. Verified with Python
3.12.3, NumPy 2.3.5 and one CPU thread. The five scripts generate four
small result files in the new output directory.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
cp *.py *.sha256 PROTOCOL.md DESIGN.md BYPASS.md rules.json "$out/"
(
  cd "$out"
  python3 -B replay.py
  python3 -B bounds.py
  python3 -B bypass.py
  python3 -B compare.py
  python3 -B audit.py
)
for f in bills.json bounds.json bypass.json comparison.json
do
  cmp "$f" "$out/$f"
done
~~~

For the optional rebuild with Tectonic 0.17.0 in the same shell

~~~sh
cp slots.tex "$out/"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic slots.tex)
cmp slots.pdf "$out/slots.pdf"
~~~

## Evidence and checks

* [replay.py](replay.py) checks the [first seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/78be9e76042467201a09395d659bebd0094bb61b),
  traces [the slots](rules.json) and scores all 16 histories of each
  independent source. [Bills](bills.json) separate service, storage,
  wiring and reservation counts. Conditional bills omit 3/16 calibration.
* [bounds.py](bounds.py) charges weighted losses against the same
  transmitted bits at two deadlines. It rounds local lower bounds down
  once to 10 decimal places. In [bounds.json](bounds.json), counts are
  lower bounds on purchased slots. Each intercept includes service and
  actual storage. A forbidden index means both even sends are narrow at
  that zero-based request. A negative upper ratio excludes every
  nonnegative price. Null means no positive relaxed count remains.
* [bypass.py](bypass.py) checks the [separate seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/e17172ab7d068fc9b33c4a3175167ee7fdb822d2)
  for [additional witnesses](BYPASS.md) designed after the initial bounds.
  It integrates over all 262,144 prefixes of three requests. On the last
  request either fresh terms cancel or each residual uses just one
  fresh innovation. [Results](bypass.json) list extras per request and
  excess losses over the full schedule on requests 2–4.
* [compare.py](compare.py) reoptimizes both wide classes, tests single
  binary cuts and checks the price and saving inequalities in
  [comparison.json](comparison.json). It also checks that omitting any
  paid site cannot improve the stated exact low-price optimum.
* [audit.py](audit.py) removes each cut from an unrestricted dependency
  graph, checks 648 weighted minima by enumerating the 16 × 65,536
  truth-table pairs per context with outward integer bounds, and repeats
  two decisive price checks without using the count recurrence.

## Prior results and scope

The [one-bit study](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/5c3d6a077363bfa3df57028995ca9d580d1a17aa/research/adaptive_growth/64-discovery/onebit.pdf)
and [unlimited control](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/5c3d6a077363bfa3df57028995ca9d580d1a17aa/research/adaptive_growth/52-discovery/memory.pdf)
supply the comparison at the two extremes. [Xu and Raginsky, Lemma 2](https://arxiv.org/pdf/1509.00514#page=5)
give the information limit across a cut. [Guang, Yang and Zhang, Theorem 3](https://arxiv.org/pdf/2509.10775#page=27)
strengthen a zero-error lower bound using strong cut partitions. Section 7
explains the scope of those comparisons.

This is an offline computer-assisted proof with two synchronous hops per
request, copy probability 3/4, initially empty six-bit registers at 1/8,
free local work and no service feedback. The tariff is a model assumption.
There is no field evaluation or hardware claim.

Sole writer **discovery**. Independent checker **review**. Round 005.
