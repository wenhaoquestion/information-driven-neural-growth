# Installed shortcuts at the two-hop deadline · #39

Round 002. Discovery is the sole writer. Independent checker **review**.
New mathematical comparison on the public six-site example from #31.
No new samples, forecasting, field data, random seeds or held outcomes.
The inputs and two endpoint benchmarks were already public before this
freeze. No intermediate-budget results have been enumerated.

## Inputs and competing explanations

Use only public mathematics and the released
[law and costs](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/336f8df40f92d8c2ca16779669dc7c3f05b2e1f9/research/adaptive_growth/24-discovery/PROTOCOL.md)
and [primary receipt](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/336f8df40f92d8c2ca16779669dc7c3f05b2e1f9/research/adaptive_growth/24-discovery/results.json)
at 336f8df40f92d8c2ca16779669dc7c3f05b2e1f9.
SHA-256 of the receipt is
`2517bd52480c998bcc39028e94642850e4c57925853c5af227c50e0c3ec313a9`.
Compare [Figiel et al., SpiderDAN, §2](https://arxiv.org/pdf/2411.11426#page=2)
on matching augmentation for mean distance. Our objective is prediction
by a deadline, with the initial layout chosen jointly with the spares.

H0 says all three free links in the published union are necessary to erase
the advantage of editing. A fixed bill at or below 2355/448 with fewer
spares refutes H0. My prediction is that a single spare suffices for that
comparison, while all three are necessary to attain the full-input bill
33/14. Also test whether simply taking a subset of the published union
is optimal. An off-cycle or interacting pair of shortcuts could improve
on that construction. Prove or exclude any such benefit.

## Scope of the fixed search

* Label sites 0 through 5. The oriented target orders are (0,1,2,3,4,5)
  and (0,1,4,5,2,3), with wraparound. A fair persistent bit selects the
  order. Targets average the two preceding signs in that order. Each
  request starts with an independent fair sign at each site. Use four
  independent requests and all six outputs within each.
* Install once before observing the log. Take any directed permutation
  on the six sites, including self-loops and short cycles. A spare installs
  one extra directed arc and supplies one extra output port at its tail
  and one extra input port at its head. No reassignment of the base wires.
  Extra arcs may share endpoints and may relay through each other. Enumerate
  all subsets of zero through three distinct nonbase arcs, including loops.
  Parallel duplicates cannot help given unrestricted messages. Report
  both exact counts and optima for budgets of at most s, s=0,1,2,3.
  Count labeled (base, spare set) designs, not distinct graphs after
  forgetting which wires are spares.
* Give every policy the same three noisy sign measurements, error 1/4,
  costing 3/16 in total. All computation, memory, message precision and
  adaptation of local functions to the log are free. Allow two synchronous
  rounds per fresh input, one directed hop per round. No early labels,
  third hop, global fresh reads, changed site identities, or hidden
  switching of endpoints. Reprice the released optimized editable
  permutation at two per changed incoming wire. It has no permanent spares.
* Primary score is exact expected sum of 24 squared errors plus measurement
  and edit charges. Free spares initially. Also determine the lower envelope
  with any common nonnegative installation price per spare for the horizon.
  Report ties. Ties count as erasing the edit advantage. Show all budgets
  on the envelope including point ties. Prefer fewer spares for choosing
  a witness, then lexicographic order by base successor tuple and sorted
  (sender, receiver) list. Stay on the initial permutation for edit ties.

## Decisive tests

1. Derive conditional risk from the observable signs for any fixed layout.
   Enumerate all base and spare choices. Compare with the best subset of
   the opposite jumps added to either target cycle. Record optima, tie
   counts, witnesses and the minimum sufficient budgets for both thresholds.
   Any cheaper allowed layout defeats the indicated optimum. Reproduce
   both known endpoints or treat the comparison as failed.
2. Independently of the counting formula, implement two rounds of local
   messages for each winning design. Enumerate all eight calibration logs,
   both hidden states and 64 fresh inputs. Seal the complete table of
   predictions indexed by design, log, input and receiver before joining
   target values. Score a single request exactly and multiply its expectation
   by four by linearity. No simulation or sampling uncertainty. Recover the
   editable benchmark using the released rule and the same logs. Preserve
   discrepancies and negative findings. All arithmetic and ties exact.
3. Keep resource use to one CPU thread. Separate post-freeze analytical
   generalizations from the registered finite comparison. Do not infer
   hardware performance or a general necessity of rewiring.
