# Programs for the adverse log · #100

Seal these rules before direct replay. Compare retention of 012345 on
111 to paying 6 to switch to 014523 with no registers and plain
forwarding. Plain sends the fresh sign, then the first reception.
Use the released plain and alternating programs as additional controls.

For retention equip all six sites. Write A_i, B_i in alternating order
on 012345, i modulo three. Local signs X_i, Y_i are indexed by request
t starting at 0. Use 0 for minus and 1 for plus. Predict by averaging
the two target means with weights 1/28 and 27/28. Substitute the
estimates below. Charge all words by actual length. All relays repeat
the first reception verbatim unless specified.

## First three requests

* At t = 0 use plain. Each site keeps its own and both received signs.
* At t = 1 and 2 each origin sends its local sign and the preceding
  request's sign from two sites upstream. Relay in round two. Encode
  a pair by XOR with references, namely the prior local sample and
  the sample two requests ago from two sites upstream. Use reference
  zero for a missing second reference.
* At A sites the first component has priority. Send 0 or 10 for XOR
  pairs 00 or 01 respectively. For 10 or 11 send 11, which announces
  a change of local sign and omits the older sample. At t = 1 compare
  this rule (Early) with sending both bits verbatim (Late). At t = 2
  use the priority rule in both programs.
* At B sites send both bits verbatim at t = 1. At t = 2 give priority
  to the older sample, transposing the XOR pair before applying the
  same three-word table. A change of that older sign suppresses the
  current sign.
* Use fresh signs where available. Use zero for missing older signs
  on t = 1 and for missing signs with no reference. Use 3/4 times
  a reference for an omitted sign when available. Multiply the
  resulting older estimates by 3/4 for their age. No older signs are
  available at t = 0.

After t = 1 store six bits. Keep the own and two received fresh samples.
Keep the three older references, one for the pair originated and one
for each pair received. Replace an omitted older A sign with bit zero
on all three sites including the origin, which knows its own word. Use
this bit as the actual reference at t = 2 for both decoding and
prediction. If an older A sign is omitted again use 3/4 times the
stored reference sign, including minus for a replacement zero.

## Last request

After t = 2 retain the local sign, fresh A reception, fresh B reception
(or the preceding B value on omission), its omission flag, and the
older B reception Y_(i+1)(1) at A_i and B_i. No other state.

* At t = 3, A_i sends X_(i-1)(2) in one bit and B_i sends its stored
  value for Y_(i-1)(2) in one bit. In round two B_i relays its first
  reception. A_(i+1) uses both older receptions as exact signs before
  age discount even on a fallback.
* In round two A_i sends to B_i a joint description of X_i(3) and
  the received bit for Y_(i+1)(2). Use the three classes of equal
  raw sign sum (minus two, zero, plus two). Assign 0 to the most
  probable class conditional on X_i(2) and Y_(i+1)(1), using the
  nominal independent sign law with no omissions. Assign 10 and 11
  in increasing sum order to the others. Use the two conditional sign
  means given the class and those references under that same nominal
  law even when the received bit was a fallback. If needed break ties
  by smaller sum.
* For remaining unavailable current terms use 3/4 times their stored
  t = 2 signs or (3/4)^2 times t = 1 on omission. No further state.
