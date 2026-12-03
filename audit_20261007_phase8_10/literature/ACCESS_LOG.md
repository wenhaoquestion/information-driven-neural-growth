# Primary-source access and search log

Date: 2026-10-07. All workspace writes are inside `cross_stage_audit_work`. Earlier source ledgers were read only as pointers. The audit report identifies exactly which portions were inspected; downloading a PDF does not mean its entire proof was audited.

## Successful primary retrievals

| Retained PDF basename | Public retrieval URL | Inspected portion |
|---|---|---|
| `lin_et_al_soda2006_author.pdf` | https://www.ccs.neu.edu/home/rraj/Pubs/incremental.pdf | Rendered/OCR PDF pp.2–6, especially §2.1–2.2, Definition 2.1 and Theorem 2.1 on pp.4–5. This is a ten-page author manuscript of the conference version, not the 37-page SIAM journal text; final proceedings pagination was not authenticated. |
| `grosswendt2020.pdf` | https://d-nb.info/121830152X/34 | Definitions and §2.3.2 printed pp.29–32; Lemma 2.13 proof additionally inspected as an image, printed p.31 / PDF p.37. |
| `arutyunova_roeglin2025.pdf` | https://link.springer.com/content/pdf/10.1007/s00453-025-01327-7.pdf | Final 2025 article: definitions and framework, Theorems 1, 4, 5, objective scope and conclusions. Relevant proof passages read; not every part of the 33-page lower-bound construction re-proved. |
| `banerjee_et_al2005.pdf` | https://jmlr.org/papers/volume6/banerjee05b/banerjee05b.pdf | Proposition 1 and Theorem 1; surrounding definitions distinguish hard/soft clustering models. |
| `telgarsky_dasgupta2012.pdf` | https://cseweb.ucsd.edu/~dasgupta/papers/relabreg.pdf | §3 definitions/centroid/merge identities and §6 Algorithm 1; related-work and references for nearest-neighbor search. |
| `garcia_nielsen2010.pdf` | https://www.lix.polytechnique.fr/~nielsen/simplificationGMMs%28SIGPRO%29-2010.pdf | Author-hosted journal proof, §2.3 and §3.3 pp.6–7, Eqs.(35)–(36), size-selection criterion. Earlier access limitation now resolved. |
| `gomes_goncalves_gzyl_nielsen2018.pdf` | https://arxiv.org/pdf/1810.10770 | Eq.(1.1) p.2; Theorem 1.1 p.6; hierarchical sections pp.16–20 inspected for objective distinction. |
| `gzyl2020.pdf` | https://arxiv.org/pdf/2007.15473 | arXiv v1, §3 p.5; entire comparison setup §6 pp.11–14, including argument order, path orientation and Theorem 6.1; pp.12–14 also viewed as images. |
| `slot_laurent2019.pdf` | https://arxiv.org/pdf/1905.08142 | §4.1 pp.18–19: Definition 5, Theorem 12, Lemmas 11–13 and Corollary 4; reference chain. |
| `slot_laurent2020.pdf` | https://arxiv.org/pdf/2001.11289 | Introduction, §2 Lemma 1 PDF p.8, density normalization, concluding discussion PDF p.17 and references. Retrieved file uses publisher layout; no assumption that arXiv page numbers equal final issue pages. |
| `kroo_szabados.pdf` | https://real.mtak.hu/102404/1/asym.new.pdf | Repository manuscript, Proposition 1 and proof pp.6–7, including Eq.(12). |
| `deklerk_laurent2018.pdf` | https://arxiv.org/pdf/1804.05524 | Lemma 1.2 p.3, Jacobi discussion / Corollary 2.3 p.7, Theorem 3.1 / Corollary 3.2 p.8. |
| `dritschel_woerdeman2004.pdf` | https://arxiv.org/pdf/math/0403099 | Introduction p.1, scalar outer Fejér–Riesz statement. |
| `kovrijkine2000.pdf` | https://arxiv.org/pdf/math/0012186 | Lemma 1 pp.4–5 Eq.(8), local proof and following (L^p) corollary p.6 Eq.(9). |

The successful PDFs were retrieved with `curl -L --fail` through approved public-network calls. Initial non-escalated curl failed DNS resolution in the restricted environment. Automatic review allowed the public PDF downloads; no approval rejection occurred. Existing `pdftotext`, `pdftoppm`, `tesseract` and Python were used. No package was installed. Hashes and byte sizes are in `sources/SOURCE_MANIFEST.json`.

## Unresolved, failed, or partial accesses

- **Lin 2010 journal**: `https://epubs.siam.org/doi/pdf/10.1137/070698257` returned HTTP 403 to curl. Browser access redirected to the abstract/access page. The DOI record and author publication pages were read for metadata only. A search snippet mentioning Theorem 2.3 was not promoted to full-text access. **Original journal Theorem 2.3 was not read.**
- The Rajaraman author PDF initially returned a browser internal error; curl later recovered the ten-page conference author manuscript. This resolves author-text access, not journal-text access.
- Williamson's journal publication page was accessible and linked only the DOI. The attempted conference publication URL and `https://people.orie.cornell.edu/dpw/papers/` returned browser internal errors; the Rajaraman `Pubs/` directory listing likewise failed. No guessed alternate PDF was treated as evidence.
- Cornell's Nagarajan dissertation record was discovered as a possible original-author route, but opening `https://ecommons.cornell.edu/entities/publication/296d5ac8-b09f-46d7-807d-3aa442fb1271` returned HTTP 405. The dissertation was not retrieved or read.
- **Kroó 2015**: publisher DOI `10.1007/s10474-015-0507-8` and its `/content/pdf/` URL exposed only the abstract/subscription page. **The full original was not read.** Kroó–Swetits 1992 was not retrieved. References to either chain are second-hand through independently read Slot–Laurent text.
- **Garcia–Nielsen 2010**: browser open failed, but approved curl succeeded. The inspected copy is an author-hosted journal proof with placeholder bibliographic pagination; no final-version equivalence beyond its displayed title/authors/DOI is asserted.
- No full original Markov, Fejér–Riesz, or classical Gaussian-quadrature historical source was sought. Modern primary papers stating the tools were inspected; historical first attribution is not claimed.

## Bounded search scope, including 2025–2026

The retrieval strategy used exact titles, author pages, DOI pages, public author PDFs, arXiv PDFs, and reference chains. The useful current result was the **2 July 2025 final Algorithmica article** by Arutyunova–Röglin, which was inspected directly rather than relying only on ESA 2022 or arXiv abstracts.

Query families actually attempted included:

1. Lin title plus `pdf`; author names plus `Theorem 2.3`; `070698257 pdf theorem`; `incremental.pdf Rajaraman`; title plus `2.3`; title with SIAM/ACM/ResearchGate exclusions; Cornell-specific incremental-approximation queries.
2. `The Price of Hierarchical Clustering Arutyunova Röglin 2025`; `price of hierarchy Bregman`; `hierarchical Bregman approximation`; Bregman/polynomial/hierarchy combinations; one-dimensional clustering with four states; last-two-level and `n-2 n-1` clustering queries.
3. Exact `Multivariate needle polynomials` title and Kroó/REAL repository variants; exact Slot–Laurent and Bregman-coordinate titles through primary pointers.
4. Explicit 2025–2026 probes: `hierarchical Bregman clustering approximation 2025 2026` with arXiv domain preference; `hierarchical clustering price Bregman polynomial 2025 2026` with Springer domain preference. Also `Bregman clustering hierarchy quartet four states polynomial curvature` and `hierarchical clustering last two capacities n-2 n-1 Bregman` with arXiv/PMLR domain preferences.

**Search quality limitation:** many compound or exact-term queries returned single-word matches, unrelated sports/person pages, or pages outside requested domain preferences. Those results were not relied on. The final temporal probe again returned Arutyunova–Röglin 2025 plus irrelevant results; it did not produce an inspectable 2026 matching theorem. This is a retrieval limitation, not a meaningful negative finding. No systematic coverage of all 2025–2026 conference proceedings, citation databases, non-English literature, or unpublished manuscripts was achieved. No claim that the audited results are first, new in the historical sense, or absent from prior literature is justified by this search.

## Reproduction and freeze policy

- Exact source-counterexample command: `python3 cross_stage_audit_work/literature/source_issue_check.py`.
- That command was executed once during this first pass; both exact rational checks passed.
- The Gzyl check applies only to the unrestricted endpoint statement in the inspected arXiv v1. It neither asserts a flaw in uninspected versions nor refutes the manuscript's independently proved C04.
- The Grosswendt check refutes a printed intermediate inequality, not the lemma conclusion; the project's independent weighted argument is valid.
- The final first-pass document and evidence hashes are frozen in `FIRST_PASS_FREEZE.json`. Any later author response must be adjudicated in a separate file without rewriting this frozen record.
