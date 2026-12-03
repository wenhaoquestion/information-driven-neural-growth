# Version 1 document QA record

Date: 7 October 2026

## Final artifact

- Title: Curvature Regularity and Sharp Degree Dependence in Optimal Cardinality Hierarchies
- Author: Wenyu Huang, University of California San Diego
- Version: working paper v1
- Format: PDF, US Letter, 25 pages
- PDF filename: curvature_hierarchy_sharp_degree_v1.pdf
- PDF bytes: 455987
- PDF SHA-256: `c360f36eda737bf2c49d010ba15b7e1538e88ba322754cb09b6f067952d02f7d`

## Compilation and structural checks

- Three final compilation passes succeeded with the already installed pdfTeX 1.40.26 / TeX Live 2025 runtime; no software was installed
- The final compilation log has zero warnings, undefined references or citations, missing characters, overfull boxes, and underfull boxes
- All 92 source labels are unique and every source cross-reference resolves
- All 22 bibliography entries are cited; no citation key is missing
- All 21 used font instances are embedded, with text and mathematics rendering correctly
- Reopened the generated PDF and checked metadata, author, title, page size, page count, font embedding, and text extraction
- All three packaged LaTeX files match the independently audited root source byte for byte, including uniform_log_upper.tex
- Executed the packaged build.sh in a separate check directory using the existing local TeX configuration; all three passes succeeded with zero final-log warnings
- Rendered all 25 pages of that independently rebuilt PDF and compared them byte for byte with the delivered PDF's rendered pages: all 25 were identical

## All-page visual inspection

Every page was rendered to PNG at 115 dpi and opened individually. The final two prose edits were followed by a new full render: 21 pages were byte-identical to their already inspected images, and all four changed pages were reopened and inspected. Thus the entire final 25-page PDF is covered by visual inspection.

- Pages 1–3: title, version, status note, abstract, scope table, definitions, and integral identities
- Pages 4–7: hierarchy transfer, finite-order proof, analytic corollary, and adjacent-interval comparison
- Pages 8–10: monotone curvature, endpoint proof, oscillatory example, and broad polynomial bound
- Pages 11–13: degree envelopes, elementary arbitrary-spacing linear bound, and compatible-optimizer geometry
- Pages 14–16: sharp global theorem, triple-hull normalization, Poisson estimates, boundary-zero argument, and degree extraction
- Pages 17–21: attributed Chebyshev kernel, exact polynomial degree, deterministic costs, stochastic lower and upper bounds, proper-loss normalization, and lower asymptotics
- Pages 22–25: sharp degree conclusion, remaining questions, provenance, and all references

No clipping, overlap, missing glyphs, broken equations, overflowing URLs, displaced page numbers, or unresolved visual defect was observed. The final main-paper provenance uses neutral construction attribution; the technical source-audit qualification remains in the accompanying audit.

## Mathematical assembly and version integrity

The standalone global proof passed two independent internal mathematical audits. FINAL_ASSEMBLY_REVIEW_V1.md records a separate audit of the full assembled manuscript, including its exact source hashes and delivered PDF hash. These reviews are not external peer review or evidence of historical priority. The sharp-order assertion does not claim an optimal leading constant.

All 50 entries of the original v0 preservation manifest were verified successfully after v1 assembly. The original source, PDF, ZIP, reviews, and intermediates remain byte-for-byte unchanged. The v1 output folder contains only the new versioned deliverables and their current source folder; copied stale v0 output files were removed from that new folder only.

## Source archive checks

The source ZIP is built from the current source directory after this QA record is written. Each packaged file except the checksum manifest itself is listed in SHA256SUMS.txt. Before delivery, ZIP CRC integrity, exact file-list equality, the inclusion of all three LaTeX sources and all current review/QA records, byte-for-byte equality of every archived member to its source, and every SHA-256 manifest entry are checked. No build intermediates or unrelated research files are packaged.
