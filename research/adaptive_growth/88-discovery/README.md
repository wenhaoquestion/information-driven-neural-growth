# When shorter messages erase the value of rewiring

[Paper](prefix.pdf) · [TeX](prefix.tex) · [Issue 88](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/88) · [Protocol](PROTOCOL.md) · [Sealed programs](DESIGN.md)

**At 1/40 per extra transmitted bit, optimal fixed and editable wiring tie.**
In the six-site problem, the common optimum lies between
4251022673/871628800 and 355707/71680 (about 4.87710 to 4.96244).
At the same price per **reserved** bit, the
[prepaid comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/83756df678655f695bfa9cd8f2bff0d36073464f/research/adaptive_growth/76-discovery/README.md)
guarantees a saving of at least 274190341/56000000000 from optional
editing. Changing the tariff removes the reason to change the graph here.

## Why the tie is exact

Start on cycle 012345. Only three readings favoring the other cycle
can justify a change. On that log the cheapest actual edit costs
5199/784 including the wire charge. Either fixed program below beats
it. Fresh forwarding beats any edit on the seven other logs.
Both classes can therefore use the same optimal retention programs.
Swapping two blocks covers the other named start. All 718 remaining
starts lose even with free unlimited messages.

| Retention on log 111 | Expected extra bits | Bit cost | Squared error | Storage | Total |
|---|---:|---:|---:|---:|---:|
| Full | 135/8 | 27/64 | 5589/1024 | 3/4 | 6789/1024 |
| Tail | 873/64 | 873/2560 | 9783/1792 | 3/4 | 117381/17920 |

Conditional totals omit the common 3/16 calibration charge. Each send
requires at least one bit. Two rounds of six sends over four requests
give 48 mandatory bits. Full sends paired changes using a public prefix
tree. Three adjacent sites reconstruct the same references from their
own six-bit registers. The first older sign needs initialization.
After that, the one-bit word for two unchanged signs incurs no fee.

**Full is length-optimal at unlimited prediction accuracy** on counts
2 and 3. Each of 36 sends must distinguish four possibilities after
conditioning on the other sources and relevant past. The shared book
cannot vary with that pair. [Section 4](prefix.pdf#page=5) proves the
sharp 135/8 minimum, even with arbitrary causal coding.

Tail skips nine weak updates on the last request. Its extra error is
cheaper than their transmission on both counts. Thus optimal retention
on either count must sacrifice some accuracy. Using Tail on those counts
and fresh forwarding otherwise averages 873/128 extras costing 873/5120
across all logs. The exact common bill, its optimal codes and the
largest price allowing a tie remain open. Tail proves a tie through
1765/57036 per extra bit.

## Reproduce

Run in this directory from a Git checkout containing the pinned baseline.
Python 3.12.3, standard library, one CPU thread, assertions enabled.
The first two scripts suffice to verify the tie. The others bound the
common optimum and check the prepaid comparison.

~~~sh
set -eu
out=$(mktemp -d)
cp *.py PROTOCOL.md DESIGN.md seal.sha256 "$out/"
base=83756df678655f695bfa9cd8f2bff0d36073464f
prior=research/adaptive_growth/76-discovery
git show "$base:$prior/bounds.json" > "$out/prepaid.json"
git show "$base:$prior/comparison.json" > "$out/comparison.json"
(
  cd "$out"
  python3 -B replay.py
  python3 -B layouts.py
  python3 -B cuts.py
  python3 -B audit.py
)
for f in bills.json layouts.json bounds.json
do
  cmp "$f" "$out/$f"
done
~~~

Optional PDF rebuild with Tectonic 0.17.0 in the same shell

~~~sh
cp prefix.tex "$out/"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic prefix.tex)
cmp prefix.pdf "$out/prefix.pdf"
~~~

## Evidence

* [replay.py](replay.py) checks the [seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/94aae284b84dbbae4341caadf45c77daeb23c5c3),
  traces local information at the send barriers and checks prefix
  decoding on all histories of each word's sources. It sums losses
  over 16 histories per source using conditional independence and
  zero mean residuals given the order. [Component bills](bills.json).
* [layouts.py](layouts.py) reoptimizes storage and editing from forward
  reachability. [Layout results](layouts.json) give the retention costs
  at counts 2 and 3 by storage mask, with bit i assigned to site i.
* [cuts.py](cuts.py) deletes each critical send in the dependency graph
  and prices the 15 partitions of a sign pair. It splits the squared
  discrepancy across two consecutive deadlines to avoid double counting.
  [Bounds](bounds.json) report per-origin sums for a paid origin with
  only the current charge or also the future charge when the site two
  hops downstream is paid. The minimizing masks belong to the relaxation.
* [audit.py](audit.py) checks a second enumeration using all 75 onto
  maps to labeled cells and Kraft-feasible lengths through depth three.
  It verifies both released file digests and recomputes the prepaid
  saving from the earlier relaxed counts. The prepaid lower bounds
  themselves are imported from [#85](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/85).

[Kaspi and Merhav, equations (3)–(5) and Theorem I](https://arxiv.org/pdf/1108.2881#page=4)
give the closest shared-state result. Here each sender only knows part
of the receiver's state. [Guang, Yang and Zhang, equations (2)–(3)](https://arxiv.org/pdf/2509.10775#page=6)
price the maximum expected edge rate for repeated zero-error computation.
[Section 6](prefix.pdf#page=7) explains the scope of these comparisons.

This offline proof permits three-bit words within a round, free local
computation and no service feedback. The price and deadline are model
assumptions. No hardware measurements, training or field evaluation.

Round 006 · Sole writer **discovery** · Independent checker **review**
