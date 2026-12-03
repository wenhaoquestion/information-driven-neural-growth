# Why deleting an obsolete term can lose the history ranking

On a representative 256-row history generated under \(V\) alone, an individual unrelated pair has an **8.7124%** conditional chance that one of its two half-offsets improves the historical loss over \(V\). Across 54 such pairs, the probability that *none* improves it is **at most 6.278%**. Thus literal deletion from \(\{U,V\}\) can be rare even when \(V\) is the unique population optimum. The bound applies to a specified panel of true logits and labels, allowing the nuisance signs to vary under their exact conditional law. [Population edit gains](EDITS.md) · [Finite calculation](check_spare_slot.py)

## Two signs on one edge

Use the independent signed cube with warm main sign \(z_0\), \(U=z_1z_2\), \(V=-z_3z_4\), \(h=L+0.65z_0\) and \(\eta=h+V\). Draw independent rows with \(Y\mid z,L\sim{\rm Ber}(\sigma(\eta))\). Set the state before looking at the four history blocks, and condition on their realized \(h_i,V_i,y_i\). The labels carry no additional information about other signs given \(h_i,V_i\). In particular, observing each \(h_i\) determines \(z_{0i}\) and the exogenous offset.

For half-offset \(d=0.5\) and \(\psi(x)=\log(1+e^x)\), define
\[
 k_i=[\psi(\eta_i+d)+\psi(\eta_i-d)]/2-\psi(\eta_i),\quad
 a_i=d\,y_i-[\psi(\eta_i+d)-\psi(\eta_i-d)]/2,\quad K=\sum_i k_i.
\]
Writing \(W_i\) for the nuisance product on row \(i\), the two loss gains of \(V\pm dW\) over \(V\) are \(-K\pm\sum_i a_iW_i\). Each nuisance edge individually has IID fair signs under the conditioning. The better sign therefore wins precisely when \(|T|>K\) for \(T=\sum_i a_i\epsilon_i\) with independent fair \(\epsilon_i\). The two signed offsets on the same edge share this single two-sided event. Write \(p\) for its conditional probability. For a rounded ranking one may use \(|T|>K+10^{-8}\) as a sufficient strict win, leaving more than one unit of the ten-decimal rank rounding.

## A conditional calculation on 256 rows

Take 32 rows in each of the eight equally likely \(\eta\) strata. In each positive stratum, round the expected number \(32\sigma(\eta)\) of successes to the nearest integer. Give the negative stratum the complementary number. This fixes one possible panel before sampling any nuisance features. Any within-stratum ordering gives the same calculation.

| \(\lvert\eta\rvert\) | Successes at \(+\lvert\eta\rvert\) out of 32 | Successes at \(-\lvert\eta\rvert\) out of 32 |
|---:|---:|---:|
| 0.05 | 16 | 16 |
| 0.75 | 22 | 10 |
| 1.25 | 25 | 7 |
| 2.05 | 28 | 4 |

Here \(K=5.908812929188\) nats. Symmetry of the fair signs allows replacing \(a_i\) by \(|a_i|\). There are eight distinct magnitudes, with multiplicities \(32,32,44,20,50,14,56,8\). The checker groups each sign sum by its binomial count, splits the eight groups into two sets of four, and combines the two sorted partial-sum distributions with exact integer multiplicities. It uses a \(10^{-12}\) coefficient grid and brackets the total rounding error by \(256\times10^{-12}\). The success counts for the conservative outer endpoints agree, even including the \(10^{-8}\) strict-win buffer. Hence
\[
 p=\frac{10088274886236101713823378733636719022546880299855328215907438915894020173140}{2^{256}}
   \approx0.087124042348 .
\]

## How many comparisons are independent?

Remove vertex 4 and root the resulting eleven-vertex graph at 0. Conditional on \(h_i,V_i\), the ten signs \(X_{ij}=z_{0i}z_{ji}\) at nonroot vertices \(j\) are jointly independent and fair on every row. The omitted \(z_{4i}\) is determined by \(z_{3i},V_i\). Put \(X_{i0}=1\). Every retained edge \((j,k)\) has product \(X_{ij}X_{ik}\). The ten root edges therefore have independent entire columns conditional on the panel. The probability that \(V\) survives both half-signs on **all ten** is exactly \((1-p)^{10}=0.401899709672\). For random panels the corresponding unconditional expression would be \(E[(1-p_{\rm panel})^{10}]\), since the shared logits and labels make the conditional tail vary.

Remove edge \(U=(1,2)\) as well. The \(m=54\) remaining pairs are all unrelated to \(U,V\). For any forest, its edge characters are linearly independent over \(\mathbf F_2\), so its win events are independent. In particular **every two** of the 54 win events are independent, but edges around a cycle satisfy a product identity. If \(N\) counts the winning edges, \(E N=mp\) and \(E\binom N2=\binom m2p^2\). The polynomial \((N-5)(N-6)/30\) majorizes \(1\{N=0\}\) on integer counts, giving the bound **0.155910359**.

A fourth-degree bound uses the graph's 156 triangles and 918 four-cycles. Let \(u,v\) be the joint win probabilities around a triangle and four-cycle respectively. Any two triangle edges and any three four-cycle edges form forests, giving \(0\le u\le p^2,\ 0\le v\le p^3\). These probabilities are the same for all cycles of the respective length because their column laws have just the same one cycle-product constraint. A triangle plus any fourth edge wins with probability \(up\), as the extra edge character is independent of the triangle. Write \(t=156,\ c=918,\ b=t(m-3)\). Counting forest and cyclic edge sets yields
\[
 E\binom N3=(\tbinom m3-t)p^3+tu,\qquad
 E\binom N4=(\tbinom m4-b-c)p^4+bup+cv.
\]
The polynomial \((N-4)(N-5)(N-8)(N-9)/1440\) is at least \(1\{N=0\}\) for every integer \(0\le N\le54\). Its coefficients on \(1,N,\binom N2,\binom N3,\binom N4\) are \(1,-8/15,29/120,-1/12,1/60\). Its expectation is affine in \(u,v\). Maximizing over their four bounding corners using the exact rational \(p\) gives
\[
 \Pr(N=0\mid h,V,Y)< 0.062775855674 .
\]

From \(\{U,V\}\), each strict nuisance win supplies a legal replacement of \(U\) that outranks direct deletion, even though both choices retain \(V\). From the true state \(\{V\}\), exactly the same comparisons are legal additions. On this panel at least one such addition beats the unchanged state with conditional probability **at least 93.722%**. Other eligible neighbors can still win the history ranking, and installation requires a separate fresh test. This bound uses only 54 of the available nuisance columns and only half offsets. It does not give the actual full-neighborhood nomination rate. Conditioning on a live learner having reached its state or being free to nominate can also reveal information about these same history blocks; that extra selection is absent from this fixed-state calculation. [Registered ranking and fresh gate](../BRIEF.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_spare_slot.py
~~~

## How often can a fresh block approve an equal-risk proxy swap?

On a fresh 64-row pure-\(V\) block, replacing one half-sized nuisance term by another on a different pair qualifies **17.19%** of the time. Reversing the sign on the same half-sized nuisance pair qualifies **25.23%** of the time. These are probabilities per proposed comparison under the controlled IID law, averaging over new features and labels after selection on earlier blocks.

Let the two issued logits be \(\eta+dJ\) and \(\eta+dK\), where \(\eta=h+V\) is the true logit, \(d>0\) is the shared magnitude, and \(J,K\) are signed nuisance products. The shifts may include either dictionary coefficient sign. Both forecasts have the same excess risk \(k_1(d)\), equal to 0.023081301 nat/row at \(d=0.5\) and 0.091117528 at \(d=1\). Thus the expected gain of the swap is zero even though each predictor differs from the truth. Calibration of the incumbent's full conditional law is the assumption that gives a 10% bound on a fresh review. [Edit risks](EDITS.md) · [Conditional gate assumption](GUARANTEES.md)

If \(J=K\) on a row, its log gain is zero. On a mismatch define \(e=K=-J\). Its gain is
\[
 e\{2dY-\psi(\eta+d)+\psi(\eta-d)\}.
\]
For distinct pairs whose characters are linearly independent of \(V\) jointly, disagreement has probability one half, and \(e\) is an independent fair sign given the disagreement, \(h,V,Y\). This covers disjoint pairs and overlapping pairs whose three edges do not form a triangle. The warm singleton is independent of the jointly even pair characters.

If the two nuisance edges complete a triangle with the true edge, \(JK=\pm V\). Disagreement then occurs on exactly one sign of \(V\). The orientation \(e\) is still independently fair on that slice. The distribution of the displayed gain after averaging over \(h,Y,e\) is the same on either slice because \(h\) is symmetric, and replacing \((\eta,Y)\) by \((-\eta,1-Y)\) reverses the bracket's sign, which the fair \(e\) absorbs. Thus the triangle and the generic distinct-pair case give **identical unconditional block probabilities**. They can differ if one conditions on a specific validation feature panel. For an opposite-sign swap on the same pair, every row disagrees and \(e\) is fair independently of \(h,V,Y\).

| Nuisance magnitude \(d\) | Relation between old and new proxies | Enclosure for \(\Pr(G_{64}\ge\ln10)\) |
|---:|---|---:|
| 0.5 | Distinct pairs, either orientation, including triangles | [0.17186800, 0.17191270] |
| 0.5 | Opposite signs on the same pair | [0.25226047, 0.25232285] |
| 1 | Distinct pairs, either orientation, including triangles | [0.31799306, 0.31800694] |
| 1 | Opposite signs on the same pair | [0.36940577, 0.36941493] |

The checker reconstructs the row law directly on all 8,192 offset/sign cells and both labels. For the block calculation it folds the two symmetric \(\eta\) signs. Conditional on mismatch, \(\lvert\eta\rvert\) takes \(0.05,0.75,1.25,2.05\) equiprobably, and one can use \(Y\sim{\rm Ber}(\sigma(\lvert\eta\rvert))\) with an independent random sign in the gain. Each one-row log gain is rounded to an integer grid for convolution. The two cumulative tails bracket the exact threshold by allowing 64 times the largest row rounding error and \(10^{-11}\) probability margin for floating point. There are at most 17 positive atoms, computed in 60-digit decimal arithmetic before conversion, and the convolution uses only nonnegative probability sums. The rounded-grid bands above use grids 11,842 and 15,454 per nat for the two magnitudes. [Finite-sum implementation](check_spare_slot.py)

The delayed primary ledger's 196 zero-population-gain edits among 222 installed final-phase edits describe the composition **after acceptance**. The table above describes fresh acceptance probabilities conditional on offering the specified types of equal-risk swaps. The two denominators answer different questions. A passing proxy swap changes the issued probabilities and realized loss even when its population risk is identical in the unchanged phase. [Controlled edit record](CONTROLLED_EDITS.md)
