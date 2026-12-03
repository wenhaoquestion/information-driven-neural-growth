# What happens after four blocks nominate an edit?

After four receipts from the final \(V\)-only law, an incumbent \(U+V\) opened a review in all 8,192 independent decision episodes. Only 33 episodes nominated direct deletion. All other episodes nominated replacements. The standard joint test selected exact \(V\) in 27 episodes. The separate gate with fallback selected it in 6,355. An incremental veto by itself selected it in the same 27 as the standard gate. The experiment imposes the idle state before sampling its four historical blocks. A deployed learner’s presence in that state can itself depend on the outcomes in those blocks. [Experiment and native cross-check](check_selection.py)

## Independent episodes

One episode draws five independent blocks of 64 rows using the registered exogenous offset, signs and common outcome uniforms. We fix the main-effect coordinate at 0 and the oriented pairs at \(U=+z_1z_2,\ V=-z_3z_4\). The deployment randomizes their locations, which can affect lexicographic ties. The learner ranks its incumbent and all 520 legal one-edit alternatives by four released blocks’ total loss, rounded to ten decimals. Fewer entries then lower signed-ID tuples break ties. A tie with the incumbent opens no review. The fifth block contains fresh outcomes and uses its original base. All four rules use exactly the same nominees and labels. The experiment checks every chosen branch against the native decision function, and four complete historical objective tables against the native search. [Native rules](../prototype/API.md) · [Four-block scoring and full-cube integration reused from Round 14](../../round_14/theory/check_selection.py)

The table gives counts per 8,192 episodes. “Exact” means the chosen function equals the generating probability on every future input. “Gain” is the expected reduction in natural-log loss from changing the incumbent on **one future 64-row block**, averaged over every episode, including no change. We integrate over all future inputs and labels at the chosen state. The last column is the paired gain over standard, with one Monte Carlo standard error from the independent episodes. Later reviews can change either policy’s state again.

| Starting state, validation and service law | Policy | Changes | Cut fallbacks | Exact | Gain over starting state | Gain over standard ± SE |
|---|---|---:|---:|---:|---:|---:|
| \(U+V\), four \(V\) receipts, continue \(V\) | Standard | 5,691 | 0 | 27 | 3.030 | 0 |
| | Stricter joint | 5,184 | 0 | 27 | 2.760 | −0.269 ± 0.012 |
| | Incremental, no fallback | 154 | 0 | 27 | 0.087 | −2.943 ± 0.023 |
| | Incremental with fallback | 6,482 | 6,328 | 6,355 | 4.591 | +1.562 ± 0.021 |
| \(U+V\), two \(U+V\) then two \(V\) receipts, continue \(V\) | Standard | 6,543 | 0 | 1 | 3.478 | 0 |
| | Stricter joint | 5,860 | 0 | 1 | 3.115 | −0.363 ± 0.013 |
| | Incremental, no fallback | 35 | 0 | 1 | 0.019 | −3.459 ± 0.019 |
| | Incremental with fallback | 6,206 | 6,171 | 6,172 | 4.412 | +0.934 ± 0.019 |
| \(U+\tfrac12V\), four \(U+V\) receipts, continue \(U+V\) | Standard | 2,160 | 0 | 2,158 | 0.362 | 0 |
| | Stricter joint | 1,221 | 0 | 1,220 | 0.205 | −0.157 ± 0.005 |
| | Incremental, no fallback | 1,220 | 0 | 1,220 | 0.205 | −0.157 ± 0.005 |
| | Incremental with fallback | 1,221 | 1 | 1,220 | 0.204 | −0.158 ± 0.005 |

With two retired-phase history blocks, the learner opened 7,900 reviews, including 7,899 replacements. With four coexistence blocks and a half-strength \(V\), it opened 7,820 and all were replacements. In coexistence, raising the joint threshold accounts for the entire difference of 938 exact repairs between standard and separate in this experiment. Whenever the strict gate approves strengthening an existing half coefficient to the full coefficient of the same sign, the incremental test also passes, for every possible set of observed labels. [Coefficient proof](STAGED.md)

To isolate a release delay across a phase change, keep the coexistence rankings and validation labels fixed and let the first effective service be governed by \(U\) alone. The same decisions now change loss relative to keeping \(U+\tfrac12V\) by a **cost** of 1.147 nats for standard and 0.649 for fallback. Fallback thus saves 0.498 ± 0.015 relative to standard on the first service. With coexistence continuing it costs 0.158 ± 0.005 on the same contrasts. The change in sign comes entirely from which probability law scores the future issue. A terminal release scores zero such issues. [Conditional design and seed](check_selection.py)
