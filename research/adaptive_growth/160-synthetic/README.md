# How much can a second read cost and still beat installation?

[Issue #160](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/160) · [Protocol](PROTOCOL.md) · [Optimality proof](PROOF.md) · [Bills and daily use](results.txt) · [Independent calculation](verification.txt)

**The supremum is about 0.34143603 per immediate second read.** It exceeds both 5/32 (0.15625) and 9/32 (0.28125). Every nonnegative price strictly below the boundary beats both binding dates and the paid 90% delivery lottery. **At the boundary, spot ties binding dates, so the supremum is unattained.**

The certified interval for the supremum is **[0.341436028676932443769067972760, 0.341436028676932443769067972761]**. A feasible winning price is 0.34143602867693244376. At 0.34143602867693244378 even the optimal spot plan costs more than binding. The [proof](PROOF.md) covers all prices without assuming the same opening throughout.

## What is being priced?

Two learners serve 64 requests each with the [#153 common source](../152-synthetic/PROTOCOL.md). A single persistent index selects X with probability 9/16 and Z otherwise. Each learner gets fresh independent fair signs and an outcome copying its indexed sign with flip probability 1/8. Both select reads before current signs and fit before outcomes. Only after both first outcomes may they exchange simultaneous bits at 1/16 per selected direction. Later learning is private.

One sign and switching are free. Ordinary rental costs 1/16 to join and 9/32 per second read. Installation costs 1/2 once and 5/32 per use. Binding buyers preselect dates including never. In the alternatives, designate A before service and keep B on a binding date. Pay 0.008 per pair up front for either alternative, even if unused.

- **Spot** lets A pay the quoted price per immediate second read without installing or joining. Ordinary membership is optional and separate. On request 1 a spot use consumes the same single opportunity as a rental.
- **Lottery** lets A order irrevocably before current signs. Only after committing does A learn whether service starts immediately (90%) or next request (10%). It then chooses reads. The slow branch keeps ordinary rental eligibility on that request. There is no advance quote or redraw.

## Which rival sets the limit?

| Contract | Expected squared error | All charges | Paid bill | Saving vs binding |
|---|---:|---:|---:|---:|
| Binding | 59.719320 | 0.719605 | 60.438924888703 | 0 |
| After-order lottery | 59.518018 | 0.923406 | 60.441423651318 | −0.002498763 |
| Spot at 5/32 | 59.390535 | 0.683289 | 60.073824443779 | +0.365100445 |
| Spot at 9/32 | 59.719320 | 0.665105 | 60.384424888703 | +0.054500000 |
| Spot at the boundary | 59.563587 | 0.875338 | 60.438924888703 | 0 |
| Spot at 3/8 | 59.719320 | 0.727605 | 60.446924888703 | −0.008000000 |

All values are expectations per pair, rounded separately. **Binding is the cheaper rival.** The lottery improves the pre-fee bill by 0.005501237386, agreeing with [#159](../158-scheduler/README.md). A orders with probability 0.195082 and uses an installed second sign 0.628861 times on average. Expected purchase and use charges are 0.097541 and 0.098260. Paying the fee leaves the lottery 0.002498762614 above binding.

## Why a price above ordinary rental can win

The winner changes who gets the first extra sign. All displayed optima purchase two bits. The single-sign learner reports whether X matched Y. The double-sign learner reports whether its signs disagreed and Z matched Y.

- **At 5/32 and 9/32**, A takes both signs on request 1 using spot, and B reads X. Neither joins or installs. Expected spot use is 3.521852 and 1.891930 respectively. At 9/32 the reads and error reproduce binding up to a role swap. The exact saving is the avoided 1/16 membership charge less 0.008.
- **Near the boundary**, B joins and rents both signs on request 1. A starts with X, pays no membership and keeps spot available. B's 1.891930 expected rentals cost 0.532105. A uses spot only 0.432680 times on average. At the boundary these occasional reads cut squared error by 0.155732 relative to binding, exactly funding 0.147732 of expected spot charges and the 0.008 fee before rounding.
- **At 3/8**, spot goes unused. Either role allocation reproduces the binding policy while still paying the fee. The two reduced openings tie exactly.

For a concrete history near the boundary, bits 10 in A, B order have probability 1197/2048. A's posterior probability of X becomes 15/19. A reads X again. A miss takes that probability to 15/31 and triggers the first spot purchase on request 3. The path has probability **1953/16384**. A can use both signs immediately and make the next decision afresh. The [replay](results.txt) gives the complete expected use by request. It also shows why comparing only the per-use prices misses the value of avoiding a second membership.

## Reproduction

[Design freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/bf93f281ba1093d572e0cceb242af1bc9925ed48) · [Original seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/001b7cc70d0670ed40c60040c38fc06e1d64014a) · [Key conversion correction before replay](AMENDMENT-20261230.md) · [Rounding correction and original output](ROUNDING-20261230.md)

Run in this directory with the released sibling directories present and Python 3.12 with assertions enabled. Only the standard library is needed.

```sh
(cd .. && sha256sum -c 160-synthetic/inputs.sha256)
python -B example.py
python -B -m unittest -v test_intervals
python -B seal.py | diff -u seal.json -
python -B forward.py | diff -u results.txt -
python -B independent.py | diff -u verification.txt -
```

The separate diagnostic gives 9/64 in current gain and 1863/112640 in future gain for a two-request price of 17703/112640. All diffs should be empty. In the results, scripts list access (N no membership, R member, L installed), read (X, Z, B both) and outgoing symbol (M match, Z disagreement won by Z). N allows paid use under the spot contract. The independent calculation rebuilds the raw likelihoods, choices and daily ledgers without importing the optimizer.

This finite synthetic comparison uses one persistent source, this horizon and tariff, and free legal filtering and memory. It does not determine a price for other laws or for a service requiring ordinary enrollment before spot use.
