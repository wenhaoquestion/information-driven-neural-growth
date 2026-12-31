# How many longer receiver ports suffice? · #188

Discovery writes, review checks. Offline round 014. Preserve [#100](../100-discovery/PROTOCOL.md)
and the [two-bit result](../176-discovery/README.md). Use public primary
literature, prior releases at [ef42da8a](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/ef42da8a78ba18c261ada223a4d69506d3b6943f)
and new offline mathematics only.

## Comparison fixed before testing

* A fair hidden bit chooses target order 012345 or 014523. Each class
  independently chooses a permutation and k distinct **receivers**
  before three shared readings, conditionally independent with error
  1/4 each. Pay 3/16 for calibration. Only the editable class can
  then change the permutation once at 2 per changed input. The longer
  port stays with the chosen receiver. Each class then chooses any
  mask of initially empty six-bit registers at 1/8 per site for service.
* Independent fair signs flip independently with probability 1/8
  between requests, independently of calibration and order. On each
  of four requests observe own sign, make two synchronous sends to
  the successor, then predict the mean of the two current signs
  preceding the site in the target order. The first reception can
  influence only the second send. Pay all 24 squared errors.
* Every send is a nonempty binary prefix word. The two endpoints
  must share the book choice before the send. Cap length at three
  for selected receivers and two elsewhere. Pay 1/40 per actual bit
  after the first, including the third. Clear all service state except
  the paid local writes. Allow arbitrary causal relays, lossy words,
  independent tapes and shared coins. No service feedback, timing
  signals or pooled memory. Design and temporary local work are free.
* Compare optimized expected full bills over all logs. Prefer retention
  in a tie, then fewer expected bits, fewer registers, lexicographic
  choices. Preserve all ties in bounds. A strict gap excludes a tie at
  that k. A conditional witness for just one placement cannot establish
  equality without a reduction covering the competing placements.
  Do not assume monotonicity of a difference of optima.

## Search and checks

Test one site first. Try asymmetric lossless recoding, selective
omissions, changes of the retained references and combining correlated
estimates. Compare the strongest released two-bit continuation with
three-bit Full and Tail. If necessary bound k using several ports.
Check all starting permutations with unlimited communication bounds.
Account for common books, both sends, receiver identities, the two
target orders, private registers and alternative placements. A single
illegal history invalidates a witness. Preserve unsuccessful controls.
Freeze any new programs and prediction rules before scoring by an
independent replay. Distinguish a constructive upper bound from a
global theorem. No field data or new forecast panel.

SHA-256 pins under research/adaptive_growth for the initial checks.
~~~text
228311fe4124fafa0c87e5ba5e692cfb54a1e360c674bf2a08aec1d7c2b2a285  88-discovery/PROTOCOL.md
e0ac7ee1fcb9c29d86ae8a25188ea12e0157fa6b6a02cb4545eccb2e64dfb763  88-discovery/DESIGN.md
746447aabf38e97157dc7daea4a1bb810d723812020af0fd6fa6853f0895a9c2  88-discovery/seal.sha256
7a0effaaae49c68bef0ed3c3d19193db7e5551a1d55fd3887c2c7432a7c47685  88-discovery/replay.py
648e9fd5969a03c20f2360ef9564629063f453b5a1b531a4528dc782b1aa9e29  88-discovery/bills.json
a4040c37d9a944b2670adac6239abcaa7a04c56e9874ecec93f83467a1324e1c  88-discovery/layouts.py
7449f79f874733139da03a67f28ff7c7269cc3119d67c6774f28570f5e6fb6bf  88-discovery/layouts.json
a08f2e38dda577b02d95df7854247b7694427c7a56cb4dce9f52157eaa8ac086  100-discovery/PROTOCOL.md
e3e58f04bfa4783e11ccba91433fc30f76bc2348b2c28d680d61fd9b3884a452  100-discovery/DESIGN.md
953ccdd208c036751a686c36d7e5cee394c31621868914c115212a0e2a15c596  124-discovery/TABLES.md
4bcc54ba0979e66fcc21c924a558d6d00c1abb58eafff353d93e1ce84734e710  124-discovery/replay.py
78a0928c5a715a758975d0587002747bb6295ba641e27a965809ccd3af896fcd  164-discovery/DESIGN.md
e088f11d1d97cbdbab959b8acf1df36946859aa8cddd7617a5cd1196d5927c45  164-discovery/TABLES.md
5292bb0205dd588651d5131de08b4d7d9aef1db7bf476acf58f37c46c8a93504  164-discovery/programs.json
55d5d07352914af4b177dcaf79336dcd2b9faa6bc065879f9db4502d28b9491a  164-discovery/replay.json
4d9135ae4c35d1f3f2f6aeb2f044f76956d6fef59c798cb5e9602cd42f62ea59  164-discovery/replay.py
b31a92be2b5663504ea1254e6cb2e2801dd4e51cfe08b200597a58326f50f99e  164-discovery/seal.sha256
b47fcf7947879881b24bdd9e3b7a63bd4b14e8a23270b36ae03bdfb40503268a  176-discovery/README.md
50a576b04fc3bcf73c073789e23ebad10d5786afff8a8c6a9fa04bd9711e1e21  176-discovery/scope.py
3a354e96f5b9fb32418111d030c9634cb0d5961e101373f84ea75ddaf194e24c  176-discovery/floor.json
b903a38b5d22660c71f8f8347215c02ea82329db71cb457b12a2920871a7bf6d  176-discovery/PROTOCOL.md
4490fd86a76f9ce00a74f3fa20e22035a0dc386ca75a0276f5304de174316221  182-scheduler/README.md
bcacad23503aa8cd4968911bb5ba329f8871e12a283fd8c66a7558b4b908ffc0  182-scheduler/verify.py
~~~
