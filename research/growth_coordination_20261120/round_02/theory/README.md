# When local split decisions beat one global decision

**Verdict for the lead.** With exactly two new splits in *different deployment leaves*, local weighting wins precisely when hard growth helps on one route and hurts on the other. When the second split is a *descendant* of the first, local weighting wins precisely when keeping the intermediate tree beats growing it fully. A nested win therefore gives different evidence about sharing preferences across routes. Throughout, **\(\Delta=L_{\rm local}-L_{\rm global}\)** is cumulative natural log loss over the entire scored deployment. Negative favors local weighting. [Comparison and proof](COMPARISON.md)

| Deployed replay | New gates / affected deployment leaves / nested gates | Frozen | Hard | Global | Local | \(\Delta\), nats |
|---|---|---:|---:|---:|---:|---:|
| Different leaves, opposite preferences | 2 / 2 / 0 | 251.09794 | 146.96738 | 147.66053 | 123.41334 | **−24.24719** |
| Different leaves, both favor hard growth | 2 / 2 / 0 | 373.10955 | 114.96777 | 115.66092 | 116.35407 | **+0.69315** |
| Nested, interaction reverses | 2 / 1 / 1 | 107.69001 | 115.59392 | 108.38279 | 108.09905 | **−0.28374** |
| Nested, interaction lasts | 2 / 1 / 1 | 156.96810 | 81.81465 | 82.50780 | 83.20095 | **+0.69315** |

In the first replay, retaining hard growth only on the favorable route costs **122.02705 nats**. Local weighting finishes within **1.38629 nats** of that choice, one \(\ln2\) allowance per exposed gate. The global mixture backs only the two endpoint policies. In the nested reversal, the intermediate tree costs **108.11043 nats**. Freezing wins overall, yet local still beats global because it assigns some probability to this intermediate tree. [All prefix checks and pruning losses](check_mixtures.json)

The one-bit allowance is a log-loss price. The implementation also keeps five parent weights and one log odds per new gate, **48 bytes** of numeric payload over hard growth. Each later visit through that gate requires one extra parent forecast and update. On nested paths those operations accumulate by depth. [Cost accounting, including a state-sharing global comparator](../reversible/costs.md)

**Implication for sharing.** Agreement across deployment leaves can make pooling worthwhile. In the aligned two-leaf replay it saves almost exactly one \(\ln2\) charge. Enforcing agreement costs 24.25 nats on the otherwise matched heterogeneous replay. A prospective test can score an equal-prior mixture of the local and global predictors on the same records. Its extra loss against the better of those two policies is at most \(\ln2\) for the whole deployment. Track how many original deployment leaves are affected as well as how many descendants open. These deterministic replays establish the mechanism. They leave the frequency of route agreement in deployment to measurement. [General sign criterion and sharing prior](COMPARISON.md)

A combined replay opened **three** new gates in **two** deployment leaves, including **one** nested gate. Giving each original leaf its own hard/frozen weight contributed **−24.24713 nats** against the global mixture. Additional weighting within leaves contributed **+0.69315**, giving **−23.55398 nats** in total over 1,024 scored visits. Six independently rebuilt pruning likelihoods reproduced the decomposition on every prefix. [Decomposition check](check_decomposition.py)

## Reproduce

From the project root, run the following command with the project Python environment and NumPy. It prints the saved JSON. The script replays the deployed reversible model, rebuilds fixed pruning forecasts from raw observations, and compares both mixtures on every scored prefix. The largest absolute discrepancy among its checks was \(2.28\times10^{-13}\). All four streams open their splits through the original evidence rule. The disjoint fixtures fit one split before deployment and score 512 subsequent cases. The nested fixtures deploy at the root and score 149 or 240 cases. [Check script](check_mixtures.py) · [First synthesis](../../SYNTHESIS.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_02/theory/check_mixtures.py
.venv/bin/python -B research/growth_coordination_20261120/round_02/theory/check_birth_cost.py
.venv/bin/python -B research/growth_coordination_20261120/round_02/theory/check_decomposition.py
~~~

The second command verifies how the attainable gap depends on the state at promotion. With two disjoint gates and the same 1,024 subsequent visits per site, local minus global changed from **−9.22** to **−51.13 nats** as balanced pre-change visits per site increased from 256 to 65,536. [Construction and bound](COMPARISON.md) · [Birth-state replay](check_birth_cost.py)
