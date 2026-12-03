# M2 routes and boundary checks

No numerical experiment, failed numerical run, parameter sweep or old-result reproduction occurred. The following records distinguish rejected shortcuts from actual results.

1. **Naive small-mass padding was not accepted.** Phase10's explicit counterexample shows that an added cheap merge may destroy a hierarchy obstruction. That example uses a different generator and is not itself a Shannon no-go theorem. It establishes why M2 must prove all new partitions and denominators, rather than assume an embedding.

2. **A fixed interior heavy pair destroys the intended coarse scale.** In the four-heavy/two-rare pattern, suppose the added E,F posteriors are 1/2−epsilon/2 and 1/2+epsilon/2 instead. The valid coarse partition A|EFCD|B can evaluate its middle cell at report 1/2. Its excess cost is at most 2w log2+O(epsilon²)=O(w), whereas the old intended coarse scale is w delta L≫w. Thus the old coarse benchmark cannot survive that placement. This is a rigorous failure of that proposed embedding scale, not a proof that every interior-anchor family has bounded hierarchy price.

3. **Shrinking the old four-point posterior interval was not assumed to preserve Shannon.** An affine coordinate change generally changes the generator and the behavior of its two endpoint singularities. No such transformation is used in the successful construction.

4. **A uniform-bound intuition was rejected by a valid lower family.** The observation that a middle cluster can absorb rare states initially suggested that extra capacity might remove divergence. The scale eta=wL² defeats this escape: eta≫wL prevents merging heavy anchors, while log(1/eta)∼L preserves rare-to-anchor costs. The intuition was a question, never a proved upper bound.

5. **Earlier eta=sqrt(w) version was valid but weaker.** It still provides divergence because eta≫wL and log(1/eta)=L/2. Moving to eta=wL² recovers the full leading logarithmic coefficient without changing the fixed Shannon generator. This was an analytic refinement, not a tuned numerical search.

6. **The upper bound alone was insufficient.** Representative regrouping yields O(sqrt(log(1/gamma))) but does not imply a matching lower order. The controlled six-state construction and exhaustive partition-type proof supply the substantive missing direction.

7. **The M1 six-point constant example is not an asymptotic witness.** Its masses are equal and its strict six-versus-five separation has a fixed ratio. It was neither rerun nor substituted for the M2 divergent family.

8. **Total risk remains a different problem.** The successful family's Bayes baseline is asymptotic to wL³/2. A displayed feasible hierarchy makes its total-risk price converge to one. Replacing the excess denominators with total risk would invalidate the stated lower theorem.

9. **Independent alternative retained.** A three-heavy/three-rare family at anchor locations w²,wL²,1−w² and rare locations delta,2delta,1−delta also proves a square-root-logarithmic lower order with coefficient 1/(2sqrt(log(27/4))). It is preserved in lower_draft.md; the sharper four-heavy family is used for the integrated constant interval. Neither coefficient is certified as the extremal envelope constant.
