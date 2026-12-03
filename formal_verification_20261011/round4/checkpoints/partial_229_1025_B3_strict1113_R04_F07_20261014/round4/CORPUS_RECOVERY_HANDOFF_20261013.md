# Corpus and registry recovery handoff

Ownership of registry, audit, scripts and round4 inventory/fidelity/source-delta metadata is explicitly relinquished to recovery owner `01a1343d-d22e-7ac1-82ff-2bb0b2f3f809`. This child has no running processes and will not write those files unless reassigned a bounded, nonoverlapping task.

Canonical state: **224 source records, 30 full original claims, 1 checked refutation, 193 unfinished, 993 declarations in 59 modules**. The immutable R04-F05 checkpoint has 745 files; every packaged hash and byte count was independently checked in `R04_F05_INDEPENDENT_CHECKPOINT_REVIEW.json`. The fresh replay uses the same Lean kernel.

Semantic inventory is incomplete: 72 byte-distinct sources, 106 path copies, 18,729 source lines, 2,903 of 5,604 lexical candidates covered in context; 68 frozen byte groups remain. Lexical candidates are not a semantic denominator. The live source annotations are in `manual_semantic_reviews.json`; regenerate metadata with `scripts/registry_round4.py` only after validating proposed additions.

Two completed delegated reports have not been merged: Phase3 (684 lines, 68 spans) and Phase9 (835 lines, 69 spans). Their Markdown summaries have been read, but raw passages/context still need independent validation. Phase3 has a material context-duplicate correction: unsigned historical reset/shared theorem bodies match the canonical printed statements, but K/sign/model hypotheses differ. Its four standalone candidates require global dedup. Phase9 proposes no independent new record but preserves several substantive parent proof obligations. Current report hashes are in the companion JSON.

The two-record R1 cost refinement delta is frozen and prepared, not applied. Its exact script/manifest are in the companion JSON; expected source count is 226 with zero new proof credit. The later adapter-cost interface listed in CONTROL has not been read by this child. Continue the full Phase4 source variants after integrating the returned reviews.

B1 and B2 remain partial. Exact tanh sharpness is now proved, while B2 arbitrary-v Hessian/rank-one norm remains missing; B1 SGD spectral-maximizer clause remains missing. Original statement hashes and immutable historical checkpoints must remain preserved.
