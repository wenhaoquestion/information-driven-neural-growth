# What did each confirmed repair buy after validation?

When the original +AB interaction was replaced by −CD, the replaceable slot saved **2,018.60 nats per seed** against permanently retaining the first accepted slot under the two-block release delay. All 24 paired streams improved. Every one of the 71 later installations reduced loss against retaining its preceding entry, both during its actual service and over the remaining horizon. The same fresh-validation rule had mixed downstream value when both interactions remained active. [Registered attribution](repair_attribution.md) · [Per-event and per-seed results](repair_synthetic.json)

## Complete controlled comparison

Each law and delay has 24 seeds and 294,912 scored cases. The table gives replaceable minus permanent mean loss in nats per seed. Negative favors replacement. The fourth column counts **only installations after the first shared fill** whose new entry lowered or raised cumulative loss over the remaining issues against holding the preceding entry. Those signed suffix differences add to the realized full-policy contrast. “Different slot” counts the observed scored cases for which the two arms actually served different entries. All paired loss differences before onset were zero. [Controlled protocol](../prototype/PROTOCOL.md) · [Released issue ledgers and summaries](../prototype/results/controlled.json) · [Suffix identity](repair_identity.py)

| Change | Delay | Mean nats [paired 95% interval] | Later changes, helped / hurt | Different-slot cases | Seeds won / tied / lost |
|---|---:|---:|---:|---:|---:|
| Replace +AB by −CD | 2 | −2,018.60 [−2,045.12, −1,992.09] | 71 / 0 | 237,760 | 24 / 0 / 0 |
| Replace +AB by −CD | 1 | −2,049.82 [−2,076.24, −2,023.41] | 72 / 0 | 240,960 | 24 / 0 / 0 |
| Reverse AB | 2 | −4,059.09 [−4,084.85, −4,033.34] | 96 / 0 | 239,552 | 24 / 0 / 0 |
| Reverse AB | 1 | −4,113.91 [−4,139.23, −4,088.59] | 96 / 0 | 242,624 | 24 / 0 / 0 |
| Remove AB | 2 | −1,020.06 [−1,033.82, −1,006.30] | 52 / 4 | 237,824 | 24 / 0 / 0 |
| Remove AB | 1 | −1,034.85 [−1,049.87, −1,019.84] | 56 / 7 | 240,896 | 24 / 0 / 0 |
| Retain +AB and add −CD | 2 | +12.08 [−3.30, +27.46] | 82 / 93 | 90,944 | 9 / 0 / 15 |
| Retain +AB and add −CD | 1 | +16.91 [+0.85, +32.97] | 112 / 121 | 97,536 | 6 / 0 / 18 |
| Stationary +AB | 2 | 0.00 [0.00, 0.00] | 0 / 0 | 0 | 0 / 24 / 0 |
| Stationary +AB | 1 | 0.00 [0.00, 0.00] | 0 / 0 | 0 | 0 / 24 / 0 |

## How the primary gain accumulated

With delay two, 23 seeds moved from +AB to +0.5AB, then to −0.5CD, and finally to −CD. The other seed moved directly from +AB to −0.5CD before strengthening it. The 47 intermediate changes contributed **−43,047.30 pooled nats** to the suffix identity. The 24 upgrades to the correct final amplitude contributed **−5,399.17 nats**. Their sum is the original −48,446.47-nat contrast. Counting just the period until each next actual change, the intermediate changes saved 1,536.56 nats and the final upgrades saved 5,399.17. Each calculation answers a different question about retaining successive entries. [All signed event exposures](repair_synthetic.json)

For the 71 effective changes, the incumbent-minus-challenger gain ranged from 2.335 to 13.145 nats on the 64-case test blocks, above the ln 10 hurdle. Their total validation gain was 385.77 nats. That evidence was already settled before service began. The median change first achieved a cumulative future saving on its first effective issue. All 24 seeds eventually served exactly −CD. Median delay from onset to that service was 14 blocks under delay two and 11.5 under delay one. The correct entry covered 3,471 and 3,563 of 3,840 post-change seed-blocks, respectively. [Seed timelines, payback dates, and denominators](repair_synthetic.json)

## Exceptions, exposure and cost

With both edges present, 173 of 175 later changes under delay two switched between the two generating one-slot entries. Write \(U=z_Az_B\) and \(V=-z_Cz_D\). They are independent fair signs and exchangeable given the supplied base. Both the true logit \(h+U+V\) and the input law are invariant to swapping \(U,V\). Therefore the two complete one-term alternatives have identical expected future loss on this design, including after selection using earlier independent blocks. Those 173 changes produced +276.08 pooled nats of realized suffix loss. Of all 175 later changes, 114 hurt during their actual service up to the next transition. Seventy once had a negative cumulative new-minus-old loss against holding the predecessor but finished with a positive suffix loss. The removal law also had individually harmful changes despite 24/24 winning streams. [Per-event results](repair_synthetic.json)

Four additional additive-law qualifications under delay two and two under delay one arrived only at terminal settlement. They had **zero served cases**. Four effective additive-law changes in the final four issues under delay two had a summed suffix of −12.80 nats. Under delay one, six such changes summed to −3.20. The other laws had no terminal qualification and no later changes in this last-four-block window. Stationary streams had the same first installation and identical service throughout, even as the replaceable search kept processing new labels. [Eligibility and terminal settlement](../prototype/PROTOCOL.md) · [Exposure counts](repair_synthetic.json)

On the primary law the replaceable arm updated its scores on 192 scored blocks per seed, compared with 0.5 on average for the permanent arm. This cost **811,008 vs 2,112** score-update pair products, or 3,256,320 vs 8,480 logical candidate-case scores. Sign symmetry reduced the actual four-offset log-loss evaluations to 49,152 vs 128. The two arms each served 12,128 nonempty pair products on average and reached 6,760 peak numeric bytes with delay two. The replaceable arm opened 6.42 reviews per seed vs 1.25 and evaluated 410.67 vs 80.00 shadow forecasts. Accounting includes terminal processing for the original scored blocks. The audit checked all five laws under both clocks by rescoring fixed entries against the original issued base. No policy fits were needed. The intervals describe variation across the 24 synthetic seeds. [Runnable audit](repair_synthetic.py) · [Loss and resource receipt](repair_synthetic.json)
