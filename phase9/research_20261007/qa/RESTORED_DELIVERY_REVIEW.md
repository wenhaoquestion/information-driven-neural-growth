# Restored Phase 9 delivery review

Date: 2026-10-07. Decision: **PASS for the restored deliverables within the checks below. No delivery blocker found.**

This is a read-only delivery audit after the restart, with this review as its sole file write. No manuscript or research source was changed; no TeX build, scientific computation, experiment, installation, or external publication was performed.

## Final files verified

SHA-256 values were computed from the current files and exactly match the final values supplied for this audit. Page counts were read directly with `pdfinfo`.

| File | Pages | SHA-256 |
|---|---:|---|
| `output/pdf/phase9_weighted_quartet.pdf` | 23 | `83880416742bb8ce0cd01e8f5013e34a96f9b6a86a568ce516c66cb1b56cedb8` |
| `PHASE9_RESULT_ZH.md` | — | `ecd0c57604435e5fb1dce34d7d1f8496aea84c051781ea077188a8349c8f5648` |
| `output/pdf/phase9_result_zh.pdf` | 5 | `63c6cd366e3c615f98563bb1dd581e53c33aa40fe028659befe5cfb97effa10b` |

The parallel read-only records check also confirmed all three English PDF copies have the same final hash, all 15 manuscript hashes in `qa/paper_build/build_receipt.json` match current files, and both reviewed-source hashes still match that receipt.

## Rendering and wording actually checked

All five `qa/render_chinese/page-*.png` images and `qa/render_english/page-16.png` were visually inspected. To establish that these were current renders, each page was rasterized directly from its final PDF with `pdftoppm` at 80 dpi into memory; all six generated PNG byte streams were identical to the corresponding saved PNG files. No render files were written.

- Chinese pages 1–5: no visible body-text clipping, overlapping content, broken formulas, or short table split across pages. The five-row scope table is wholly on page 1. The comparison table, including its header and all four data rows, is wholly on page 4 after the `Needspace` change. Its introductory paragraph remains on page 3; the table itself is intact. Long source paths wrap within the text area. Headers and footers are present, with their positions also confirmed using PDF text bounding boxes.
- English page 16: the five-row table, its caption, two-panel figure, and figure caption are legible and contained within the page. The lower section continues naturally onto the next page. The numerical paragraph explicitly restricts the independent check to two coordinate lengths and two directed divergences, and explicitly says it does not separately recompute the tiny weighted partition costs. It also retains the non-interval qualification.
- Current Chinese Markdown and text extracted from the Chinese PDF preserve the closed arbitrary-positive-weight four-state result, the unresolved arbitrary-source problem, the distinction between comparison distortion and actual hierarchy price one, and the restricted population-oracle neural model. The finite checks remain qualified as finite evidence. No stale unresolved-four-state claim or inflated numerical-check scope was found in these inspected deliverables.

## Records checked

Inspected `qa/paper_build/build_receipt.json`, the final English build diagnostics, `qa/chinese_pdf_compile_1.txt`, `qa/chinese_pdf_compile_2.txt`, and the assembly, Chinese/numeric, coordinate, and mathematical review records. The receipt records a successful 23-page build with no undefined references/citations, missing inputs, duplicate labels, or build diagnostics. The final English log retains only the expected disabled-shell-escape `epstopdf` notice. The first Chinese pass requested a cross-reference rerun; the second Chinese pass has no corresponding warning or overfull/underfull/missing-character diagnostic and records five output pages.

The assembly review's final addendum agrees with the current page-16 numerical-scope clarification. The Chinese/numeric review records the current Chinese Markdown hash. Existing reviews describe internal review and numerical consistency checks, without claiming external peer review or interval certification.

One nonblocking presentation issue remains in the supporting `reviews/coordinate_independent_review.md`: several inline mathematical expressions use malformed Markdown math delimiters. This does not affect either final PDF or the scientific content and was left unchanged under this audit's write restriction.

## Limits

This audit independently inspected all five final Chinese pages and final English page 16 only. The coordinator reported that all 23 English pages and the pre-`Needspace` Chinese version had already received a full visual review; that earlier review was not repeated here. The older assembly receipt still delegates full-page visual QA to the coordinator and is not itself proof of that completion.

Mathematical proofs, experiment execution, historical priority, backend model identity, final archive copying, and preservation of the 3,285 pre-existing project files were not independently revalidated in this delivery pass. Their existing records or the coordinator's final archive receipt remain the relevant evidence. No scientific recomputation was needed or performed.
