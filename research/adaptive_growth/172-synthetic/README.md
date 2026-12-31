# Three pairs are enough to make a shared read budget pay

[Issue #172](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/172) · [Protocol](PROTOCOL.md) · [Optimality proof](PROOF.md) · [Bills and balance transitions](results.txt) · [Second calculation](verification.txt)

**Three is the smallest profitable bank.** Give $m$ independent pairs a total of $m$ spot reads, charge 1/3 per exercise and collect 0.008 from each pair before service. Two pairs save money against separate rights but still lose to binding dates by 0.000125673. Three pairs save 0.003464561 against binding dates and 0.010588638 against separate rights. A [grouping argument](PROOF.md#larger-banks) extends the strict win to every $m\ge3$ under this law.

| Pairs | Binding dates | One right each | Shared bank | Unlimited | Binding minus bank |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 60.438924889 | 60.441299581 | 60.441299581 | 60.434483312 | −0.002374692 |
| 2 | 120.877849777 | 120.882599162 | 120.877975451 | 120.868966625 | −0.000125673 |
| 3 | 181.316774666 | 181.323898743 | 181.313310105 | 181.303449937 | +0.003464561 |

These are **total expected bills**, including squared error and all payments. Lower is better. Each column is optimized separately and rounded after summing. [Directed bounds](results.txt) resolve every displayed sign. With one pair the two capped contracts are identical. The released [single and repeated access results](../170-scheduler/README.md#a-controlled-comparison-of-timing-and-reuse) agree to their printed precision.

## What pooling buys

Each learner predicts 64 outcomes from fresh signs. Which sign matters stays fixed within the pair. Buying the second sign can change both today's prediction and what the learner knows tomorrow. The bank lets a learner with ambiguous evidence exercise several times while another exercises zero times. Neither can see the next pair's evidence. Only unused rights pass forward.

All cases select the same opening. A reads X. B joins and rents both signs. After predicting and observing their outcomes A sends whether X matched, and B sends whether the signs disagreed and Z matched. **Neither installs, even in the binding benchmark.** Binding permits immediate purchase, later purchase or never. Pooling improves on the best such contract. It does not displace an installation that the benchmark would actually buy. With no remaining rights or with binding dates, swapping learners gives an exact tie. Every positive balance has a unique winning opening up to the symmetries in the [proof](PROOF.md).

### Why two lose

The first pair saves 0.000590558 against binding. Price the second pair at its actual starting balance.

| Rights left | Probability | Conditional saving against binding | Contribution |
| ---: | ---: | ---: | ---: |
| 0 | 0.125859 | −0.008000000 | −0.001006872 |
| 1 | 0.104826 | −0.002374692 | −0.000248930 |
| 2 | 0.769315 | +0.000701366 | +0.000539571 |

The second pair loses 0.000716231 on average. Dropping the partly depleted case would reverse the sign of the two-pair decision if its contribution were set to zero. Charging only when a right remains also changes the comparison.

### Why a low average can coexist with expensive refusals

Under unlimited access the mean is just 0.640004 spot reads per pair. With three shared rights the group uses only 1.197651 on average, yet empties the bank with probability 0.241501. The last pair starts empty with probability 0.141289. In that case it still pays the fee and receives the full no-spot service.

| Pair in order | Starts empty | Expected spot reads | Cost of refusals when empty | Cost of saving rights | Excess over unlimited |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0.415906 | 0.001785496 | 0.000502958 | 0.002288454 |
| 2 | 0.059051 | 0.404212 | 0.003023646 | 0.000206695 | 0.003230341 |
| 3 | 0.141289 | 0.377532 | 0.004311670 | 0.000029703 | 0.004341373 |

The last pair can save a right for a later request of its own. We price each difference from unlimited service at the belief actually reached by the bank, including the value of future evidence. These [costs telescope](PROOF.md#where-the-cost-of-refusal-enters) to the total gap of 0.009860168. They are already in the shared bill. For three pairs, squared error is 178.731277129, membership, messages and rentals cost 2.158816113, spot uses cost 0.399216863 and option fees cost 0.024.

This is a synthetic result for the [specified signal law, information timing and prices](PROTOCOL.md). The bank grants immediate access without ordinary enrollment. Changing those terms, the independence of pairs, free memory or the horizon could change the threshold. For larger groups we bound the optimum without solving for its exact value.

## Reproduction

[Protocol freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/252149046d32826e2f9bbf1cf69c850b03656e58) · [Policy seal before replay](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/9d5baf5b158da51e4c2bcf92d5f359994e72a6fe)

Run in this directory with the [released sibling files](inputs.sha256) present. Use Python 3.12 with assertions enabled and the standard library.

```sh
(cd .. && sha256sum -c 172-synthetic/inputs.sha256)
python -B example.py
python -B seal.py | diff -u seal.json -
python -B replay.py | diff -u results.txt -
python -B check.py | diff -u verification.txt -
```

All diffs should be empty. [check.py](check.py) is the shortest decisive self-check. It reconstructs the actions, openings, balance distributions and bills with a second recursion. The isolated arithmetic diagnostic in the protocol gives 65/8 versus 8. [example.py](example.py) verified it locally by enumeration, including the choice to spend one of two rights on first demand two. That small example checks the allocation logic only.
