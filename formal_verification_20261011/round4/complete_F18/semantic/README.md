# F18 bounded semantic intake

Prepared for independent review and parent integration. Only `phase9/research_20261007/research/adversarial/coordinate_obstructions.tex` lines **1–40 of 214** were newly inspected. The full source SHA-256 is `2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e`. Full-byte hashing and line counting are metadata operations; they do not credit lines 41–214 as read. The existing frozen full source is `formal_verification_20261011/audit/frozen_sources/phase9/research_20261007/research/adversarial/coordinate_obstructions.tex`. This package copies only the admitted 40-line excerpt.

The five exact segments cover scope, oriented coordinate definitions, degree envelopes, the inverse logarithm statement, and the open proof prefix. Six dependency edges refer to already accepted manuscript context. Target lines 6–25 exactly match parent manuscript lines 106–125. Target lines 26–32 match parent 126–132; the remaining proposition changes the upper-bound reference to explicit Phase 8 wording and wraps lines differently. Target 37–40 matches parent 136–139 only. This local comparison does not adjudicate whole-file equivalence or global deduplication.

The Bregman orientations must remain `Bminus=Bphi(0,1)=integral t*g` and `Bplus=Bphi(1,0)=integral (1-t)*g`. Each envelope ratio uses h and phi from the same g. The statement concerns every integer m>=2, exact curvature degree 2m-2, an exact harmonic ratio, and its logarithmic asymptotic. Its Theta(log(r+2)) envelope conclusion also depends on the separate Phase 8 uniform upper estimate. These are source statements, not proofs certified by this intake. The source explicitly gives no hierarchy lower bound.

The excerpt ends after the first line of the geometric sum, inside an open display and proof. The accepted manuscript's longer analogous proof cannot substitute for inspecting this historical source's remaining text. The next precise bounded window is **41–80**, and the entire **41–214** interval remains unread here.

## Integration mapping

All paths below are within `formal_verification_20261011/round4`. First verify `MANIFEST.json`, `BASELINE_BINDINGS.json`, the source SHA, and an independent review. Preserve old objects and pending claims exactly.

| Canonical destination | Append or annotate from this package | Required invariant |
|---|---|---|
| `manual_semantic_reviews.json` | Add `partial_sources` containing `STAGED_MANUAL_SOURCES.json.partial_sources`; add F18 metadata | Its existing `sources` array remains exactly the same 107 objects. |
| `source_semantic_inventory.json` | Add the same `partial_sources`; add separate `partial_staged_obligations` and `partial_staged_counts`; set next boundary to 41–80 | Preserve all full `sources`, full `staged_obligations`, full `staged_counts`, candidates, orientation intake and old tranche objects. |
| `source_dependency_graph.json` | Append the six `DEPENDENCY_EDGES.json` edges, or store them in an explicitly separate F18 partial-edge field | Keep every old edge; no proof transfer or closure follows from a context edge. |
| `corpus_coverage.json` | On the exact target SHA group annotate `reviewed_intervals: [[1,40]]`, `unread_intervals: [[41,214]]`, `partial_reviewed_line_count: 40`, and the package pointer | Retain `status: pending_individual_pass` and `reviewed_path: null`. No full group/path credit. |
| `audit_progress.json` | Add separate F18 partial stats: 1 source entry, 1 path entry, 40 unique lines, 5 segments; set next bounded window | Full counts remain **107 / 153 / 24481**; pending frozen groups **33** and unfrozen initial files **809** remain unchanged. |

`STAGED_MANUAL_SOURCES.json.sources` is deliberately empty. Its empty *new* candidate lists do not replace existing pending candidates. Existing candidate and OP1–OP4 orientation objects are bound by exact object hashes in `BASELINE_BINDINGS.json`; root must retain their original values. No registry record, original-completion credit, Lean credit, IC proof credit, or full source/group credit is proposed. The semantic denominator remains incomplete.

The new-source line union is 40. Seventy-three previously accepted parent lines were deliberately reused; 27 additional accepted lines appeared in old-package schema samples. All 100 reused lines receive zero new-source credit; a conservative count including them is 140, below the semantic cap 600. `LINE_ACCOUNTING.json` provides exact paths, ranges and overlap. Root's independently reported 115 context lines are separate and must be unioned, not inferred or double counted.

No scientific program was imported or run. Raw arrays, historical scientific execution, precision certification, prior computational limitations, OP1–OP4 and global semantic deduplication remain pending. This textual window does not change their status.

Two static-assembly failures are retained in `COMMAND_LEDGER.json`: the canonical arrays mix `exact_byte_copy_paths` and `exact_byte_paths`, and the first frozen path omitted the `formal_verification_20261011/` prefix. Both were corrected before artifact generation. The final static assembly passed and wrote only this F18 semantic folder. The independent 50-second command allowance is conservatively charged in full, including failures and finalization; no old budget is reused.
