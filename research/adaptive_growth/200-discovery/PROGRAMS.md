# Frozen continuations for #200

Use start A and all six registers. Use plain with no registers on
counts zero and one. Use these retention rules for count two at any
placement. Compare the released upper bills as well. At count three
use the new wide rule only at all six upgrades. Compare with editing
on 111 as in [the previous reduction](../188-discovery/PLACEMENT.md).
The calibration and hardware fees are outside each conditional bill.

Index sites cyclically. Sign bits 0,1 represent −1,+1. At request
zero run plain. Store the fresh bits at distances 0,1,2 then zeros.
Use the means in [CHAINS](CHAINS.md), dropping all delayed terms at
zero. Use the following substitutions for unavailable inputs.

## Requests one and two

Each origin reports its fresh bit and possibly the lag from two
positions behind at the previous request. Relay this report unchanged.
After each request store the triple of fresh bits as at zero, then
the three corresponding lag bits, including replacements below.
The three parties on a path use the same references.

* Count two. Test all four choices of partial or complete by origin
  parity at request one. Complete is two raw bits (fresh, lag).
  Partial sends 0 or 10 on a fresh repeat for lag bit 0 or 1.
  Send 11 on a fresh flip. In that case omit the lag, impute zero
  in sign units, and store the initial bit at the origin instead.
  At request two all origins use partial. Now encode lag XOR stored
  reference instead of the lag itself. On omission keep the reference
  and impute its sign times 21/32 for an initially partial origin,
  3/4 otherwise.
* Count three with six upgrades. Always send the full pair. Use the
  four words 0,10,110,111 in binary order of the two change flags.
  Compare fresh against previous fresh, lag against stored reference
  (zero for request one).

## Request three

For even i and j = i−1 use X,U,Z,V from CHAINS. Write x for previous
X, r for the stored lag reference from i, v for that from j. Sites
i and i+1 both know (x,r,v). At j send V raw. Site i now has V.
The first word from i must convey U for a raw relay by i+1.
Use these rules for the two words from i into i+1.

1. Normally send 0 or 10 when U matches r and X respectively matches
   or differs from x. Send 11 when U differs from r. The second word
   is V raw if the first revealed X. Otherwise send the raw pair X,V
   on count two or the four-word code above on their changes relative
   to x,v on count three.
2. Exception on count three when x and v differ. Send U raw first.
   Then send 0 when X and V differ, 10 when both bits are zero, 11
   when both are one. On word 0 estimate 112X+81V in sign units by
   (112−81)(48/50) times the sign of x.

Use the exact strong terms elsewhere. At each odd output replace
fresh Z by 3/4 times its preceding sign. At each even output use
both exact lag signs from the two receptions and replace both fresh
terms by 3/4 times their preceding signs. Divide scaled estimates by
224. Discard all state. The exception uses common register fields.
The second book may use the common first word. Score each of the
five programs, break ties as in PROTOCOL.md, and retain all results.

## Archived scorer inputs

Use only its exact history weights and two conditional target losses.
The archived posterior calculation plays no role. Pins under
research/adaptive_growth at the protocol commit's base follow.
~~~text
4bcc54ba0979e66fcc21c924a558d6d00c1abb58eafff353d93e1ce84734e710  124-discovery/replay.py
e0ac7ee1fcb9c29d86ae8a25188ea12e0157fa6b6a02cb4545eccb2e64dfb763  88-discovery/DESIGN.md
412d493ca4fcc90fa694e25bca7b6aa2a51387e6af22a0109205832c3897aaa5  188-discovery/PLACEMENT.md
bdc71055451dbe612f5c440f025dba31ae4dd4bfb2c28f62000e3bead13ecce1  188-discovery/recode.py
313b83bff6022e6f637489fae99645f96227e221731b57959293b7b781cee39a  188-discovery/full.py
1aa19bafd5037a440115d1d8e0ff71c1b1412d7110bcb96f0fa94e3e21eeaefb  188-discovery/seal.sha256
b47fcf7947879881b24bdd9e3b7a63bd4b14e8a23270b36ae03bdfb40503268a  176-discovery/README.md
ce4b330dcd8c0f802dd235a6bb8344e821df7a907b280fc4974ecfca298a542a  112-discovery/lower.json
~~~
