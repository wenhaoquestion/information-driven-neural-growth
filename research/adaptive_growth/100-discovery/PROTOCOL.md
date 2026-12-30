# Does a two-bit deadline restore a reason to rewire? · #100

Offline round 007. Discovery writes and review checks independently.
Freeze before new calculations. Use only offline mathematics, synthetic
checks, public primary literature and released project results at
[361036c3](https://github.com/wenhaoquestion/information-driven-neural-growth/tree/361036c38043250cf9819783d4a91144fa58cf5f/research/adaptive_growth).
Preserve the [experiment](../88-discovery/PROTOCOL.md) from #96 with
one additional restriction. Every prefix word has at most two bits.

## Timing and objective

* A fair hidden bit chooses cyclic order 012345 or 014523. Each of
  six sites predicts the mean of its two predecessors' current signs
  in this hidden order. Signs start independent and fair. Each site
  independently copies its sign with probability 3/4, otherwise redraws
  fairly, at each subsequent request. Signs are independent of the
  hidden bit and calibration.
* Both classes choose any permutation before three shared readings,
  independent given the hidden bit and wrong with probability 1/4 each.
  Calibration costs 3/16 total. Only optional editing may then change
  the permutation once at 2 per changed input. Both may then equip
  any subset of sites with one initially empty six-bit register per
  equipped site at 1/8 each for the deployment.
* Four requests t = 0,1,2,3. Observe the local sign. In each of two
  synchronous rounds send a nonempty prefix word on the outgoing wire.
  The first reception can affect the second send. Only information
  already common to both endpoints may select a book. Private information
  may select a word. The first bit is included, a second costs 1/40.
  Include fixed widths and lengths (1,2,2), arbitrary causal lossy
  encoding and independent random tapes including shared coins.
* Predict and update locally after round two. All other service state
  clears. No feedback, timing, silence, pooled capacity or side state.
  The public program, clock, layout, allocation and log cannot carry
  service data. Free offline design, temporary local storage and local
  computation. Minimize the expectation of summed squared error on
  24 outputs plus all charges. Preserve ties. Prefer staying in an
  edit tie, then fewer expected paid bits, fewer registers and the
  lexicographically first layout and mask for reported witnesses.
  Resolve relaxation ties in competitors' favor.

## Falsification and checks

Test whether two bits restore the strict one-bit advantage. Challenge
this with a fixed code that trades accuracy for savings including clever
mergers, relaying and final-request omissions. Compare against the best
real change and recheck all initial layouts and masks. A proof that
retention can replace all relevant changes at no greater cost defeats
strict value. A uniform positive gap against all fixed codes defeats
a tie. A common conditional optimum may cancel without being identified.
Overlapping bounds without such a proof remain unresolved.

Recheck the one-bit and uncapped prefix controls. Check lossy decoding,
endpoint knowledge, legal state updates, prefix lengths and all bill
components separately. Seal explicit programs before direct scoring.
Distinguish analytic design and relaxed searches from achieved bills.
Use exact arithmetic or rigorous outward bounds. No forecast panel,
held inputs, original study changes or field inference. One CPU thread.

SHA-256 of the #96 protocol, layout and bill files and #73 certificate
in that order

~~~text
228311fe4124fafa0c87e5ba5e692cfb54a1e360c674bf2a08aec1d7c2b2a285
7449f79f874733139da03a67f28ff7c7269cc3119d67c6774f28570f5e6fb6bf
648e9fd5969a03c20f2360ef9564629063f453b5a1b531a4528dc782b1aa9e29
df00dd519a2cbb2d981a84dbc402c465924668155185cff532fc223f53470c06
~~~
