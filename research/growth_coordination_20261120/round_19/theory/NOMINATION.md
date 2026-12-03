# When does a split pass on the strength of its parent refit?

On the uniform +1 law, a root refit is sufficient. Yet **3,804 of 4,096** isolated reviews installed a split. Of those 3,804, only **1,383** beat the history-fitted unsplit parent on the same confirmation panels, and only **522** had better population loss than that parent on a new issue. By contrast, on the heterogeneous law all **3,889** approved splits beat the refitted parent on both comparisons. These counts separate a gain over an outdated incumbent from a gain attributable to different predictions in its children. [Executable experiment](check_nomination.py) · [Complete counts](nomination.json)

## One opening with four released blocks

Each episode starts from the same **zero-offset root** and receives four fully changed, fully observed history blocks of 64 hours. It uses independent fair inputs, discordance and conditional side probabilities from the registered laws. Twelve predicates are available. Search ranks the 11 root offsets and all 121 child-offset combinations for each eligible predicate. Both children need discordant evidence. Rank conditional losses rounded to ten decimals, keeping the incumbent on a tie and then preferring the root and lexicographic candidates. The best unsplit parent and split are frozen when proposed.

The next four independent blocks supply the prospective evidence. Stop on either first crossing of \(\pm\log 10\), or on expiry. For approved splits compare their loss with the frozen parent on exactly the panels used before that stop. For the independent new-issue comparison integrate the conditional state probabilities over the full controlled input distribution. Neither future comparison is used to fit the split or the parent. Equal future gains within \(10^{-10}\) nat count as ties. Population gain on a new panel is a forecast-score quantity. The shift endpoint uses the selected assignments instead.

The input and outcome uniforms are shared across laws for each episode. The 4,096 episodes use a separate random seed, independent of the operational 24-seed run. A fixed root, fully changed history and one opening isolate the competition between a fresh parent fit and a split. The actual learner can commission a nonzero root, repeatedly try new edits and preserve a previously served topology. In this stationary-within-episode design changing the delay affects the first possible service issue, while the conditional law of the available independent confirmation panels stays the same.

| Law | Proposed split | Approved split | Approved split beat fitted parent on confirmation | Approved split has lower new-panel population loss than fitted parent |
|---|---:|---:|---:|---:|
| Heterogeneous \(+A\) | 4,096 | 3,889 | 3,889 | 3,889 |
| Uniform +1 | 4,062 | 3,804 | 1,383 | 522 |
| Hidden \(+AB\) | 4,096 | 117 | 117 | 1 |
| Shared volume | 4,096 | 101 | 100 | 0 |
| Stationary | 4,096 | 111 | 109 | 1 |

On the hidden law, the initial historical search nominated a potentially useful root predicate \(A\) or \(B\) in **701 episodes** despite its zero population gain as the first split. Just **17 of all 4,096** both nominated such a predicate and passed the gate (0.42%). That installs a partition on which a second edit might exploit the interaction. It does not yet represent the four-leaf response. The 117 approved hidden-law splits all scored above their fitted parent on the confirmation prefix selected by the stopping rule. Only one retained that advantage in population loss. Reusing successful confirmation evidence to assess the size of the benefit selects favorable fluctuations. [Population blind spot](SPLITS.md) · [Original hidden-law paths](HIDDEN_PATHS.md)

Before gating, the heterogeneous nominee gained a mean **13.659 observed nats over its fitted parent on 256 historical hours** and **3.174 expected nats on 64 new hours**. Under uniform change its mean historical advantage was +2.023 nats and its prospective advantage was −0.475 nat. Under stationarity the corresponding values were +1.999 and −0.523. The scanner searches many possible subdivisions, each able to improve the raw historical fit. Per-rate Monte Carlo standard errors for the full 4,096-episode denominator are at most 0.79 percentage points. The checker validates the grouped objective against direct original-row losses on every root and ordered stump candidate in test histories. [Matching the parent on original studies](PARENT_AUDIT.md)
