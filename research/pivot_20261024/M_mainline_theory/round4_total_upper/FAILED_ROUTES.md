# M4: failed routes and retained partial results

No numerical failure or tuning run occurred. These are mathematical routes assessed during the single analytic batch.

## 1. Universal fourth-root total-risk upper bound

False. The fixed family proved in THEORY.md has tau~[1/(2+2log2)]sqrt(L/logL), whose ratio to L^(1/4) diverges. The hypothesis was treated as a question throughout, not assumed in the proof.

## 2. A cheap merge based only on four aggregate entropies

The tempting inequality min pair merge <= C sqrt(L) times the total entropy of any four aggregate atoms is false. The explicit four-state example in adversarial_draft.md has masses (c,w,w,c), posteriors (w²,1/L,1-1/L,1-w²), w=e^-L and c=(1-2w)/2. Its entropy is asymptotic to 2w logL/L, while its minimum pair merge is asymptotic to w. The quotient is L/(2logL), larger than sqrtL.

This four-state example alone has hierarchy price one at capacities 3/4 because the four singleton cells refine its three-cell optimum. It was used only to reject the generic inequality, never as the six-state result.

## 3. Ignoring the coarse optimum's better refinements

The coarse total optimum U gives a valid but potentially loose fine-level upper bound U/V. It is not enough to identify a hard source. In an alternating coarse partition AE|CD|FB one can split CD, retaining only the two outer pair costs. Exploratory scale reasoning with buffers of mass comparable to w and much smaller endpoint displacement can make those outer pair costs negligible relative to H0, destroying an apparent large total-risk ratio. No theorem or counterexample was claimed from that incomplete trial.

The final frozen family avoids this escape by making each outer pair gap asymptotic to w while H0 and the fine optimum are order w sqrt(logL/L). Its forbidden-pair certificate covers every possible refinement, so the argument no longer relies on the loose U/V estimate.

## 4. Promoting a conditional entropy theorem to a global theorem

The proved three-centroid lemma yields a fourth-root upper bound when a fine optimum's sorted centroids satisfy x3<=b or x2>=1-b for fixed b<1. It leaves polarized centroids near (0,0,1,1). The new family lies in this excluded regime, with centroids (epsilon,q,1-q,1-epsilon) and q~1/(L^(3/2)sqrt(logL)). The conditional theorem remains correct; its constants are not uniform as b approaches one.

## 5. Assuming the new lower order is sharp

Not justified. This batch proves one family's exact constant and refutes the fourth-root proposal. The inherited general upper order is still sqrtL. No new matching upper bound, optimal-family claim, or further parameter search is reported.
