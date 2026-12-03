# Phase IV Handoff and Preliminary Prior-Art Reconnaissance

Prepared for this project on 19 September 2026. This is a research handoff, not a certificate of worldwide novelty, an external referee report, or a reproduction of the user's original code.

## A. What is included

The package contains the three supplied PDFs and new Phase IV instructions. It does **not** contain the original project code, raw experiment files, LaTeX sources, or BibTeX files described inside those PDFs. In the original Codex workspace these may already exist; inspect that workspace before requesting them. A reported path inside a paper is not proof that the file was supplied here.

Project source labels:

- **P1:** `sources/irreversible_representation_growth.pdf`, *The Price of Irreversible Representation Growth: Sharp Four-State Obstructions under Logarithmic Loss*.
- **P2:** `sources/realizable_neural_growth.pdf`, *From Represented Information to Realizable Neural Growth: Observation Limits, Singular Positive Splits, and Finite-Sample Tests*.
- **P3:** `sources/repeated_neural_growth.pdf`, *The Cost of Evidence in Repeated Neural Growth*.

Page references below use the printed PDF page numbers. All three manuscripts remain unchanged. `MANIFEST.json` records SHA-256 hashes for the package contents.

## B. Load-bearing project findings and their limits

| Project source | What it supports | What must not be inferred |
|---|---|---|
| P1, §1 pp.2–3; §4 pp.4–6; §6.3 p.10 | Restricted nested finite representations can be incompatible across capacities; small source-mass reassignment repairs the constructed conflict. | Representation states are not neurons; source-mass reassignment is not a neural optimization-cost bound. |
| P2, §4 pp.3–6, Theorems 4.2–4.3 | A passive activation–label–residual observation channel misses directional information; richer input context permits the specified split with finite-sample guarantees in a constructed problem. | Not an impossibility for all local controllers or unrestricted training; not a new general curvature-splitting algorithm. |
| P2, §7.4–7.5 pp.13–17 | Short-budget curvature benefits at special starts erode; the implemented quantized information score has no clear advantage in the reported tests. | Not a universal rejection of information-driven growth. A particular entropy proxy does have a favorable localized-task result. |
| P3, §4 pp.5–8, Theorems 4.1–4.2 | Supplied local neural modules separate a restricted paired-only fresh audit from shared evidence for precommitted candidates. | Not a lower bound on all supervised training; not valid arbitrary adaptive holdout reuse; module discovery is supplied. |
| P3, §5.3 p.10, Proposition 5.1 | Conditional fresh-block acceptance controls false accepted changes along the deployed sequence. | No power, optimal architecture, all-experiment simultaneous guarantee, or protection of arbitrary ungated optimizer steps. |
| P3, §6.1 p.11 | Fitting remains on 2,048 examples; completed audit blocks are not returned to later fitting. | Permanent exclusion of old audit labels is not itself a requirement explicitly imposed by Proposition 5.1. |
| P3, §6.3 pp.12–16 | Repeated ordinary-start growth occurs; random proposals and full-label-pool fixed models limit attribution and efficiency claims. | Fixed all-pool controls are offline and use different schedules; they are not same-online-information dominance results. |
| P3, §7 pp.16–19 | A separately frozen fresh-seed betting follow-up improves acceptance at the same audit-label budget. | The test is established, more growth increases subsequent compute, and products are reset for changed predictor pairs; the sharing theorem is not implemented. |
| P3, §8 pp.19–20 | Learned operations, legitimate retained evidence, and a better risk–capacity–data–compute tradeoff remain unresolved together. | No semantic specialization, learned opportunity schedule, or real-world deep-network result has been established. |

Do not repeat an inherited result as a new Phase IV theorem. Reported reproduction checks in these manuscripts belong to their authors' project record, not to this handoff's independently executed checks.

## C. A concrete, limited inference to check

P3, Proposition 5.1 conditions on the full earlier history and requires the current candidate to be fixed before the new audit. This suggests that completed audits can enter **later training**, with a genuinely fresh next audit and the same accepted-checkpoint discipline. This is a proposed extension to verify, not an executed experiment or a claimed original theorem. It differs from reusing an adaptively consulted holdout to issue new certificates.

Use this as an online data-allocation baseline. Do not mistake it for solving adaptive evidence transfer across changing prediction pairs.

## D. Public-source reconnaissance

The following primary-source pages were checked during preparation. Coverage is deliberately stated. These notes establish that several broad ideas have clear predecessors; they do **not** establish the originality or non-originality of a yet-unspecified Phase IV theorem. Reopen full relevant papers and compare actual statements before making central novelty claims.

### R1. Adaptive structure and weights

**Cortes et al. (2017), AdaNet: Adaptive Structural Learning of Artificial Neural Networks.** ICML, PMLR 70:874–883.

Source: https://proceedings.mlr.press/v70/cortes17a.html

Inspected: official proceedings abstract and bibliographic page. It explicitly describes joint adaptive learning of architecture and weights with data-dependent guarantees. Therefore, neither autonomous width selection nor accompanying a growing network with a bound is new at that level of description. Inspect its full algorithm and assumptions before claiming a precise distinction.

### R2. Locating expressivity bottlenecks and adding units

**Verbockhaven, Rudkiewicz, Chevallier, and Charpiat, Growing Tiny Networks: Spotting Expressivity Bottlenecks and Fixing Them Optimally.** Author version arXiv:2405.19816v2, 12 December 2024; the project cites its TMLR publication.

Source: https://arxiv.org/html/2405.19816v2

Inspected: author HTML abstract, introduction, and section map; not a full independent proof audit. Backpropagation/functional-gradient information guides architectural additions. Compare the bottleneck definitions, attainable-direction projection, initialization, and computations with any residual/tangent proposal. The OpenReview page did not yield usable content in this reconnaissance; do not describe its reviews as inspected.

### R3. Local information-theoretic neuron objectives

**Makkeh et al. (2025), A general framework for interpretable neural learning based on local information-theoretic goal functions.** PNAS 122(10):e2408125122.

Source: https://www.pnas.org/doi/10.1073/pnas.2408125122

Inspected: publisher abstract, significance, and local-learning formulation. The paper derives parametric local rules using partial information decomposition and demonstrates several learning settings. It blocks a broad claim to first information-theoretic neuron learning; this note does not assert that it solves autonomous structural growth.

### R4. Legitimate adaptive holdout reuse

**Dwork et al. (2015), Generalization in Adaptive Data Analysis and Holdout Reuse.** arXiv:1506.02629v2.

Source: https://arxiv.org/abs/1506.02629

Inspected: author abstract and version metadata. Adaptive data reuse with validity guarantees already has dedicated algorithms and analyses. Compare the exact feedback, leakage, query class, error notion, and sample cost before claiming that retained evidence plus certification is new. Review differential-privacy and description-length approaches rather than only a fresh-data union bound.

### R5. Restricted-feedback reuse

**Nakkiran and Błasiok (2018), The Generic Holdout: Preventing False-Discoveries in Adaptive Data Science.** arXiv:1809.05596.

Source: https://arxiv.org/abs/1809.05596

Inspected: author abstract and metadata. Limited disclosure of holdout results supports adaptive hypothesis testing under specific restrictions. A new protocol must compare what its controller sees, not merely whether it has a buffer or a binary gate. Exact theorem-level overlap remains to be checked.

### R6. Learning which samples to retain

**Zhou et al. (2022), Probabilistic Bilevel Coreset Selection.** ICML, PMLR 162:27287–27302.

Source: https://proceedings.mlr.press/v162/zhou22h.html

Inspected: official proceedings abstract and metadata. Sample-retention probabilities are optimized through a bilevel learning objective. Learning a small retained dataset for subsequent model fitting is therefore not, alone, a new mechanism. A proposed structure-aware memory rule needs a precisely different objective, guarantee, or established interaction.

### R7. Coresets for replay

**Hao, Ji, and Liu (2023), Bilevel Coreset Selection in Continual Learning: A New Formulation and Algorithm.** NeurIPS 36.

Source: https://proceedings.neurips.cc/paper_files/paper/2023/hash/a0251e494a7e75d59e06d37e646f46b7-Abstract-Conference.html

Inspected: official proceedings abstract and metadata. It studies learned coreset distributions for replay and a convergence-guaranteed optimization method. Its continual-learning setting must not be conflated with the project's stationary task. It is nevertheless an important comparator when claiming a new adaptive retention rule.

### R8. Update the already cited representation-certification source

**Zijie Huang, Self-Certification of Representation Adequacy: Sequential Certification at Minimum Task Loss.** arXiv:2608.02267.

Sources:
- https://arxiv.org/abs/2608.02267
- https://arxiv.org/html/2608.02267v2

Inspected: version metadata, framing, and targeted boundary sections, especially §5.3–5.4; not all proofs. P3 reference [6] records v1, submitted 3 August 2026. The public record now identifies v2, revised 12 September 2026. Its fixed-kernel certification results and its discussion of representation repair are directly relevant. The v2 repair discussion explicitly lies outside its theorem framework. An open direction named there is not a solved theorem, but neither is its statement a new question originating in this project. Recheck exact overlap and later versions.

### R9. Memory–sample lower bounds are an established comparison family

**Sharan, Sidford, and Valiant, Memory-Sample Tradeoffs for Linear Regression with Small Error.** arXiv:1904.08544.

Source: https://arxiv.org/abs/1904.08544

Inspected: author abstract and metadata. Consult full statements if choosing a memory lower-bound direction. A structural-learning claim should identify the additional phenomenon beyond a standard bounded-memory learning problem with renamed state variables.

## E. Search expansion, not an assertion of prior-art absence

Useful starting queries for the next actual literature investigation:

- information-theoretic local neural learning structural plasticity neuron splitting
- neural growth expressivity bottleneck random features residual fitting
- adaptive data analysis reusable holdout changing models sequential tests
- sample compression future hypotheses adaptive queries memory lower bounds
- streaming coreset learned features adaptive representation memory
- retained evidence representation repair dynamic action family
- memory sample tradeoff neural representation architecture learning

Search alternate terminology and stronger enclosing theorems; follow citations. Once a central claim exists, replace these broad phrases with its mathematical objects, comparator, and guarantee. Record unsuccessful queries only as a search log, never as proof that no prior theorem exists.

## F. Optional execution conditions

Fill only practical constraints not already apparent in the existing workspace:

```text
Project directory:
Available CPU/GPU:
Permitted local runtime / stopping boundary:
Additional paid-compute budget: none unless explicitly authorized
Dependency installation: project-local environment only unless authorized
Public source/dataset downloads: lawful public materials; no private uploads
Original code / .tex / .bib / raw results locations:
Author/affiliation metadata: preserve existing confirmed metadata; do not invent
```

Use available resources productively. Do not assume a missing field means unlimited spending or permission to submit, publish, or contact third parties.
