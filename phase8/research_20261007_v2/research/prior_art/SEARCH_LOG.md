# Bounded search and access log

Date: 2026-10-07. This records the actual scope rather than implying an exhaustive priority search.

## Local material

- Read the three v1 TeX files, v1 README and both supplied literature audits.
- Inspected both ZIP directory lists: v0 has9 entries, v1 has16. No standalone prior-art follow-up ZIP/handoff checklist was supplied.
- No old-project/import file was edited. No package was installed and no author was contacted.

## Search families

1. Exact title/author searches for Lin et al. and Plaxton; followed author publication indexes and direct PDF links. A separate bounded retrieval pass by the delegated `lin_access` agent found the Plaxton author manuscript and the inaccessible Lin author PDF pointer.
2. Bregman + hierarchical clustering + approximation/price/cardinality; also Jensen/simultaneous-cardinalities/polynomial-degree terms. The most relevant fresh result was Telgarsky–Dasgupta ICML2012. Several overly constrained searches returned irrelevant/general results; these are not reliable negative evidence.
3. Exact Kroó–Szabados title, repository, and publisher issue page. Located a one-page publisher preview, not the final20-page full text.
4. Direct arXiv retrieval and theorem localization for Dritschel–Woerdeman, Kovrijkine, and Tikhonov–Yuditskii.
5. After receiving the vanishing-weight endpoint candidate, searched Totik/fast-decreasing/endpoint polynomials and inspected Totik's2012 author offprint, especially §4. No separate full-text retrieval of the original Totik–Varga2012 article succeeded.
6. After receiving the all-capacity candidate, searched and inspected separable Bregman/Riemannian h coordinates, approximate symmetry, μ-similarity, Fisher–Rao/Jeffreys comparison. Inspected Gomes-Gonçalves–Gzyl–Nielsen1810.10770, Gzyl2007.15473, Kindermann1808.06790, the Ackermann–Blömer2009 author manuscript and Nielsen2403.10089v4. Found exact classical antecedents for h and symmetrized control, but no matching oriented polynomial-degree comparison in those inspected statements. Broad searches for polynomial-degree asymmetry produced weak/irrelevant results and cannot support a nonexistence assertion.
7. Read the final available complete candidate sections under `research/extensions/unequal_weights_endpoint.tex` and `research/all_capacity/all_capacity_candidate.tex` for claim scope. This is contribution-positioning review; separate agents perform proof verification. No new research direction was developed in this audit.

## Access outcomes

| Attempt | Outcome |
|---|---|
| `https://epubs.siam.org/doi/pdf/10.1137/070698257` | Redirect to SIAM abstract/access page; original theorem unavailable |
| `https://www.davidpwilliamson.net/work/publication/lin-nrw-10/` | Author metadata/DOI only |
| `https://www.ccs.neu.edu/home/rraj/papers.html` | Author bibliography accessible; entry44 links original PDF |
| `https://www.ccs.neu.edu/home/rraj/Pubs/incremental.pdf` |403Forbidden, as checked by delegated retrieval agent |
| `https://dl.acm.org/doi/pdf/10.5555/1109557.1109684` | Fetch error, as checked by delegated retrieval agent |
| `https://www.cs.utexas.edu/~plaxton/pubs/2006/jcss.pdf` | Accessible37-page author manuscript; dated26Feb2005 |
| `https://d-nb.info/121830152X/34` | Accessible134-page thesis; printed pagination differs by6 from PDF page number |
| `https://real.mtak.hu/102404/1/asym.new.pdf` | Accessible16-page repository draft |
| `https://web.ujaen.es/revista/jja/pdf/pre/jja-0010-01-18-5.pdf` | Accessible one-page publisher preview, printedp.81 |
| Publisher “Full text” link on Kroó–Szabados issue page | Fetch error; no complete final article read |
| AMS Kovrijkine publisher page |403; arXiv primary preprint accessible |
| Garcia–Nielsen author PDF | Fetch error; no upgrade from prior partial access |
| Local Python urllib requests to three public publication pages | Sandbox DNS resolution failed; no escalation attempted because browser sources sufficed |

The safe conclusion is that the inspected sources do not themselves supply the precise four-equal-mass theorem or the proposed vanishing-weight quantitative counterexample. The searches cannot establish historical novelty. A future submission review should complete the original Lin access and broader citation chains; those are not blockers to writing the theorem with accurate attribution and an explicit priority boundary.

The same boundary applies to the all-capacity polynomial comparison: the classical metric coordinate and Jeffreys comparison were found and must be attributed; no claim that the degree-dependent constants or the log factor are historically new or optimal is warranted by this bounded search alone.
