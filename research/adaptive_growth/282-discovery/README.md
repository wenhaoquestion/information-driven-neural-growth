# What a fixed rival must forget

[Paper](coupled.pdf) · [Source](coupled.tex) · [Frozen protocol](PROTOCOL.md) · [Exact bills](bills.json) · [Issue #282](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/282)

**Agreement loses. Prefix 00 is open.** At zero holding cost,
testing whether the first two readings agree costs at least
0.00209097 more than testing prefix 11 and changing three
inputs on 111. The same result holds at reply prices 0 and
1/40. Every surviving row buys the reply on both branches.
Complement all readings and exchange the two site pairs for the
opposite start.

| Optimized fixed row | Fixed bill minus the prefix edit |
| --- | ---: |
| Agreement | [0.00209097, 0.03625492] |
| Retain on prefix 11 | [0.00001728, 0.00308870] |
| Prefix 00 | [−0.01909694, 0.08275354] |

All bounds round outwards. See [page 3](coupled.pdf#page=3) for
full bills and ties. Strict editing value is equivalent to a
positive last difference. At zero that edit ties the fixed optimum.
Below zero the edit loses. Both cases give zero optimized gain.
The remaining gain interval is [0, 0.003089].

## What changed?

* **Agreement.** The [earlier stopping check](../236-discovery/PAIR.md)
  and [prefix exclusions](../269-discovery/SERVICE.md) already
  suffice when combined by register mask. The global minima from
  those papers separately miss the sign. On unleased masks 47,
  59, 62 the [new calculation](BRIDGE.md) keeps a lag hidden at
  the second deadline too. Checking 30,600 pairs of partitions
  improves that bound from 6.974419265125 to above 6.99476342.
  The limiting bound at posterior 9/10 moves to 6.977845009826
  on mask 27 and its rotations.
* **Prefix 00.** Transfer an entire retained program at 27/32
  to both 3/4 and 9/10. The known opening alone improves the
  lower difference from below −0.0599 by subtraction to above
  −0.019097. Transferring it also to 27/28 shows that a matching
  deterministic program must have squared sensitivity K below
  9 after refitting. [Pages 5–6](coupled.pdf#page=5) give the
  exact identity and the projection argument.
* **A necessary sacrifice.** Use the actual view at each output
  on requests one and two, counting from zero. Sum the minimum
  squared errors of reconstructing the current upstream means on
  the retained cycle. A deterministic prefix-00 program matching
  or beating the edit must leave **more than 0.014** on its high
  leaf, and **more than 0.02446** if any register is missing.
  This diagnostic is outside the bill. [The proof](FRESH.md)
  and [two computations](fresh.json) price the same words for
  both losses, allowing arbitrary mergers. The [check notes](FRESH.md#recheck-notes)
  record a corrected context and a failed equality test.
* **A failed alternative.** [Refit](TRANSFER.md) just the outputs
  on two [published programs](../212-discovery/policies.json).
  The [seal](seal.sha256) covers 882 local labels. The [two-order
  replay](score.json) lowers the best tested bill at 27/32 from
  7.36779610 to 7.26497024 and at 9/10 from 7.06716268 to
  7.01873538, rounded up. The prefix-00 bill on that leaf must be at most
  7.227778 to match the edit. Both programs preserve the
  current means through request two. Even optimizing decoders
  with their entire views cannot make them competitive here.

## What is left?

A prefix-00 match requires optimal retention at 3/4 above
7.3071396. Its high service leaf may use only the following
allocations after the transfer screen, up to rotations by two.
These are necessary conditions. No such winning program is known.

| Masks by orbit representative | Lease options beside decline |
| --- | --- |
| 30, 43 | None |
| 23, 27, 63 | Stationary or one move |
| 31, 47 | At most two moves |

[bills.json](bills.json) lists cases by (mask, moves), with −1
for decline. The four columns are the combined old floor at
9/10, the improved floor there, the separate 27/32 floor and
the lower signed difference after transfer. The two hypothetical
curves from [#276](../269-discovery/decision.json) retain opposite
prefix-00 signs under the new pointwise intervals and interpolation
test. They supply no service views and make no claim of feasibility.

The [ordered tree reduction](../269-discovery/REDUCTION.md) including
skipped purchases, mixed leaves, immediate binding and unnamed starts
continues to apply. [Nayyar and Teneketzis](https://arxiv.org/pdf/0910.4955)
analyze sufficient statistics for real-time encoders with finite
receiver memory. [Guang, Yang and Zhang](https://arxiv.org/pdf/2509.10775)
study uniquely decodable zero-error computation. The model here
has local squared losses and a calibrated choice of layout. The
tests use the shared relay and the same policy at different
posteriors to compare paid decisions. This is offline mathematics
under a specified sign law. [#100](../100-discovery/README.md)
and all previous results remain separate.

## Reproduce

Run in Bash in this directory with Git, coreutils, GNU patch,
Python 3.12.3 with assertions enabled and NumPy 2.3.5. The
last two commands need Tectonic 0.17.0 with the same TeX bundle.
The [manifest](INPUTS.md) pins released dependencies. Take the
published full-log gain and underlying path lemmas as inputs.
Rebuild the earlier stopping and prefix ledgers, verify their
independent checks and replay the original tables. Then rebuild
all new results and compare bytes in a fresh output directory.
The final script independently reconstructs 56 endpoints from
the reading law, both orientations and both prices.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=df04b261c139fc503c4996659d95ff707809c18c
out=$(mktemp -d)
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2 {print $2}' |
while read -r name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
cp *.py coupled.tex seal.sha256 TRANSFER.md "$out/"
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
  mkdir stopping early
  cp -r prior stopping/
  cp prior/236-discovery/{relay.py,audit.py,prices.json,posterior.patch} stopping/
  (
    cd stopping
    cp prior/200-discovery/paths.py scaled_paths.py
    cp prior/200-discovery/audit.py scaled_audit.py
    cp prior/224-discovery/groups.py grouped.py
    cp prior/224-discovery/verify.py cross.py
    patch --batch -p0 --fuzz=0 < posterior.patch
    python3 -B relay.py
    python3 -B audit.py
  )
  cmp stopping/relay.json prior/236-discovery/relay.json
  cp -r prior early/
  cp prior/269-discovery/*.py early/
  (
    cd early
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
    cmp "early/$name" "prior/269-discovery/$name"
  done
  python3 -B prior/269-discovery/specialize.py
  python3 -B bridge.py
  python3 -B check_bridge.py
  python3 -B fit.py
  sha256sum -c seal.sha256
  python3 -B score.py
  python3 -B fresh.py
  python3 -B check_fresh.py
  python3 -B bills.py
  python3 -B audit_bills.py
)
for name in bridge.json tables.json score.json fresh.json bills.json
do
  cmp "$name" "$out/$name"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic coupled.tex)
cmp coupled.pdf "$out/coupled.pdf"
~~~
