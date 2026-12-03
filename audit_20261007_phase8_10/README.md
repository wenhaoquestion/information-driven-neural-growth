# Phase8–10 adversarial audit package

Start with `CROSS_STAGE_AUDIT_ZH.md` or `output/pdf/cross_stage_audit_zh.pdf`. The separate one-page `output/pdf/phase8_scale_erratum_zh.pdf` records the accepted Phase8 wording correction. The historical report's single-sentence corrected copy is `corrections/PHASE8_DECISION_ZH_v2_1.md`; its other old progress statements remain historical.

This is an agent-produced audit, not human-author approval, formal verification, external peer review, or a novelty certificate. The reviewers were requested as GPT-6-astra with ultra reasoning; actual backend identity cannot be independently attested by the exposed interface.

## Evidence map

- `packets/DEFINITIONS_AND_CLAIMS.md`: neutral claim/definition packet used before first passes.
- `CLAIM_MATRIX.csv`: 12 claims, dependencies, source locators, reviewers and scope.
- `reviews/*first_pass.md`: frozen independent mathematical/risk reviews.
- `author_responses/`: drafting-agent responses, retained earlier versions and revision history. Not human-author endorsement.
- `reviews/*adjudication.md`, `literature/ADJUDICATION.md`: separate response adjudications.
- `literature/PRIMARY_SOURCE_AUDIT.md`, `ACCESS_LOG.md`, `sources/SOURCE_MANIFEST.json`: inspected primary passages, versions, access gaps and14publicPDFs. Downloading a PDF is not a claim to have audited its entire contents.
- `experiments/REPRODUCIBILITY_INDEX.md`: historical scripts, inputs, receipts, precision, failures, replay dependencies and limits.
- `experiments/AUDIT_CHECKS_INDEX.md`: six bounded new audit scripts and result files. No historical scientific script was rerun.
- `reviews/NEXT_QUESTION_RECOMMENDATION.md`: exactly one proposed next question, definitions, sample-information boundaries and one-to-two-week stop criteria. Not executed.
- `qa/`: immutable baselines, freezes, content/PDF QA, snapshot/bundle hashes, and later delivery/install receipts.

## Replaying without overwriting the old project

The ZIP contains top-level `cross_stage_audit_work/` plus selected immutable evidence under `phase8_research_work/`, `phase9_research_work/`, and `phase10_research_work/`. Extract into a **new empty directory**. This recreates the relative layout expected by the audit checks. The staging/installed tree instead keeps these old evidence copies in `historical_snapshot/`; the archive maps them to the top level. Every copied byte is checked in `qa/historical_snapshot_manifest.json`.

Run the six commands in `experiments/AUDIT_CHECKS_INDEX.md` from the extracted directory only if a fresh replay is wanted. They overwrite their own local result files, so retain the original archive and use a disposable working copy. They use existing standard-library Python. Historical scientific reexecution has additional numerical dependencies and must follow the separate index; none was reexecuted by this audit. The proof snapshots and raw historical logs are evidence, not newly generated science.

The full old release PDFs, old Library identities and unrelated project artifacts are not duplicated. Their locations and protected SHA-256 values remain in the baselines; prior published bundles remain unchanged. Source-local citation defects are retained with exact version limits, not applied as broad accusations about uninspected versions. No author was contacted.

## Version boundary

First-pass files never change after their freeze. Author responses and final-report drafts can be refined during adjudication; the response revisions and material corrections are retained. Initial PDF layout failures are recorded; only the final checked PDFs enter the archive. Later Library and installation receipts are intentionally outside the ZIP to avoid self-referential hashes. Old project files are never overwritten.
