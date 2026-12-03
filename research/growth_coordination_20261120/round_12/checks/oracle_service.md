# What the correction actually served cost on a fresh block

On the replacement law, switching the correction saved **2,021.63 expected nats per seed** under the two-block release delay. The realized saving was **2,018.60 nats**. On the additive law, two true interactions persisted, so even the best permitted single correction incurred **900.56 nats per seed** against the true probabilities. The replaceable policy spent only **0.11 nat** more than permanent in expected loss from its choices of entry under this law. Of the observed 12.08-nat difference, 11.75 nats came from which labels materialized. All figures in this report concern the 160 shifted blocks unless stated otherwise. [Registered service audit](oracle_service_protocol.md) · [All seeds and both release clocks](oracle_service_results.json)

### Capacity versus time spent serving a suboptimal entry

All 24 permanent policies first installed the original **+1 AB**, which was correct when installed. With a two-block delay it first served on scored block 3 for 20 seeds, block 5 for two, and block 7 for two. With one-block delay it first served on block 2 for 20 and block 3 for four. It remained in service on every one of the 160 post-change blocks on every seed. This makes replacement, reversal and removal tests of *obsolescence after a correct installation*. On the additive law +1 AB remains tied with −1 CD for best permitted entry. [First installations and exposure](oracle_service_results.json)

| Post-change law | Best allowed entry | Unavoidable nats per 64-row block | Nats per block retaining +1 AB, including capacity | Replaceable mean excess above capacity over 160 blocks, delay 2 / 1 | Median blocks before first optimum, delay 2 / 1 |
|---|---|---:|---:|---:|---:|
| Replace AB with −CD | −1 CD | 0 | 13.279 | 102.98 / 70.38 | 14 / 11.5 |
| Reverse AB | −1 AB | 0 | 26.558 | 172.29 / 117.88 | 18 / 16 |
| Remove AB | Empty | 0 | 6.822 | 55.70 / 40.68 | 14 / 11.5 |
| Add −CD, retain +AB | +1 AB or −1 CD | 5.628 | 5.628 | 0.11 / 0.32 | 0 / 0 |
| Keep AB | +1 AB | 0 | 0 | 0 / 0 | 0 / 0 |

All replaceable runs reached an optimum. On delayed replacement the audited 3,840 shifted seed-blocks included 125 at +1 AB, 65 at +0.5 AB, 179 at −0.5 CD and 3,471 at −1 CD. Every excess nat above capacity occurred before the first −1 CD. On delayed removal, returning to a suboptimal entry *after* first reaching empty added 1.67 nats per seed. On delayed additive, 2,419 blocks used +1 AB and 1,417 used −1 CD. Only four used a suboptimal entry, +0.5 AB. The immediate selector incurred 66.85 expected excess nats on delayed replacement, while the warm-fixed and permanent rules each incurred 2,124.62 and the uncorrected base incurred 1,033.13. [Per-block service states](oracle_service_blocks.npz) · [All five single-entry policies](oracle_service_results.json)

### Why expected and realized differences can disagree

Each cell below is the mean post-change total in nats per seed, replaceable minus permanent. The shared capacity floor cancels. “Service” averages over a fresh block of inputs and outcomes for the entries actually chosen. The input contribution changes the expectation to the features that actually arrived. The final residual records the current labels. Negative favors replaceable. [Per-seed terms and label variance](oracle_service_results.json)

| Law | Delay | Service | Input contribution | Label residual | Realized |
|---|---:|---:|---:|---:|---:|
| Replacement | 2 | −2,021.634 | +0.153 | +2.877 | −2,018.603 |
| Replacement | 1 | −2,054.238 | −0.149 | +4.563 | −2,049.824 |
| Reversal | 2 | −4,076.941 | −2.083 | +19.930 | −4,059.094 |
| Reversal | 1 | −4,131.354 | −2.096 | +19.537 | −4,113.913 |
| Removal | 2 | −1,035.788 | +0.230 | +15.496 | −1,020.062 |
| Removal | 1 | −1,050.809 | +0.206 | +15.750 | −1,034.853 |
| Additive | 2 | +0.108 | +0.217 | +11.752 | +12.077 |
| Additive | 1 | +0.324 | +0.181 | +16.404 | +16.909 |
| Stationary | 2 and 1 | 0 | 0 | 0 | 0 |

For a served entry $e$, let $K_e$ be its population mean Bernoulli KL divergence from the true probability $p_*$ to its forecast, and let $K_{\min}$ be the best single-entry value. A block contributes $64K_{\min}$ in capacity cost and $64(K_e-K_{\min})$ for the chosen entry. Subtracting $64K_e$ from the sum of the 64 row-specific KL values gives the input contribution. On a row with observed outcome $Y$ and issued probability $q_e$, the remaining term is $(Y-p_*)[\operatorname{logit}(p_*)-\operatorname{logit}(q_e)]$. The four components sum to actual loss minus the full-law oracle’s loss on that row sequence. Past label noise still affects subsequent choices. The calculation holds the observed service history fixed at each issue, without fitting an alternative policy or conditioning the fresh-input expectation on future service decisions. [Implementation](oracle_service.py)

The calculation independently enumerated all 265 entry risks on the complete 8,192 input and baseline configurations and cross-checked a five-sign reduction against those risks. It reproduced the published additive capacity gap and stale replacement cost, checked the archive and forecast hashes, rebuilt the issued one-slot probabilities, and matched the published full, pre- and post-change repair contrasts on all 120 streams under both clocks. The block archive records 230,400 policy-blocks, including the first 32 scored blocks on the warm law, and includes the conditional label variance for each paired repair contrast. The all-entry probability bank has its own attainable loss range. [Population risks](oracle_service_population.json) · [Capacity derivation including bank bounds](../theory/CAPACITY.md) · [Delay calculation](../theory/DELAY.md)
