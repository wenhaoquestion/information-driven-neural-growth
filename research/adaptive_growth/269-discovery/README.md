# A message before the last reading

[Paper](prefix.pdf) · [Source](prefix.tex) · [Frozen protocol](PROTOCOL.md) · [Exact bills and bounds](decision.json) · [Issue #269](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/269)

**Buy the second bit on both branches.** This is forced at either
test price even when wiring must bind immediately. The answer
alone saves more than 0.60038 at 1/40. Holding the wiring decision
open can save at most another 0.003089. **Whether it saves anything
even at zero fee remains open.** The same test decides this at
both reply prices.

The timing matters. Under [full access before the first bit](../266-scheduler/PROOF.md)
free holding strictly rewards an edit. When the sender sees just two
readings at first, even free holding leaves both learners paying
at least 729/57344 more than their full-access counterparts.
The early first bit cannot put all four final counts on distinct
leaves. Two prefixes with the same count can share a rule,
but regrouping by the final count could leak the third reading.

## What must happen for an edit to pay?

From 012345 the first bit must isolate prefix 11. Buy and hold
there, paying on both 110 and 111. Switch to 014523 only on 111.
On the other branch bind early and buy the majority answer.
This tree pools all one-vote logs with 000. Its hold probability
is **5/16**, compared with **7/16** for the best full-access edit.
Complement all readings and exchange the two site blocks for the
opposite start.

Let F be the full-count fixed bill before reply fees and G the
[full-disclosure saving](../257-discovery/README.md) already net
of edit cost. L(n) is the excess over F of pooling n one-vote
logs with 000. H(n) does the same with two-vote logs and 111.
All four rows pay the same reply fee c. Only the last row edits.

| First bit tests | Excess over F + c |
| --- | ---: |
| Prefix 00 | H(3) |
| First two readings agree | L(1) + H(1) |
| Prefix 11, retain | L(3) |
| Prefix 11, edit | L(3) − G + 5d/16 |

The first three rows give the fixed and immediate optima by
taking their minimum m. With delay allowed, the editing gain is

$$
\max(0,J-5d/16),\qquad J=m-L(3)+G.
$$

Strict gain occurs exactly when 0 ≤ d < 16J/5.
At equality the edit ties. No strict gain is possible for
d ≥ 0.009884. Each minimizing row admits all eight bit labellings
per named start. Redundant holds tie when free.

[The reduction](REDUCTION.md) and [18,900 ordered trees](prefix.json)
include unused branches, constant answers, skipped purchases and
distinct choices on 01 and 10. [Page 4](prefix.pdf#page=4)
gives the exact test in terms of service at three posteriors.
Two [interval examples](decision.json) have opposite signs at
free delay while respecting the cited pointwise bounds and opening
curvature. They establish a limitation of those inequalities.
They are hypothetical cost curves with no claimed implementation.

## Which comparisons are settled?

| Experiment | Fixed and editable bill bounds | Strict saving from the reply alone |
| --- | ---: | ---: |
| No reply | [5.675397, 5.707068] | — |
| Free reply | [4.94464, 5.05002] | > 0.62538 |
| Reply at 1/40 | [4.96964, 5.07502] | > 0.60038 |

Both classes pay 3/16 for calibration. The bounds apply for all
nonnegative holding prices. With no reply the best first bit on
012345 tests prefix 11, up to inversion. The closest alternative
loses by over 0.002251. With a reply, immediate binding gives
zero optimized editing gain. Changing the reply price from zero
to 1/40 adds exactly 1/40 to both optima at every delay price.

For the agreement row to beat or tie the edit at free delay, its
high branch must decline the lease and omit exactly one even-site
register. Also the optimum at posterior 3/4 must exceed 7.493054.
[The service check](SERVICE.md) narrows this comparison using
[64 mask bounds](prices.json) and [444 grouped sums](service.json).
The prefix 00 row still faces the [open high refinement threshold](../257-discovery/README.md).
Exact high-count codes remain unknown.

[Asnani and Weissman](https://arxiv.org/pdf/1105.5755) study
limited lookahead in real-time coding. [Kaspi and Merhav, Theorem I](https://arxiv.org/pdf/1108.2881#page=5)
give a deterministic encoder reduction for a Markov source and
fixed decoder rules. Here a paid action is irrevocable before the
last reading unless the first bit triggers a hold. The calculation
prices this commitment and all feasible prefix partitions. It
preserves [#100](../100-discovery/README.md) and makes no field
or biological claim.

## Reproduce

Use Bash here, Git with the base below, coreutils, Python 3.12.3
with assertions enabled, NumPy 2.3.5 and Tectonic 0.17.0 with
the same TeX bundle for the final two lines. The [manifest](INPUTS.md)
pins the prior evidence. All outputs go into a new directory.
To use published input tables directly, omit the block starting
at mkdir sealed and ending just before the prefix.py invocation.

The [second check](audit.py) reconstructs the grouped bounds
from subsets and prices movement via a shortest path. The
[ordered verification](verify.py) uses error patterns and a
branchwise minimization independent of the first enumeration.
Both checks share the stated service model and rely on earlier
published exclusions at 27/28. No new predictions are scored.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=5890461db6c913833a77faac57ba379d10296fca
out=$(mktemp -d)
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2 {print $2}' |
while read -r name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
cp *.py prefix.tex "$out/"
(
  cd "$out"
  mkdir sealed
  cp prior/212-discovery/* sealed/
  mkdir -p sealed/prior/124-discovery
  cp prior/124-discovery/replay.py sealed/prior/124-discovery/
  (cd sealed && sha256sum -c seal.sha256 && python3 -B replay.py)
  cmp sealed/replay.json prior/212-discovery/replay.json
  mkdir shared
  cp prior/236-discovery/layouts.py shared/
  cp prior/248-discovery/*.py shared/
  cp -r prior shared/
  (
    cd shared
    python3 -B layouts.py
    python3 -B maps.py
    python3 -B prices.py
    python3 -B recheck.py
    python3 -B compare.py
    python3 -B verify.py
  )
  cmp shared/layouts.json prior/236-discovery/layouts.json
  for name in maps.json prices.json decision.json
  do
    cmp "shared/$name" "prior/248-discovery/$name"
  done
  cp prior/257-discovery/*.py shared/
  (cd shared && python3 -B envelope.py && python3 -B ordered.py)
  cmp shared/envelope.json prior/257-discovery/envelope.json
  cmp shared/ordered.json prior/257-discovery/ordered.json
  python3 -B prefix.py
  python3 -B specialize.py
  python3 -B service.py
  python3 -B prior/248-discovery/recheck.py
  python3 -B audit.py
  python3 -B decision.py
  python3 -B verify.py
)
for name in prefix.json prices.json service.json decision.json
do
  cmp "$name" "$out/$name"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic prefix.tex)
cmp prefix.pdf "$out/prefix.pdf"
~~~
