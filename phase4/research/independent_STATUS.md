# Independent workstream handoff

Status: bounded independent task completed; no public release performed.

## Delivered

- `independent_retained_moments.md`: precise definitions, complete robust-moment minimax ambiguity, residual upper/lower testing cost, finite-history adaptive certificate, and adversarial limitations.
- `independent_retained_moments.tex` and `.pdf`: 6-page standalone English mathematical note, supplied `author.tex`, Wenyu Huang / University of California San Diego, verified external reference metadata.
- `independent_source_audit.md`: theorem/proof-level primary comparisons and explicit novelty limits.
- `independent_checks.py`, `independent_math_checks.json`: 100 seeded primal/dual LP, Brier and KL checks. Default command executes only these completed checks.
- `independent_research_protocol.md`: original bounded plan plus coordination amendment. Planned duplicate Monte Carlo was not executed; preserved functions require an explicit CLI switch.
- `independent_中文说明.md`: Chinese explanation of proved results, prior-art limits, execution and interpretation.
- `independent_evidence_review.md`: independent review of the proposed evidence preprint; repairable provenance, definition, stopping, and chronology issues communicated to root.
- `independent_sharp_rate_review.md`: detailed independent adversarial verification of the newly derived four-state sqrt-log hierarchy upper bound. No defect found; explicit source-cell accounting requested and communicated.
- `independent_new_report_review.md`: final source/inference audit of the complete new evidence report and integrated finite theorem; exact authorized preparation corrections recorded.
- `independent_report_checks.py` and `.json`: executed independent arithmetic check matching 336 raw trajectory summaries and all 128 paired contrasts; maximum discrepancy zero. This does not retrain models.
- `independent_manifest.json`: refreshed hashes of the independent files; excludes the manifest itself.

## Actually executed and inspected

Command:

```bash
MPLCONFIGDIR=/tmp/phase4_independent_mpl .venv/bin/python phase4/research/independent_checks.py
```

All 100 checks passed; largest LP gap 4.996003610813204e−16, moment mismatch 1.8433447768301488e−16, gain mismatch 5.551115123125783e−17. No independent Monte Carlo simulation executed. Root's R1/R2 code was inspected and a pooled raw baseline recommended.

LaTeX compiled twice with pdflatex. Final log has no warning or overfull-box message. All 6 pages were rendered to PNG and visually inspected; no clipping or illegible equations found. PDF metadata lists only the supplied author. No author proof verification or approval is asserted.

Primary source proof reading: Zhao et al. interval Proposition 1 and supplement proof; Leluc et al. Theorem3.1 and complete AppendixB; Abbasi-Yadkori et al. Theorem3/Corollary1 and proofs; Kaufmann et al. Lemma1/AppendixA.1; Amoukou et al. A.11–A.13 and proofs plus identified caveats in A.6/A.14; Huang v2 Theorems8/9/12 and displayed Theorem12 proof; Nakatani–Hashimoto Proposition1/proof and §2.10. Reading scope is recorded, not a certification of every theorem in those works.

## Scientific judgment

The retained-moment characterization is mathematically coherent but uses direct classical control-variate, duality and change-of-measure arguments. Substantial external novelty is not established; retain as secondary research note. The independently derived finite four-state matching sqrt-log upper bound is a more substantial project advance and survived this adversarial proof review. Keep new research distinct from editorial preparation of the original manuscripts.

## Precise next integration step

Root should integrate the finite investigator's sharp-rate theorem with its explicit source-cell term, preserve the old finite preprint as the preparation baseline, and place the retained-moment result as secondary synthesis in the new research report. Address the four concrete evidence-candidate review items, then build final artifacts and refresh the global manifest. Author review and separate release approval remain required.

Update: the finite theorem is integrated with the explicit source-cell term and was re-read in full without a transcription defect. The new evidence report incorporates the secondary retained-moment note and trained release diagnostic. The three mathematical/provenance preparation fixes authorized by root were applied to `theory.tex` and `findings.tex`; root handles its remaining editorial chronology choice and final builds. Three nonblocking precision suggestions for the new report were communicated. The independent report arithmetic check passed, and the manifest was refreshed without rerunning already-passed scientific experiments.
