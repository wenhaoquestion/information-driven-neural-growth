# Sealed coding rules for #88

Use 012345 for every log, retain it, equip all sites for counts 2 and 3,
none otherwise. Plain on counts 0 and 1 sends the local sign, then
forwards the first reception. Plain predictors use those two current
samples and zero for all other sources. Compare two rules on counts
2 and 3. Indices wrap modulo six, bits 0 and 1 mean minus and plus.

* Full. At t = 0 use plain. At t >= 1 site j originates the pair
  (its current bit, bit from j−2 at t−1) in round one. Each receiver
  forwards the pair unchanged in round two.
* Tail. Use Full except at t = 3. Originate only the older component
  at odd sites. Forward only that component in round two at all sites.
  Use the one-bit identity book for every singleton component.

Every pair with origin j uses the following fixed prefix book in both
rounds. For the first component XOR with j at t−1. For the second XOR
with j−2 at t−2 if t >= 2 and with constant zero otherwise. Decode with
the same references. The table is public regardless of those references.

| XOR pair | word |
|---|---|
| 00 | 0 |
| 01 | 10 |
| 10 | 110 |
| 11 | 111 |

After request t = 0, 1, 2 each equipped site i stores the bits from

~~~text
(i,t)     (i−1,t)     (i−2,t)
(i−2,t−1) (i−3,t−1)   (i−4,t−1)
~~~

The last row is zero padding at t = 0. Thereafter it comes from the
originated and two received older components. No further state. At t = 3
discard everything after prediction. Temporary storage is local.

Predict by mixing the two target averages with weights 1−p and p,
p = (1,7,21,27)/28 indexed by the reading count. For each source
use the freshest available sign times (3/4) to the sample age, or
zero if absent. Include the local register when substituting for
missing current signs in Tail. No feedback. Score both rules and
report the cheaper one. The edit control for 111 pays for three new
inputs and uses plain on 014523 with its corresponding two receptions.

Check each local step including padding, bit references, message
prefixes and deadlines. Use exact marginals of independent trajectories
for loss and length. No adjustment after scoring.
