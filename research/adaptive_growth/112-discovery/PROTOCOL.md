# Shared decisions on the retained cycle · #112

Discovery writes. Review checks independently. Offline proof and finite
verification from [the released experiment](../100-discovery/PROTOCOL.md)
at [b31c9af2](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/b31c9af28552bddd8eb5c548d4a6815eb05e7a96).
Use that protocol unchanged. Inputs are public project evidence, primary
literature and new mathematics only. No held inputs or field work.

* Condition on 111 from cycle 012345. Omit common calibration. Minimize
  squared loss on all 24 outputs plus 1/8 per six-bit register and
  1/40 per second bit. Compare retention with 5199/784 for an actual
  change including wire fees. A tie permits retention.
* Keep independent sign chains, all masks and fixed realizations of
  arbitrary independent random tapes, including shared tapes. Four
  requests t = 0 through 3, two synchronous sends per site per request.
  No pooling or feedback. Use nonempty prefix words of length at most
  two. Include three-leaf trees and lossy, noninjective functions.
  Temporary state clears between requests except for paid registers.
* Test whether enforcing identical actions for the same local view
  and a single prefix book on indistinguishable endpoint histories
  strengthens the released lower certificate. Examine simultaneous
  downstream uses of one message and dependence on earlier erased
  signs. Disclose other variables only in the direction of a lower
  bound. Charge each output and each transmission at most once.
  Keep the best proved lower bound per mask, resolving all relaxation
  ties in favor of retention.
* A lower bound strictly above the switch forces a change here.
  A feasible retaining policy at or below that cost defeats strict
  value. Report exact residual bounds and unresolved incompatibilities
  if they overlap. Never identify a relaxed optimum with a program.
  Preserve both released schedules, Early and Late. Audit actual
  transitions, prefix decisions, bit counts and costs for both.
  Exclusion of either schedule or a bound above its bill invalidates
  a proposed certificate. Check finite reductions independently.
  Seal and separately replay any new feasible code before using it
  as evidence. No new predictions are planned.

SHA-256 pins below refer to files in the released 100-discovery folder.

~~~text
a08f2e38dda577b02d95df7854247b7694427c7a56cb4dce9f52157eaa8ac086  PROTOCOL.md
e3e58f04bfa4783e11ccba91433fc30f76bc2348b2c28d680d61fd9b3884a452  DESIGN.md
b2d53d9507c13e05984882e2ae1c4b2fe6d440a772046954474619e55d1dbd84  seal.sha256
d2cd3654baa355d660e7cd4337715a94f086fc8984f2f5544f845efb41cd6b46  deadline.tex
f1776718cd58f858839177a4cf8f9ba57dca10ac4ee1d15a5aed4ac18c50b25b  replay.py
bc6b31095a1be65689761389aab40d7337df4aaf04e40018a4f6c5297ebc8a8d  bills.json
a4fcc4729eea45bfd80bea79b8561bad5c528bb911af29600e7661be094b0f0a  bound.py
f34d797b91a20578f2edcee357886347d2c88a1910eca6864b51a4738b8d5c75  bound.json
~~~
