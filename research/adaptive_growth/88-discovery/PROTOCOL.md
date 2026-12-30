# Can a fixed circuit pay as it sends? · #88

Discovery writes, review checks independently. Offline round 006. Freeze
before testing. Use only new mathematics, synthetic checks, public primary
literature and released project results at
[83756df6](https://github.com/wenhaoquestion/information-driven-neural-growth/tree/83756df678655f695bfa9cd8f2bff0d36073464f/research/adaptive_growth).
Keep the [#85 experiment](../76-discovery/PROTOCOL.md) except for the
payment and message rules below. Compare against the prepaid tariff at
the same price using [its released certificate](../76-discovery/comparison.json).
SHA-256 for those two files, respectively

~~~text
100042bde9cd07f8e343e59cd196f229cf178ce52aa1f5f0f03810ab8f62a2a4
19437544d4bd85ccf9f57f1f902c954c5d4681e26214f008def9d53887adf7b4
~~~

## Experiment

Six sites each predict the mean of the current signs at their two
predecessors in cyclic order 012345 or 014523. A hidden fair coin
chooses that order once. Signs start independent fair ±1. On each new
request each site independently copies with probability 3/4, otherwise
redraws fairly. Signs are independent of order and calibration.

Both classes choose any permutation before calibration. Three readings of
the hidden coin, independent given it and wrong with probability 1/4 each,
are shared for 3/16 total. Optional editing may then change the permutation
once at 2 per changed incoming wire. Fixed keeps the initial permutation.
Both choose any subset for one empty six-bit register per equipped site at
1/8 each after calibration and before service.

For each request t = 0, 1, 2, 3 see the local sign and send twice on the
final outgoing wire in synchronous rounds. A first reception is usable
only after the first send. Use a nonempty instantaneous binary prefix
code at each send. Only knowledge already shared between endpoints can
select a book. Private information can select a word. Pay 1/40 per bit
after the first in each word. No pooling across sends, silence, timing
signal or other channels. Predict and update locally after the second
round. Clear all other service state at the boundary. Known program,
clock, layout, allocations and log carry no service state. Free offline
design, local computation and within-request temporary storage. Arbitrary
causal policies, independent random tapes including shared coins, no
feedback. No label access.

## Tests and decision

Minimize expected total squared error on 24 predictions plus all fees.
Keep exact ties. Prefer no edit for an indifferent controller. For
reported ties prefer fewer expected extra bits, fewer registers, then
lexicographically first layout and mask. Give competing bounds favorable
ties. Do not infer uniqueness.

* Challenge the prepaid separation by sending changes with a prefix code.
  Test both lossless delivery of the freshest reachable signs and cheaper
  final predictions that forgo weak terms. Compare with plain fresh
  forwarding, prepaid widths, and unrestricted capacity. Check both
  rounds for shared information, prefix validity, storage and deadlines.
  Report expected extra bits and their price separately from loss.
* Reoptimize or lower bound all layouts and storage subsets. A retention
  program matching or beating every real edit where needed, plus exclusion
  of other starts, can prove an optimized tie without finding an optimal
  encoder. An editable upper bound below every fixed lower bound refutes
  the tie. Keep any overlap without such a proof unresolved.
* Seal explicit rules before replay. Use exact arithmetic or rigorous
  outward bounds. Distinguish witness performance from optimal performance.
  This is an offline finite proof. No sampled or prospective panel,
  held inputs, study changes or service feedback. One CPU thread.
