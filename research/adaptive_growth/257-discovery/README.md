# Refinement after wiring

[Paper](refine.pdf) · [LaTeX](refine.tex) · [Protocol](PROTOCOL.md) · [Proof checks](CHECKS.md) · [Issue #257](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/257)

**Buy the extra bit on both branches at zero or 1/40.** It pays
even on the branch where the first message already strongly favors
switching. Keep the initial wiring. Allowing an edit saves **exactly
zero at every nonnegative refinement price**.

The network can start on either 012345 or 014523. Send the majority
of the three readings, commit to keeping the wires, then buy a bit
reporting whether all three readings agree. This gives every site the
count of ones. All 24 bijections of counts to two-bit transcripts
work equally well at the tested prices, including parity first.
Every deterministic optimum uses one of them per start.

| Extra bit price | Fixed and editable bill | Saving over no purchase | Loss buying on just one branch |
| --- | ---: | ---: | ---: |
| 0 | [4.93193, 4.99917] | ≥ 3645/57344 | ≥ 729/57344 |
| 1/40 | [4.95693, 5.02417] | ≥ 11057/286720 | ≥ 61/286720 |

These are outward bounds with 3/16 for calibration. Every reached
edit is strictly worse. The equality of the two optimal bills follows
from replacing or excluding all edits. Individual service minima on
the harder counts remain bounded.

## Why an edit cannot pay

From 012345 only 111 warrants an edit when the whole log is free
for service. Spending the first bit on that event leaves two
service messages for three other counts. Even optimizing the
second bit cannot pay for this loss. [Page 5](refine.pdf#page=5)
compares this case with two feasible fixed purchase rules at once.
A separate argument rules out every other change, every mixed
service leaf and the remaining 718 starts.

The decisive high-branch test is local. Keep the entire paid
program. At the first request each site can receive two upstream
signs by plain forwarding and reproduce its original writes.
Refit just the opening predictions using the extra bit. The saving
on that branch is at least **729/28672**, above 1/40 by 61/143360.
Subtracting published absolute intervals by itself fails this test.

## Price and disclosure controls

Write F for the [fixed bill with free full-log service](../248-discovery/decision.json).
From 012345 the conditional savings from splitting the low and high
majority pairs are respectively ℓ = 729/7168 and U in
[729/28672, 0.370001]. From 014523 complement the readings first.

| Rule at price c | Fixed | Editable |
| --- | --- | --- |
| No purchase | F + (ℓ + U)/2 | Same |
| Mandatory purchase | F + c | Same |
| Majority first, optional | F + (min(ℓ,c) + min(U,c))/2 | Same |
| Unrestricted first bit, optional | F + (min(ℓ,c) + min(U,c))/2 | Same |
| First bit binds wiring, full log free for service | F | F − G |

The [full-log saving](../236-discovery/README.md) G lies between
0.00001728 and 0.003089. The full-log control has the same wiring
deadline. A single event bit suffices for wiring when all other
decisions can use the original readings.

With majority first, buy below each conditional saving, decline
above and allow either at equality. Buying on just one branch
strictly beats both uniform rules exactly between ℓ and U. Their
order and whether they differ are open. [Page 6](refine.pdf#page=6)
classifies ties, including nonmajority first messages.

## Evidence and scope

The [reduced calculation](envelope.json) covers all prices. A
[separate calculation](ordered.json) allows all eight logs to
differ, checks 78,914 labelled trees at each test price and sums
the initial errors over all 64 sign vectors. See the
[design](DESIGN.md) and [opening check](OPENING.md).

The two messages resemble [successive refinement](https://arxiv.org/pdf/1802.07458).
The purchase is related to [costly actions for side information](https://arxiv.org/pdf/1110.6916).
[Optimal pruning](https://doi.org/10.1109/18.32124) motivates
the comparison on the majority tree. The key extra step here is
to check all possible first messages and the layout they bind.
This is an offline finite proof under the specified costs.
It preserves [#100](../100-discovery/README.md) and all prior
evidence. It gives no prospective or biological claim.

## Reproduce

Run in this directory with Bash, Git containing the pinned base,
coreutils, Python 3.12.3 with assertions enabled and NumPy 2.3.5.
The final two lines rebuild the PDF with Tectonic 0.17.0 and the
same TeX bundle. The [input manifest](INPUTS.md) pins the prior
files. Everything is rebuilt in a fresh directory. For a short
check using the released tables, omit the block from mkdir sealed
through the loop ending immediately before envelope.py.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=b4dadaab28d9b277d663129d884df8109a066fd1
out=$(mktemp -d)
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2 {print $2}' |
while read -r name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
cp *.py refine.tex "$out/"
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
  python3 -B envelope.py
  python3 -B ordered.py
)
cmp envelope.json "$out/envelope.json"
cmp ordered.json "$out/ordered.json"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic refine.tex)
cmp refine.pdf "$out/refine.pdf"
~~~
