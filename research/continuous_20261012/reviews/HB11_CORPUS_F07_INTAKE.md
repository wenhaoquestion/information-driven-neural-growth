# HB11 independent F07 corpus intake audit

**Verdict: accept the bounded semantic intake.** The three-source package has actually been applied to the canonical manual inventory. It adds source coverage, not completed mathematics: **3 files, 932 lines and 94 source segments; zero new registry records and zero proof credit.** Whole-corpus semantic completeness remains false.

## Bound evidence and application

The immutable staging manifest is `round4/resume_F07/corpus/MANIFEST.json`, SHA256 `15fbc5cd588cf908ffcbe5632630847f29d4d46d54e6039169c678b91d1f4773`. The staged report is SHA256 `ff1886a9d3bdbdc531659472a299eed056cdea5c4fb7290d44924dde196400fd`. All 10 manifest file hashes and byte sizes matched.

| Source | Lines / segments | Exact source SHA256 |
|---|---:|---|
| `phase3/manuscript/main.tex` | 472 / 46 | `3c683850c9dac0efed1ead89633d70cd87d4bc60485fa25461c82f24c288f7f8` |
| `phase3/manuscript/findings.tex` | 227 / 21 | `db66015955ab20494dc1598cbd72b83ddeb00c9ebadcfe20e2ea6b38f2bf8826` |
| `phase4/new_research/evidence/manuscript/neural_experiments.tex` | 233 / 27 | `75295ab6ec2557445dfc848a3f0ffab82fdc2a49beb522412d69c0713b57d00e` |

Independently checked every raw passage and passage hash, full contiguous nonoverlapping coverage, new-ID uniqueness, and dependency/parent resolution. Six exact comparison blocks cover 317 lines of the Phase3 main versus Phase4 publication main. The entire files are not equivalent; no whole-file coverage transfers. All recorded comparison context passages also match their frozen source hashes. The gate statement equals the existing registered statement after removal of its terminal newline. Its registry digest uses whitespace normalization; the separate raw passage hash is verified, so these different digest conventions do not constitute a mismatch.

Canonical application is backed by `round4/resume_F07/CORPUS_INTAKE.json`, SHA256 `5a88eade2b8691e63d5aab95db6ab14af3d15856ddac2a2212580b57947b7f47`, and actual file comparison:

- Canonical manual SHA256 `80de287e66fb1a316e992b197e11f64a883860b914f1c170f01bcab38de07b90`: its first 84 source entries are unchanged from frozen F06; the appended three entries exactly equal the staged source records. The five external dependency nodes were added without changing existing ones.
- Rendered inventory SHA256 `495f8069255a912ce493c987e8c56f21f5fed5879db510fdbf195f338f1f900e`: 87 sources, 22,682 lines, 1,863 segments and 1,750 staged obligations. All new original passages, hypotheses, scoped assertions, mappings and scope notes survive; only the review-status label is normalized. All 94 remain `not_reviewed_against_lean`.
- Canonical registry SHA256 `6d5818e4479bd6b267c0bc6ec8091f08c592aa69d3156f0d8f239f582bbd8fcc`: byte-identical to frozen F06, preserving all 229 records. The inherited 32 full proofs, one checked refutation and 196 unfinished records are observations, not new proof-review credit.

These live canonical files were stable across the review and are bound by exact hashes. This audit does not assert a completed F07 proof checkpoint or review the separate B3 work.

## Domain fidelity

**Historical optimizer semantics are preserved.** `SRC-F04-F07-neural-optimizer-state`, neural source lines 88–95, says branches clone persistent Adam state, newborn moments are zero, and the existing global step counter is retained. This is not the Phase3 reset-state protocol (main lines 227–234), nor the Round4 fresh coordinate-age protocol. The source annotation explicitly forbids importing fresh-age bias corrections.

**Birth and splitting remain distinct.** Phase3 main lines 179–186 and neural lines 66–73 preserve zero-output birth in the actual tanh/sigmoid/Brier network. Its prediction-preservation statement is exact, while the first outgoing update only *may* move. Duplicate-and-halve preserves predictions before perturbation; nonlinear predictions need not be preserved after a nonzero symmetric perturbation. The source does not claim otherwise.

One useful missing explicit boundary is the completely zero new unit. In this model, with `w=b=a=0`, the outgoing gradient contains `tanh(0)=0` and incoming gradients contain `a=0`. With zero optimizer moments and no external perturbation, the unit remains dead even as other neurons train. The package already says motion is not guaranteed, so this is **not a refutation of the original source**. A future activation/growth theorem must explicitly retain this edge case and state its nonzero-gradient or nondegeneracy conditions. Do not confuse it with B1 zero-input birth with generally nonzero outgoing coefficients.

**Fresh fixed-pair auditing is preserved.** Neural lines 7–35 and 79–95 retain full-history conditioning, a fresh independent current block, predictable allocation, changed-pair restart and no uncorrected repeated inspections. Completed audit data can enter later fitting; it does not certify a newly changed pair. The product has conditional expectation at most one under the null; factors are nonnegative but need not each be at most one. The 24-event experiment is a protocol specialization, not replacement of the older eight-event theorem.

**Gate, Bayes and empirical contexts remain bounded.** Phase3 main lines 235–286 keep `tau=.0005`, `n>=2`, the sample-variance convention, comparison sign and decision priority around the exact existing gate proposition. Findings lines 152–187 do not turn conservative rejection or descriptive outcome differences into minimax confirmation, or turn nested Bayes `S=Delta` into arbitrary trained-network equality. Lines 199–227 remain a supplied-module Monte Carlo study; zero observed mistakes is not zero population error.

## Concrete remaining obligations

1. `VAR-F07-sigmoid-zero-output-birth`: derive the actual Brier/tanh/sigmoid gradient and optimizer-state bridge, and disposition the all-zero dead-unit edge explicitly. Preserve the global-step versus fresh coordinate-age split.
2. `CAND-F07-brier-ssd-correspondence`, main lines 216–226: connect the displayed matrix to symmetric split curvature with unperturbed bias. Radius 0.5 and subsequent fitting require a separate finite-action argument; a negative infinitesimal eigenvalue is insufficient.
3. `CAND-F07-phase3-work-proxies`, main lines 345–355: bind four 60-step candidate searches, both 100-step branch fits including rejected trials, and the separate dense matrix/eigensolver proxy to historical program operations. The later F10 contract is not a substitute.
4. `VAR-F07-24event-betting-release`: retain the conditional probability/filtration and fresh-block bridge through release; no external Bernstein or testing proof is completed by these source links.
5. Continue genuinely unread source routes and transitive includes. Table/figure references and captions were read; the included raw artifacts were not thereby semantically validated.

Small scheduling defect: canonical `next_priority_paths` still lists these three now-completed files. The next owner update should replace these paths with unresolved ones; `next_task` prose already describes that intent. This does not affect the source statements or proofs.

## Limits

No compiler, Lean/B3 review, model execution, numeric scientific tests, training, test-data access, peer messages or owner-file edits. Package arithmetic checks were not replayed; source/copy comparisons are textual checks. No external literature or theorem proof was fetched. Full line partitions and resolved dependency IDs demonstrate provenance coverage, not correctness of every derivation. Only the two HB11 coordinator reports are written. CONTROL was active and both STOP forms were absent at opening and closure.
