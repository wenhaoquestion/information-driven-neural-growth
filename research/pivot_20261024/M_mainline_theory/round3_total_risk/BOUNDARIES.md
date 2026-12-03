# M3 boundary and provenance record

## Actual candidate outcome

The one prescribed family succeeds. There was no failed numerical run, parameter sweep, replacement family, or alternate search. All recorded work is analytical. The three independent derivations agree on the exact family coefficient 1/(1+2log2).

## Shortcuts explicitly rejected

1. The M2 lower family cannot be reused for total risk: its baseline is order wL³ and its total-risk price tends to one. That result remained read-only.
2. M2's small-centroid-displacement estimate around eta is not applicable here. After adding C to EF, the centroid/eta ratio grows like L^(1/4); after adding CD it grows like sqrt(L). M3 uses actual mass and label mass with an O(z²/M) entropy remainder instead.
3. Foreign anchor pairs cannot be assumed to cost much more than every canonical coarsening. AE and AF cost approximately w sqrt(L)/2; AEF costs approximately w sqrt(L). They lie at the canonical coarsening scale, not above it. The exhaustive comparison includes them and still rules out an escape.
4. Dropping H(Y|X) is invalid: the baseline is asymptotic to w and is comparable with F_4. It supplies the additional 1 in 1+2log2 and changes the preferred asymptotic branch.
5. A large ratio for one selected hierarchy would not establish a lower bound. Every fine partition other than Q0 contains a non-exceptional pair; Q0 has precisely six exact coarse coarsenings. Both classes are controlled, and an attaining hierarchy is supplied.
6. The family exponent 1/4 is not asserted to be the extremal envelope exponent. Only Omega(log^(1/4))≤T_6≤O(sqrt(log)) is established for all-source worst-case comparison.

## Read-only inputs and attribution

- Phase4 `publication/finite/manuscript/main.tex`: original four-state total/excess distinction and the elementary entropy expansion.
- Phase4 `sharp_source_mass.tex`: already established square-root entropy method, used indirectly through the accepted M2 upper bound.
- Phase10 `manuscript/padding_counterexample.tex`: the reason arbitrary added states cannot be assumed harmless.
- M2 `independent_draft.md` and `THEORY.md`: the accepted excess upper bound and the proved baseline limitation of that particular lower family.
- The coordinating task supplied M3's single parameter family as a conjectural candidate. This batch supplied the complete analytical decision, not a claim that the candidate had already been proved.

The proper-loss/Bregman information identity has standard primary-source attribution in the existing M2 SOURCES.md (Reid–Williamson 2011, Theorem 8 and §4.6). No new external source search was needed for these elementary entropy calculations; no external priority or publication claim is made.

## Execution record

No numerical experiment or training was performed, so no scientific numerical runtime or lock occupancy was incurred. Python/shell usage read or formatted text documents and checked file/delimiter consistency. No prior numerical data, certificates or theorem computations were rerun. Only round3_total_risk outputs were written; prior result files and root coordination were unchanged.
