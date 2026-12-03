# What four observed blocks nominate

Even with all four blocks drawn from the new one-term law, the exact deletion can lose the retrospective contest. Conditional on starting at \(U+V\) with an idle gate, the four-block search nominated \(V\) itself in only **31 of 8,192** independent episodes. A fresh test approved removal of the old pair in **68.62%** of episodes. It approved the exact one-term forecast in **0.33%**. A replacement can retire the old pair and immediately occupy the freed slot with a nuisance interaction. [Selection checker](check_selection.py) · [Class-wide edit gains](EDITS.md)

## Sampling one eligible decision

Fix the starting state independently of all five blocks. Draw four released 64-row blocks and one independent fresh 64-row panel under the registered signed-cube law. All outcomes are valid. For an addition episode start at \(U\), let the four released blocks consist of \(4-k\) from \(U\) followed by \(k\) from \(U+V\), and validate on fresh \(U+V\). For a retirement episode start at \(U+V\), change the generating law to \(V\), and use the identical schedule. Here \(U=+AB\) and \(V=-CD\) denote signed offsets. No earlier test occupies the slot. This design estimates what an eligible decision sees at each history composition; it does not condition on a running policy having reached that state.

The checker enumerates all one-edit neighbors and the current state. On the actual 256 released rows it sums each total, rounds to ten decimals, then applies fewer terms and canonical IDs to resolve ties. Only a strict improvement opens. It scores the original nominee on the fresh 64 labels. Separately, it evaluates the nominee's exact fresh-cube expected advantage on another block under the same law. This last gain compares future service of the accepted term with continued use of the parent for one block. It is zero after rejection. Common random numbers couple the different rows of the table; the 8,192 replications within each row are independent. The maximum binomial standard error of a displayed fraction is 0.56 percentage points.

| Edit and number of changed blocks in history | Opens, % | Exact new state nominated, % | Any pass, % | Exact new state passes, % | Harmful edit passes, % | Expected saving on one subsequent block, nats |
|---|---:|---:|---:|---:|---:|---:|
| Add, 0 | 99.68 | 0.00 | 2.45 | 0.00 | 1.67 | 0.009 |
| Add, 1 | 99.83 | 0.04 | 17.64 | 0.04 | 1.20 | 0.683 |
| Add, 2 | 99.99 | 3.52 | 66.28 | 2.97 | 0.35 | 2.840 |
| Add, 3 | 100.00 | 47.85 | 84.75 | 40.16 | 0.06 | 4.154 |
| Add, 4 | 100.00 | 95.15 | 84.01 | 79.72 | 0.00 | 4.669 |
| Retire, 0 | 9.36 | 0.00 | 4.14 | 0.00 | 0.06 | 0.176 |
| Retire, 1 | 54.92 | 0.00 | 45.76 | 0.00 | 0.00 | 1.993 |
| Retire, 2 | 96.35 | 0.00 | 79.16 | 0.00 | 0.00 | 3.447 |
| Retire, 3 | 99.98 | 0.12 | 72.60 | 0.12 | 0.00 | 3.163 |
| Retire, 4 | 100.00 | 0.38 | 69.89 | 0.33 | 0.00 | 3.048 |

Each fraction uses all 8,192 episodes as its denominator. “Harmful” means higher population loss on the fresh law than the incumbent. The table entries of zero record an observed frequency. For exact deletion with four new blocks, the 95% exact binomial interval is **0.257%–0.537%** for nomination (31 cases) and **0.217%–0.480%** for qualification (27 cases). Each next-block saving averages a known population gain over the sampled selection and validation decisions. Actual service must also wait for release and may encounter a different law. [Population-history timing benchmark](WINDOW.md)

## An observed winner and its expected gain

For candidate \(T\), let \(s_T=h+o_T\) be its issued logit, \(s_S\) the incumbent's and \(\theta_i\) the generating chance of a success on row \(i\). The exact observed benefit relative to conditional mean gain on a given panel is

\[
 G_{\rm obs}(S,T)-G_{X}(S,T)=\sum_i(Y_i-\theta_i)(s_{Ti}-s_{Si}).
\]

The feature-conditional gain \(G_X\) is the difference in sums of Bernoulli cross-entropies. An independent future cube also averages over inputs. Choosing the largest historical gain can make the historical residual positive even when all nontrivial candidates have higher future loss.

For example, when \(U\) remains the truth and \(S=U\), 99.68% of the four-block histories opened a test. Relative to unchanged service the chosen state improved the **historical 256-row total by 3.023 nats** on average. On independent 64-row blocks these choices had **−1.473 nats expected gain** and **−1.471 nats observed mean gain**. The next block was evaluated after the fresh threshold in a separate calculation. Only 1.22% of episodes passed; their unconditional expected effect on one more block was **−0.018 nats**. When \(U+V\) remained the truth and both slots were occupied, 9.36% opened and 0.073% passed. The different neighborhood geometry and candidate forecasts change the frequencies, although both incumbents were correct.

After all four historical blocks come from \(V\), the expected four-block ranking puts the exact state \(V\) first. The empirical rank instead optimizes over every legal \(V+C\) as well as states retaining \(U\). Against fresh \(V\), a falsely chosen small \(C\) can still cost less than continuing to serve the old full-strength \(U\). Of all 8,192 episodes, 68.62% both passed and removed the old *pair* entirely, counting replacements as well as literal deletions. The corresponding fractions for zero, one, two and three changed historical blocks were 0.01%, 0.95%, 17.87% and 56.45%. [Why a spare slot changes the contest](SPARE_SLOT.md)

The checker evaluates the nonlinear normalizers from the sign-even and sign-odd parts of \(\log(1+e^{h+a+dW})\) for \(W=\pm1\), and projects the linear outcome term onto the actual signed columns. An independent direct row sum checks all 525 or 521 neighborhood states on the first batch under both regimes. The native mode additionally reproduces four complete archived objective tables and their winners through the released head. The population risks use the class enumeration checked against every cell of the full cube. No study seeds or Spokane observations enter this diagnostic.

## A strict one-edit trap on a restricted input support

One-edit population search always succeeds on the registered independent cube. The conclusion can fail after a change in which feature combinations occur. Here is a finite dataset where the rule actually reaches a strict local minimum. Use seven binary signs, base ½, and let \(J=z_4 z_5,\ K=z_4 z_6,\ U=z_0 z_1,\ D=z_2 z_3\). Each block contains eight copies of every allowed sign vector. In six full-cube warm blocks, the label agrees perfectly with positive \(J\). In the next 16 full-cube blocks the number of successes per eight copies is \(4+2(J-K)\). The native model commissions \(+J\), then installs the two-term state \(J-K\) on both clocks.

For the final blocks restrict support to \(z_5=z_6\), and give each permitted input \(4+3(U-D)/2\) successes out of eight. The incumbent's two columns now cancel identically, so it issues the base. The two-edit alternative \(U-D\) **saves 0.158109585 nat per row**. Yet **every other one-edit neighbor costs at least 0.029390415 more nats per row**. Repeating these blocks leaves the incumbent in service forever without opening another review.

To see the gap, write the identical old sign as \(W=J=K\). A one-edit neighbor must retain either \(+W\) or \(-W\). The old pair columns are the only ones realizing \(W\) on this restricted cube. Changing only their net magnitude yields strictly positive logistic curvature. An unrelated sign has zero label moment unless it is \(U\) or \(D\), whose centered moments are \(3/16\) and \(-3/16\). For a retained unit and one fresh unit, the curvature cost over base is \(\frac12\log\cosh(1)\). The best gain for a different one-edit state is therefore the negative of \(\frac12\log\cosh(1)-3/16\); the full two-edit gain is \(2(3/16)-\frac12\log\cosh(1)\). The checker directly tests the half offsets, constants, all other legal columns, four-release rankings, and abstention throughout the support transition. These losses also give exact expected differences under uniform sampling on the restricted cube with the stated success proportions. This designed stream is separate from the 12-independent-sign study. [Native counterexample](check_local_minimum.py)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_selection.py --native
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_local_minimum.py
~~~
