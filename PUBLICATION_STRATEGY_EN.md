# Preprint organization and release preparation

**Author requested by the user:** Wenyu Huang  
**Affiliation requested by the user:** University of California San Diego  
**Status:** Editorial recommendation and preparation instructions, not a finding of publication readiness and not authorization to submit.

## 1. Recommended organization

Do not make one public paper per iteration of the project merely because three PDFs exist. Do not concatenate all three into a single manuscript merely because they originated from the same question.

The recommended starting organization has two main research lines:

| Proposed line | Primary source | Editorial recommendation |
|---|---|---|
| A: Irreversible finite representation growth | P1, `irreversible_representation_growth.pdf` | Prepare a standalone information-theory paper if its core theorems and novelty survive independent review. Its hard alphabet-budget setting and hierarchy theorem do not require the later neural experiments. |
| B: Information access, trained neural actions, and evidence for repeated commitments | P3, `repeated_neural_growth.pdf`, with only necessary material from P2 | Build a coherent paper around the surviving principal contribution. Integrate P2's observation distinction or selected examples only if they help that argument. Do not paste every P2 theorem into it. |
| Possible later C: Geometry of constrained neural splitting | The distinct high-order/positive-weight material in P2 | Preserve it as a research note or companion investigation. A separate third paper is justified only by a substantial independently novel result and a coherent audience, not by a desire to preserve the phase count. |

This is an editorial judgment based on the manuscripts, not an arXiv rule requiring exactly two papers. P2 and P3 address genuinely different questions; if each eventually has sufficient independent substance and little unnecessary overlap, separate submissions can be appropriate. Conversely, do not force them together when their core results do not support a common argument.

The papers' own source locations support this assessment:

- P1, Section 1, pp. 2–3, and Section 9, p. 16: finite representation cardinality, nested refinement, and a sharp hierarchy obstruction, not neural parameters.
- P2, Sections 3–5, pp. 3–9: observation restrictions and constrained split geometry; established precedents and narrow novelty boundaries are explicit.
- P3, Sections 2–4, pp. 3–8: the stated increment is action-evidence cost and a restricted reset/reuse construction. Section 1.1 says the new theory does not depend on P2's high-order construction.

Create `PUBLICATION_MAP.md` listing each important theorem, experiment, prerequisite, closest external source, and recommended destination. Every proposed paper should have its own central question, contribution, proof dependencies, and limitations. Do not duplicate a main theorem as a claimed new contribution in multiple manuscripts.

## 2. Submission timing

First prepare the most self-contained defensible unit and complete its author review. The default candidate to review first is P1 because its mathematical scope is distinct, not because its correctness or historical novelty has already been certified here. If another unit passes the checks first, that unit may be the better first release.

A preprint need not solve every future extension. It does need a stable statement of the result, a complete checkable argument, appropriate references, and a manuscript the author can stand behind. Do not use a weak or unverified v1 merely as a placeholder for later work.

Do not announce all existing drafts in a burst solely to establish a publication count. Do not present an arXiv posting as journal acceptance or peer review. Revisions of the same work should normally update that work rather than be repackaged as a new paper. Distinct new works need their own identity, and closely related papers should cite and explain their relationship.

Do not invent arXiv identifiers, DOI values, submission dates, journal acceptance, or public availability. Until a companion manuscript is publicly available, identify it accurately as an unpublished manuscript when needed and include enough detail for the submitted paper to be self-contained.

## 3. Rewrite for an external scientific reader

Remove chronology-driven framing such as “the original user curiosity,” “Phase II added,” and “the next stage of this project” where it distracts from the scientific contribution. Retain research provenance in appropriate reproducibility records. The public introduction should present a research problem, related results, the precise new contribution, and its scope.

Replace “we did many tests” with the evidence the tests establish. Move run inventories and internal-agent review logistics to a reproducibility appendix or supplement when they interrupt the scientific narrative. Do not delete negative results that qualify the main conclusion.

Separate known identities and standard concentration/change-of-measure tools from the truly new proposition. A correct proof is not automatically an original theorem. A neural embedding is not automatically a neural-specific lower bound. State the source of difficulty and any restrictions prominently.

Do not assert “first information-driven growing network,” “first statistically valid structural learning,” or worldwide priority for a narrow theorem without support. Do not force “to our knowledge, first” into the paper merely as a rhetorical substitute. A precise positive contribution statement is usually enough.

## 4. Author block and metadata

For an ordinary LaTeX article:

```latex
\author{Wenyu Huang\\University of California San Diego}
\date{}
```

The supplied `author.tex` contains this block. Adapt the markup, not the requested identity, if the selected class uses another author command. Apply the identity consistently to title pages, PDF author metadata, proposed submission metadata, README citation fields, and project-authored BibTeX entries where appropriate.

Do not alter authors in references to external works. In particular, a different author named Huang is not Wenyu Huang. Do not infer a department, research group, grant, advisor, academic rank, or institutional endorsement from the university affiliation. Leave missing email and ORCID fields blank rather than fabricating them.

Preserve original input PDFs unchanged in the archive. Revise author information by rebuilding new manuscript sources, not by claiming that the supplied PDFs have already been edited. If source files are unavailable, report that and prepare a clearly labeled reconstruction only when appropriate.

## 5. Author review and deferred statements

AI-use disclosure is outside the current drafting scope. Do not generate a disclosure section, related acknowledgment, or placeholder; the author will add this material separately later. This updates the earlier request to draft it now.

Prepare an author review checklist covering definitions, key proof steps, nearest prior work, experiment design, decisive negative controls, and reproducibility commands. Do not claim that the author verified a proof, source, or run unless that review has actually occurred. Preserve the underlying research and execution records. Final public release requires the author's separate approval.

## 6. arXiv preparation: current-policy checkpoints

The official sources below were checked during preparation on 2026-09-14. Recheck before submission. These summaries are limited operational notes, not legal advice or a promise of acceptance.

- **Moderation and duplication:** arXiv requires self-contained scholarly content; moderation is not peer review. Similar submissions may need consolidation/versioning. See Official Source A.
- **Endorsement:** do not assume that a UCSD email automatically provides endorsement. The current help and January 2026 update describe institutional-email plus existing-authorship conditions or personal endorsement. Follow the actual account workflow. See Sources B–C.
- **Versions:** old public versions remain available. Prepare meaningful, explained revisions rather than an expectation that a weak v1 disappears. See Source D.
- **Source package:** for these LaTeX-origin manuscripts, prepare the necessary TeX, references, figures, and style dependencies, not only the rendered PDF. Build in a clean directory, inspect the output, and exclude unrelated manuscripts, credentials, logs, unused files, and source snapshots from the submission bundle. See Sources E–F.
- **License and affiliation:** the author chooses the license after checking any applicable requirements; a posted version's license is irrevocable. Affiliation must be represented accurately. See Sources G–H.

Possible subject categories, subject to final content and moderation: `cs.IT` for the finite-encoder information-theory line, and `stat.ML` / `cs.LG` for the evidence and neural-learning line. `math.IT` is an alias of `cs.IT`, not a second independent audience to duplicate. These are recommendations, not guaranteed placements. See Source I.

Do not create an account, seek endorsement, contact a professor, upload a manuscript, choose a license, or click Submit on the user's behalf under this preparation task.

## 7. Release deliverables

Prepare, but do not publish:

- A content/overlap map and a reasoned recommendation for one, two, or three independent papers.
- Clean revised manuscript sources and compiled PDFs for the units actually ready to be considered.
- One minimal submission-source archive per proposed paper, clearly separate from the full research repository.
- Accurate draft title, abstract, author, affiliation, subject recommendations, and comments fields. Leave unknown licenses, identifiers, and author contact fields unresolved for the user.
- A precise citation audit, proof-review report, and experiment/reproduction status.
- `AUTHOR_REVIEW_REQUIRED.md`, listing concrete remaining blockers. Never label a paper author-approved, peer-reviewed, or arXiv-accepted before that happens.

Readiness cannot be inferred from page count, fluent prose, many agent checks, or a completed PDF. When an existing unit passes review, it can be prepared independently of unfinished new research. When it does not, state the actual issue rather than promising that public posting will cure it.

## Official sources

A. arXiv moderation and duplicate-content provisions:
`https://info.arxiv.org/help/moderation/index.html`

B. Endorsement help:
`https://info.arxiv.org/help/endorsement.html`

C. Updated endorsement policy, 21 January 2026:
`https://blog.arxiv.org/2026/01/21/attention-authors-updated-endorsement-policy/`

D. Submit a new version:
`https://info.arxiv.org/help/replace.html`

E. Submission overview:
`https://info.arxiv.org/help/submit/index.html`

F. TeX/LaTeX preparation:
`https://info.arxiv.org/help/submit_tex.html`

G. License information:
`https://info.arxiv.org/help/license/index.html`

H. Identity and affiliation:
`https://info.arxiv.org/help/policies/identity_and_affiliation.html`

I. Category taxonomy:
`https://arxiv.org/category_taxonomy`
