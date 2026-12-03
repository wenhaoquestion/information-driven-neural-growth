# Where the hidden interaction appeared in issued trees

Under two-block feedback, the growing conditional tree served the complete \(AB\) topology on **487 of 3,840 changed issues, in four of 24 seeds**. Under one-block feedback it did so on **285 issues, in two seeds**. No primary tree had the complete topology on any of the preceding 768 stable scored issues per clock. The same learner represented the heterogeneous \(A\) change throughout the cube on 3,449 and 3,620 changed issues, respectively. [Original controlled manifest](../prototype/results/controlled.json) · [Population split geometry](SPLITS.md)

## Structure actually in service

An issue counts as complete when every root-to-leaf route tests every coordinate needed for the changed law. On \(AB\) this requires a root on \(A\) and both children split on \(B\), or the reverse. A single such child covers half the cube. An irrelevant root with \(A,B\) split on different sides covers none. On the heterogeneous law, \(A\) can appear at the root or under both children of another root. The coefficient columns separately check whether the issued correction gets the maximizing direction right on every cube cell, and whether it equals the generating logit correction on every cell. Each count refers to a whole issued tree. Shadow trees receive zero service.

| Law and conditional policy | Delay | Changed issues covering none / half / all | Seeds ever covering all | Seeds never serving a split in all 192 scored issues | Issues with all directions correct | Issues with exact correction |
|---|---:|---:|---:|---:|---:|---:|
| Hidden, growing | 2 | 3,342 / 11 / 487 | 4 | 4 | 404 | 18 |
| Hidden, growing | 1 | 3,552 / 3 / 285 | 2 | 1 | 262 | 154 |
| Hidden, named \(A,B\) | 2 | 2,571 / 50 / 1,219 | 13 | 11 | 1,183 | 70 |
| Hidden, named \(A,B\) | 1 | 2,215 / 33 / 1,592 | 14 | 9 | 1,525 | 171 |
| Heterogeneous, growing | 2 | 172 / 219 / 3,449 | 23 | 0 | 3,186 | 1,354 |
| Heterogeneous, growing | 1 | 133 / 87 / 3,620 | 24 | 0 | 3,159 | 1,258 |

**Origins and recoveries.** Every growing and named arm commissioned one leaf. At the first changed issue (global ID 56), the hidden primary had 19 leaf roots, one \(H\) root and four other nuisance roots under delayed feedback. Prompt feedback had 17 leaf roots and seven nuisance roots, all different from \(H\). Every primary path that eventually completed \(AB\) began the change as a leaf. The following original IDs show when its productive root was nominated, first served, and first served with both children resolving the other coordinate. Each complete topology persisted through issue 215, though its leaf offsets could change.

| Delay | Seed | Root nominated | Root first served | Complete topology first served | Complete issues |
|---|---:|---:|---:|---:|---:|
| 2 | 91907 | 58 | 61 | 66 | 150 |
| 2 | 91915 | 90 | 94 | 99 | 117 |
| 2 | 91920 | 85 | 89 | 98 | 118 |
| 2 | 91921 | 101 | 106 | 114 | 102 |
| 1 | 91902 | 65 | 69 | 73 | 143 |
| 1 | 91907 | 68 | 71 | 74 | 142 |

A root outside \(A,B\) prevents a depth-two tree from resolving the parity anywhere until that root is removed. Sixteen delayed paths entered or began the change in this configuration and 15 ended there. Prompt feedback had 21 such paths and 20 ended there. There was one exit under delay two and two exits under delay one. No path subsequently achieved full parity after such a root. The specific \(H\) root favored by ideal greedy population scoring accounted for 245 delayed issues across three seeds and 36 prompt issues in one seed. Other nuisance roots accounted for 1,295 and 2,208 issues. On none of the \(H\)-rooted issues were all served coefficients population-optimal for that topology. Thus the depth constraint frequently bound the observed paths, while the specific population optimum explains only a small share of their root choices.

The named control could acquire only a productive root. Of its 13 delayed and 14 prompt seeds reaching full parity, two and five respectively retained a root nominated before the change. One delayed named path lost and regained full capacity. The immediate conditional control attained full parity in four delayed and two prompt seeds, all using roots acquired before the change. The warm-selected tree and fixed-topology refit served four leaves on every changed issue in both clocks. They never represented full parity. Their frozen partitions covered half the cube on 160 delayed issues (one seed) and zero prompt issues.

## Fresh-hour risk of each original tree

We integrated the original served offsets over an independent feature/V draw and the known changed law. For each row below, **served risk** uses the archived tree, while **best on that topology** chooses the population-optimal registered offset in each of its leaves. The latter is a hindsight capacity diagnostic. The final column conditions on the original 64 features of each issue and integrates only the generating outcomes. All numbers are conditional-direction log loss in nats per intended hour, averaged over all 160 changed issues in all 24 seeds. The shared generating optimum on these two laws is .278003360. The best single grid root has risk .330441474.

| Law | Delay | Policy | Served risk, fresh cube | Best on that topology | Served risk, original features |
|---|---:|---|---:|---:|---:|
| Hidden | 2 | Growing conditional | .326998 | .323705 | .327079 |
| Hidden | 2 | Named conditional | .315851 | .313454 | .315847 |
| Hidden | 2 | Immediate conditional | .334357 | .322061 | .334323 |
| Hidden | 2 | Warm topology with refits | .332825 | .329312 | .332761 |
| Hidden | 2 | Root-only conditional | .331017 | .330441 | .331043 |
| Hidden | 1 | Growing conditional | .330958 | .326526 | .331039 |
| Hidden | 1 | Named conditional | .311276 | .308476 | .311249 |
| Hidden | 1 | Immediate conditional | .339497 | .326232 | .339479 |
| Hidden | 1 | Warm topology with refits | .333958 | .330418 | .333901 |
| Hidden | 1 | Root-only conditional | .331176 | .330441 | .331184 |
| Heterogeneous | 2 | Growing conditional | .286435 | .281847 | .286569 |
| Heterogeneous | 1 | Growing conditional | .285679 | .280414 | .285825 |

On hidden delayed paths, the excess above the generating optimum was .048995 nats/hour. Of this, .045702 remained after refitting the issued topology and .003293 came from its actual offset choices. The corresponding heterogeneous excess was .008432, comprising .003844 from topology and .004588 from offsets. The learner used only released data. Computing these population risks afterward uses the known generating law and supplies no evidence to a review.

The checker joins the finalized tree-ID arrays to the seed-local catalogs, verifies law and event hashes, verifies each scored tree change against its effective decision and reconstructs every issued direction probability from the original base and feature bits for six conditional-policy paths. For population scoring it enumerates \(H,A,B,V\), integrates any independent nuisance predicates in a leaf by their exact mass, and cross-checks against the full 8,192-cell cube. Run the checker with the project Python and add the detail option for the per-seed primary hidden traces. [Read-only checker](check_hidden_paths.py) · [Archive schema](../prototype/STUDY_API.md)
