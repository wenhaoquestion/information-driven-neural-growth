# Precise status and handoff

Completed locally on **15 September 2026 UTC** (14 September in the supplied America/Los_Angeles timezone). Author: **Wenyu Huang**, **University of California San Diego**.

## Outcome

Both requested workstreams produced actual artifacts. The two briefs were read in full. The three original manuscripts, their included sections, project code/results, and relevant primary sources were inspected. The result is two scientific publication lines, a new complete source-mass theorem, a separate retained-evidence analysis, and executed finite-state and trained-neural experiments. This is a handoff for scientific author review; public release has not occurred.

### Principal artifacts

| Artifact | Current result | Files |
|---|---|---|
| Finite candidate | 19-page English PDF, full proofs, new matching worst-case order | `output/pdf/finite_representation_growth.pdf`; `publication/finite/manuscript/`; 11-file `publication/finite/output/source/finite_source.zip` |
| Existing-results evidence candidate | 20-page self-contained English PDF, primarily reorganized P3 | `output/pdf/evidence_interfaces.pdf`; `publication/evidence/manuscript/`; 18-file `publication/evidence/output/source/evidence_source.zip` |
| New evidence research report | 14-page English PDF, full retained-moment proofs, R1/R2 and new neural diagnostic | `output/pdf/retained_evidence_research.pdf`; `new_research/evidence/manuscript/`; 11-file `new_research/evidence/output/source/retained_evidence_source.zip` |
| Organization and provenance | Two-line recommendation; editing versus new science | `PUBLICATION_MAP.md`; `NEW_CONTRIBUTIONS.md`; finite `CHANGELOG.md` |
| Chinese explanation and review | Self-contained explanation; every author-checklist item pending | `中文说明.md`; `AUTHOR_REVIEW_REQUIRED.md` |
| Exact local records | Original hashes, environment, output hashes, build and replay records | `baseline_manifest.json`; `ENVIRONMENT.json`; `ARTIFACT_MANIFEST.json`; `qa/` |

The new report is not a third recommended preprint. The finite candidate's earlier 17-page editorial-only state remains in `publication/finite/research/editorial_snapshot/`.

## Strongest new scientific result

For every four-state input law with masses at least `gamma` and any finite target alphabet, the new finite theorem constructs a deterministic two/three-state hierarchy with simultaneous Bayes excess-log-loss factor

`2 + 2 sqrt(3 + log(1/gamma))`.

The same factor applies to total log loss. Combined with the original rare-state lower family, this gives worst-case order `Theta(sqrt(log(1/gamma)))` for deterministic and stochastic Markov refinement. This closes an unresolved exponent gap in the original manuscript. The universal leading coefficient, the extension to arbitrary source cardinality, and worldwide priority remain unresolved.

Complete proof: `publication/finite/manuscript/sharp_source_mass.tex`. The root and independent theory workstream separately checked it, including zero-optimum and empty-cell cases. Internal review found no remaining defect; that does not establish author verification or external peer review.

The retained-moment analysis has complete ambiguity/upper/lower/transfer proofs, but its statistical foundations have close established antecedents. It is presented as specialized analysis and synthesis, not as a major new general inference principle. The audit-release conditional argument is explicitly standard.

## What was actually executed and checked

| Work | Actual execution | Scope and result |
|---|---|---|
| Original finite population calculations | 15 scaling cases, 10 sensitivity cases; all 15 partitions and 18 compatible chains | Three principal numerical outputs match originals byte for byte; four cases agree after 70 extra decimal digits. `publication/finite/results/historical_comparison.json` |
| Original finite auxiliary inequalities | 2,000 random cases plus two degeneracies, seed 191733 | Passed. Numerical challenges, not proofs. |
| New source-mass mathematics | 4,000 entropy-vector cases; 1,204 four-state laws with targets of sizes 2–8; 14 cases at 90 digits, seed 20260914 | All assertions passed; full raw inputs/outcomes saved under `publication/finite/research/`. |
| New retained-moment proof checks | 100 primal/dual/Brier/KL instances | Max primal-dual gap below `5.1e-16`; `research/independent_math_checks.json`. |
| Frozen retained-evidence R1/R2 | 1,000 replicates per stated condition; 153,000 base decisions; 62 raw count arrays | Every base acceptance reconstructed; direct/R2 squared-loss reconstruction max error `4.51e-17`; 48 nested count relationships verified. `results/retention_audit.json` |
| R1 supplementary controls | Full-pool and geometry-only shrunken coefficient methods on unchanged raw counts | Added after viewing base outcomes and explicitly labeled post hoc. Preserved separately in `retention_supplement_*`. |
| Full retained-evidence replay | Base study and supplement rerun in new directory with byte-for-byte script copies | Four raw/summary JSON files identical; all 62 count arrays identical. `replays/retention/replay_report.json` |
| Representative original P3 replay | Interaction seed 63000, both betting methods, full branches, history, tails and fixed controls | Matches at relative `1e-9` / absolute `1e-11`, excluding timing. `experiments/results/phase3_recovery.json` |
| New trained-neural confirmation | Four tasks × twelve seeds × seven arms; 336 trajectories, 8,064 events | All reached 24 events; frozen before seeds 750000–750011. Main execution 330.7 seconds using two local CPU workers. |
| New neural numerical audit | Reconstruct all 8,064 events and 14,976 betting comparisons from saved data/parameters | Max log-e discrepancy `9.95e-13`; all decisions and evaluator risks checked. `experiments/results/audit.json` |
| New neural access/integrity audit | All 336 ledgers, 48 data-file hashes, frozen protocol/config/source hashes | Passed; `experiments/results/integrity.json`. Gradient, function-preserving addition and label-timing checks also recorded. |
| Separate neural full-history replay | Interaction seed 750000, all seven arms, 168 events | Matches relative `1e-10` / absolute `1e-12`, excluding time. `experiments/replay/results/replay_report.json` |
| Independent arithmetic review | Read 336 raw trajectory outcomes and recomputed 128 paired contrasts/Student-t intervals | Maximum discrepancies zero. This is additional arithmetic checking, not duplicated neural training. `research/independent_report_checks.json` |
| TeX and source archives | All three principal manuscripts compiled and all three minimal archives clean-built | No reported undefined references, overfull boxes, missing characters or LaTeX errors. Root-managed clean-build text matches original-build text exactly. |
| Visual checks | Finite workstream inspected all 19 pages; root inspected all 20 evidence and 14 report pages | Figures, tables, equations, author block and references checked. Final report references were moved together to the last page; changed pages reinspected. `qa/pdf_visual_review.json` |
| Original preservation | SHA-256 and presence checks over the baseline set of 325 original scientific files | Zero changed or missing originals; supplied `author.tex` matches all three principal sources byte for byte. `qa/final_integrity.json` |

The main P3 historical comprehensive audits are **inherited records**. Only the specified representative P3 trajectory was rerun here; the entire old P2/P3 experimental program was not rerun. Complete external papers were not all proof-verified; version-specific load-bearing theorem/proof locations are stated in the source audits. Recorded development failures and adverse outcomes were preserved.

## Scientific interpretation of the new neural results

Released-minus-withheld residual final Brier-risk differences, with descriptive 95% paired seed intervals, are:

| Task | Mean difference | Interval |
|---|---:|---:|
| Null | −0.001994 | [−0.002813, −0.001176] |
| Additive | −0.004576 | [−0.006648, −0.002505] |
| Interaction | −0.003721 | [−0.004557, −0.002885] |
| Radial | −0.001142 | [−0.002131, −0.000152] |

Random proposals also benefit from label release. All released residual-minus-random intervals include zero; this does not establish equivalence. Released residual widths average 2, 4, 6 and 3 across the tasks. Fixed-width 26 learners obtain lower risk on interaction/radial, including the gated fixed-width control; that comparison spends greater inference capacity. The ungated-tail diagnostic preserves the main adverse comparison.

The training budget matches a parameter–example update proxy, not all resources. Each arm receives 100,352 labels; only 96,256 can enter fitting before the last candidate because the last audit is released after that decision. Historical fitting access, candidate search, audit predictions, betting operations and final capacity are separately visible. Synthetic tasks, twelve seeds per task and descriptive intervals limit practical generalization. No current result establishes a generally superior information score or structural-adaptation algorithm.

## File and source verification boundaries

`ARTIFACT_MANIFEST.json` covers Phase IV scientific/source/output files, excluding QA/temp trees and transient TeX/cache files; the original baseline is separate. QA records have their own output hashes. The root-managed manifests can be refreshed by `code/final_integrity.py`; rerunning that script changes only its derived environment/integrity/manifest records. Raw confirmation artifacts are not rewritten by it.

The closest primary sources were examined with explicit inspected versions and limitations. In particular, Zijie Huang's external preprint was obtained as actual version 2 after the main endpoint failed; selected changed theorems and their proofs were checked, not its whole 102-page proof development. The stronger 2026 structural-inference sources prevent broad novelty claims for confidence-region reuse. The finite source-mass claim remains a bounded-search novelty candidate, not globally certified priority.

## Remaining author work, in order

1. Read `中文说明.md`, `PUBLICATION_MAP.md`, and the current finite theorem with its independent review. Decide whether its proof and contribution are ready to defend.
2. Inspect targeted prior-work comparisons, especially weighted entropy/hierarchical quantization and current structural inference. Broaden the priority check where warranted.
3. Review the raw neural contrasts, resource definitions and adverse controls; decide how the new report should be integrated into the evidence line before any release.
4. Complete the unchecked scientific checklist and choose any additional experiments or proof work based on those findings. The current study is complete; no experiment is silently pending or running.
5. Only after inspecting the scientific materials, separately authorize any public-release preparation. No submission policy, license, identifier or outside contact has been chosen here.

No upload, submission, publication, binding license, outside communication or additional paid computation was performed. No public-release action is scheduled.
