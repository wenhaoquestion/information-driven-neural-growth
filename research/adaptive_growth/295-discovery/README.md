# The second use of a lossy word

[Paper](relay.pdf) · [Source](relay.tex) · [Frozen protocol](PROTOCOL.md) · [Exact differences](decision.json) · [Issue #295](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/295)

**Keep every even register and at least two odd ones. Any lease
must be stationary.** These are necessary conditions for a
deterministic fixed prefix-00 match against the prefix-11 edit,
on the high leaf at 27/32. Index sites along the starting cycle
from zero. Of 19 surviving combinations of mask representative
and movement class in [#291](../282-discovery/README.md), four
remain. Each includes every tied orientation and, where leased,
all six possible receiver positions.

| Remaining choice | Lower bill at 27/32 | Minimum required optimal bill at 3/4 | Upper bound on K for a match |
| --- | ---: | ---: | ---: |
| All registers, decline | 7.19533770 | 7.45316980 | 8.996942 |
| All registers, stationary lease | 7.21634982 | 7.49052468 | 7.266291 |
| One odd missing, decline | 7.20200253 | 7.46501838 | 8.996942 |
| One odd missing, stationary lease | 7.21948775 | 7.49610323 | 8.052235 |

The columns round outwards. K measures squared sensitivity of
the refitted predictions to the mixture of orders, summed over
all outputs. The bounds leave the signed difference **fixed
minus edit in [−0.01621983, 0.08275354]** at both reply prices.
The previous lower bound was −0.01909694 rounded down. The
edit saves strictly if this difference is positive. Equality
ties the change with retention. A negative difference leaves
both optimized classes retaining. The optimized saving remains
between zero and 0.003089. Both starts tie by reflection.
The [earlier tree proof](../269-discovery/REDUCTION.md) and
exclusions of agreement and retention on prefix 11 still apply.

## Which allocations lose?

Bit i buys storage at site i. Rotate by two, moving any lease
with the rotation. **Only masks 31, 55, 61 and 63 remain.**
On the seven previously unresolved representatives the
[service bounds](allocation.json) give the following minima,
rounded down. Entries over 7.22777736 exclude a match even
against the upper witness for the edit. The closest new
exclusion is 23 without a lease, by over 0.001791 in full
expected cost after weighting the leaf.

| Representative | Decline | Stationary | At least one move |
| ---: | ---: | ---: | ---: |
| 23 | 7.231359 | 7.250849 | 7.272133 |
| 27 | 7.231464 | 7.253690 | 7.262813 |
| 30 | 7.244234 | 7.254589 | 7.275187 |
| 31 | 7.202002 | 7.219487 | 7.239727 |
| 43 | 7.278594 | 7.289043 | 7.311002 |
| 47 | 7.232923 | 7.244512 | 7.268068 |
| 63 | 7.195337 | 7.216349 | 7.238620 |

The 63 stationary entry takes the strongest bound across
rotated proofs at the same physical receiver. For movement
we pay one move and allow arbitrary locations thereafter as a
lower bound. Additional moves only worsen it. The route check
also charges each actual change. No diagnostic is charged
as a service loss.

## Why the second use matters

1. [Price the endpoint excesses and K together](relay.pdf#page=3).
   Hold all messages, lengths and writes fixed. The two
   within-cell endpoint errors overstate the pooled error by
   the lost sensitivity term. Combining first is exactly
   equivalent to direct pooled pricing on the same cells.
2. [Price the same book across both lag signs](relay.pdf#page=5)
   when either missing memory or a previous collision prevents
   the relay from knowing one of them. Requiring just the
   adjacent word to ignore that sign misses this constraint.
3. [Keep nested words across two deadlines](relay.pdf#page=6).
   An empty even receiver can force one relay to serve an
   immediate odd output and a later even one. At the next
   request translate the reference error to avoid charging the
   same loss twice. The construction can run twice in succession.

[Removing a delayed variance payment](contrast.json) tests
whether the proof needs both dates. On unleased masks 27,
30 and 47, charging only the first delayed use or only the
second fails to exclude the match. For 47 the respective
floors are about 7.21315 and 7.17502. Together they exceed
7.23292. These are separate minimizations of the same program
constraints with some loss dropped.

## Limits

The gains in the proof come from joint restrictions on actual
paths. A low relaxed price does not produce a code that fits
six-bit registers or attains compatible minima across contexts.
The best [published pooled refit](../282-discovery/score.json)
still loses by over 0.01859 against the edit, and the earlier
necessary [reconstruction loss](../282-discovery/FRESH.md)
still holds. Two hypothetical quadratic cost curves give
opposite signs inside the new scalar bounds. Neither supplies
a service rule. No new witness or prediction panel was scored.
The result is finite offline mathematics. It preserves
[#100](../100-discovery/PROTOCOL.md) and makes no prospective
or biological claim.

[Misra, Goyal and Varshney, Theorem 9](https://arxiv.org/pdf/0811.3617#page=13)
give high-resolution functional distortion under distributed
quantization. [Sun and Goyal, Theorem 1](https://arxiv.org/pdf/1210.8400#page=6)
condition that sensitivity analysis on messages between sensors.
Here K differentiates the public mixture. The relevant finite
test keeps all mergers and actual prefix lengths, including
when a word also controls a later write.
[Kaspi and Merhav, Theorem I](https://arxiv.org/pdf/1108.2881#page=5)
obtain a deterministic Markov-source encoder with fixed receiver
rules. The six-site calculation fixes random tapes across
histories but does not assume a central encoder has the
receivers' states.

## Reproduce

Use Bash in this directory with Git, coreutils, Python 3.12.3
with assertions enabled and NumPy 2.3.5. The last two commands
need Tectonic 0.17.0 with the same TeX bundle. No search solver
is needed. The [manifest](INPUTS.md) pins all reused files.
Use the earlier tree exclusions and sealed order costs as
published inputs. Build in a fresh directory. The joint check
uses moments and label partitions. The separate check uses
pair distances and subset partitions. See [check notes](CHECKS.md)
for failures and rounding and [the design](GAPS.md) for the
collision tests.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
base=af9ddd2aca314c7fe4ac019492a46666d425f5a9
out=$(mktemp -d)
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2 {print $2}' |
while read -r name
do
  mkdir -p "$out/prior/$(dirname "$name")"
  git show "$base:research/adaptive_growth/$name" > "$out/prior/$name"
done
sed -n '/^~~~text$/,/^~~~$/p' INPUTS.md | awk 'NF==2' | (cd "$out/prior" && sha256sum --quiet -c -)
cp *.py prices.json relay.tex "$out/"
(
  cd "$out"
  python3 -B specialize.py
  python3 -B allocation.py
  python3 -B audit.py
  python3 -B decision.py
  python3 -B contrast.py
)
for name in allocation.json decision.json contrast.json
do
  cmp "$name" "$out/$name"
done
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic relay.tex)
cmp relay.pdf "$out/relay.pdf"
~~~
