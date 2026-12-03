# Which edit improves expected loss?

With the registered independent inputs and a stable phase, **every mutable-two state can reach the true function in at most two best-neighbor population edits**. There are no other local minima. A finite history spanning a change can favor a half-sized edit even though every true coefficient has magnitude one. On the primary add-then-retire stream, restricting a model to one term costs at least **360.22 expected nats** during coexistence. Protecting a correct warm \(U\) costs at least **559.83 expected nats** after \(U\) disappears. These are capacity costs before ranking noise, release delays or validation failures. [Round design](../BRIEF.md) · [Executable enumeration](check_edits.py)

## Exact risk and a complete edit rule

Write \(h=L+0.65z_0\), with \(L=\pm0.4\) independent of the twelve fair input signs. Relabel the hidden pairs and take \(U=+z_1z_2,\ V=-z_3z_4\). For a state \(S\), write \(x_S=\sum_{e\in S}d_eW_e\) for its signed offset. In a phase with true logit \(h+t\) and \(p_*=\sigma(h+t)\), its expected marginal log loss per row is
\[
 R_t(S)=E[\psi(h+x_S)-p_*(h+x_S)],\qquad \psi(u)=\log(1+e^u).
\]
This also applies conditionally to a history-selected state before a fresh IID input. Any two distinct pair characters are independent fair signs, and the pair is independent of \(h\), even when the two edges share a feature. Larger collections can satisfy parity constraints. For \(\mu_e=E[p_*W_e]\), only the true edges have nonzero moments. In the one-signal phases their signed magnitude is \(m_1=0.207482195647\). In the two-signal phase it is \(m_2=0.179062630201\) for each, with opposite signs on the two unsigned products. [Full-cube reduction](../../round_13/theory/CAPACITY.md)

To evaluate an edit, retain the shared term of magnitude \(c\), taking \(c=0\) if none remains. Treat an insertion as replacing empty and a deletion as replacing by empty. Define independent fair signs \(X,Y\) and
\[
 k_c(s)=E[\psi(h+cX+sY)-\psi(h+cX)],\qquad
 F_c(e)=d_e\mu_e-k_c(|d_e|),\qquad F_c(\varnothing)=0 .
\]
For removal of entry \(e\) and insertion of \(f\), the gain \(R_t(S)-R_t(S')\) is **exactly \(F_c(f)-F_c(e)\)**. Only the independence of each changed entry from the retained edge is needed. The outgoing and incoming entries can have the same pair. The formula follows by subtracting the two risks via the intermediate state consisting of the retained term alone.

| Magnitude of retained term \(c\) | \(k_c(0.5)\) | \(k_c(1)\) |
|---:|---:|---:|
| 0 | .027195894 | .106590347 |
| 0.5 | .026099280 | .102475754 |
| 1 | .023081301 | .091117528 |

For **all** three retained magnitudes and **all** three phase laws, the following ordering is strict from row to row. An edit has positive gain exactly when it moves upward in this table. It has zero gain within a row and negative gain downward. Apply the rule only to legally editable terms.

| Best first | Incoming or outgoing entry | \(F_c\) in a phase with moment magnitude \(m\) |
|---:|---|---:|
| 1 | Unit coefficient on a currently true edge, correct sign | \(m-k_c(1)\) |
| 2 | Half coefficient on a currently true edge, correct sign | \(m/2-k_c(0.5)\) |
| 3 | Empty | \(0\) |
| 4 | Half coefficient of either sign on an inactive edge | \(-k_c(0.5)\) |
| 5 | Unit coefficient of either sign on an inactive edge | \(-k_c(1)\) |
| 6 | Half coefficient on a currently true edge, wrong sign | \(-m/2-k_c(0.5)\) |
| 7 | Unit coefficient on a currently true edge, wrong sign | \(-m-k_c(1)\) |

Thus a true half coefficient can be strengthened on the same pair. A sign reversal on a true edge can improve immediately via one replacement. When \(U\) retires, keeping \(V\) and dropping \(U\) gains **0.091117528 nat per row**. Replacing that now-inactive unit term by an unrelated half term also improves risk, but less than removal. When \(U,V\) coexist, replacing one correct unit with the other in a one-slot state is a tie. The strict historical comparison skips a tied nomination.

## Local and global optima

There are 264 nonempty entries and \(1+264+\binom{66}{2}4^2=34{,}585\) distinct mutable-two states. The following neighborhood counts include the unchanged state. At occupancy two, either term can be replaced with any of 259 other entries compatible with the retained pair. Replacing a term by itself would duplicate unchanged.

| Mutable-two occupancy | States | States in each neighborhood |
|---:|---:|---:|
| 0 | 1 | 265 |
| 1 | 264 | 525 |
| 2 | 34,320 | 521 |

For one true edge, retaining a different edge permits inserting the correct unit. Retaining an incorrect coefficient on the true edge permits dropping the other term. Consequently every best neighbor either already contains the true unit, or is a singleton that can move directly to truth. For two true edges, every retained term leaves at least one true edge available. The best replacement given that term is a correct unit on an available true edge. For a singleton, dropping the retention constraint enables a one-slot replacement by a true unit as well. Every best improving neighbor contains at least one correct unit, so the other can then be acquired in one edit. Strict propriety and independent pair characters make the true state's probability column unique on the full cube.

The checker compares the gain rule with full-cube loss differences for all **17,985,000 directed edits** excluding unchanged. With one signal, 4,682,090 strictly improve risk and 8,620,820 tie. With two signals, 4,813,168 improve risk and 8,358,664 tie. Reverse edits account for the corresponding worsening counts. The smallest positive gain is 0.0230813005 with one signal and 0.0101368617 with two. After applying the ten-decimal ranking rule to a four-block *expected* loss and the canonical tie order, one-signal phases have 1, 524 and 34,060 states at respective greedy distances 0, 1 and 2. The two-signal counts are 1, 520 and 34,064. Equal population risk of incorrect states does not create a local trap. Realized four-block scores can order these states differently.

Mutable one has all 265 possible empty or single states in every neighborhood. Its minimizers are the true entry for a one-signal phase, or either correctly signed unit for coexistence. Protected two with a nonempty anchor has 261 possible residual choices in every neighborhood. If the commissioning anchor is empty it has the same capacity as mutable one. For every possible nonempty anchor, the optimal residual is a correctly signed unit on any true edge other than the anchor pair, with a tie if both are available. If none is available, choose empty. These are protected global optima even if the frozen anchor is half-sized, wrong-signed or unrelated. A protected wrong coefficient on a true pair persists. The conditional excess for each such anchor and phase is given by the \(U\)-only, additive and \(V\)-only columns of the previous full-cube table. [All 265 commissioned anchors](../../round_13/theory/CAPACITY.md)

## When the four released blocks span a change

In a history with fixed counts of independent valid observations from several phases, use their exposure-weighted \(\mu_e\) in \(F_c\). Curvature is unchanged because the phase laws share the input distribution. Consider adding \(V\) with \(U\) retained, or retiring \(U\) with \(V\) retained. When the fading or arriving edge is present only in the two-edge fraction \(w\) of that history, its correctly signed moment is \(wm_2\). Its preferred magnitude crosses from zero to half at \(w=2k_1(0.5)/m_2=0.257801424\), and from half to unit at \(w=2[k_1(1)-k_1(0.5)]/m_2=0.759915431\).

After one, two, three and four complete changed releases at \(U\to U+V\), the population winners from \(\{U\}\) consequently have \(V\) magnitudes **0, 0.5, 0.5, 1**. At \(U+V\to V\) the winners from \(\{U,V\}\) have old \(U\) magnitudes **0.5, 0.5, 0, 0**. These comparisons hold the indicated current state fixed and use a full 64 valid rows per release. An actual pending test can preclude a new decision, and a previously installed half coefficient can change the next neighborhood.

## Phase and horizon costs

Assume the warm commissioning anchor is the correct \(+U\). Give each class immediate knowledge of the new phase and free access to any admissible state, including both components of the 50:50 probability mixture. Single-signal entropy is 0.551382711908 nat per row, and two-signal entropy is 0.503176478677. The following are excess risks above those entropies.

| Phase truth | Mutable two | Protected two | Mutable one | Best 50:50 protected/one mixture |
|---|---:|---:|---:|---:|
| \(U\) | 0 | 0 | 0 | 0 |
| \(U+V\) | 0 | 0 | .087945101802 | .022398258073 |
| \(V\) | 0 | .091117528399 | 0 | .021646430641 |

In the additive phase, the optimal mixture serves \(U+V\) on the protected branch and \(U\) or \(V\) on the single branch. In the \(V\)-only phase with obsolete protected \(U\), it serves \(U+V\) and \(V\). The checker minimizes paired Bernoulli cross-entropy over **all 261 × 265 pairs of component choices**, allowing either branch to sacrifice its individual score. It uses the exact frequencies of the two tested pair signs jointly with \(U,V\); these four signs need not be independent. Each mixture weight remains one half throughout an issue. Exact representability of a mixture would require both branches to give the truth on this full cube with its two independent exogenous offsets, by the strict contraction of the logit of a nondegenerate sigmoid mixture. [Mixture identification proof](../../round_13/theory/CAPACITY.md)

| Law | Mutable two | Protected two | Mutable one | Best 50:50 mixture |
|---|---:|---:|---:|---:|
| Add then retire original | 0 | 559.826 | 360.223 | 224.739 |
| Add then retire newer | 0 | 0 | 360.223 | 91.743 |
| Persistent addition | 0 | 0 | 900.558 | 229.358 |
| Immediate replacement | 0 | 933.043 | 0 | 221.659 |
| Stationary | 0 | 0 | 0 | 0 |

These totals multiply per-row excess by the registered 2,048 initial, 4,096 middle and 6,144 final observations. They omit training costs and charge no delay. For each actual arm, its expected loss also includes its conditional state risk above its own class minimum at each issue. Which arm wins in the scored experiment depends on those additional terms.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_edits.py
~~~
