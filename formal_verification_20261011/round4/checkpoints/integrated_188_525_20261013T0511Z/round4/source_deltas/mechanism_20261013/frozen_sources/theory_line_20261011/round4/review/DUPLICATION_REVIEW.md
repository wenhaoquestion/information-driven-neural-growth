# Independent review of the executed duplication diagnostic

Local date: 2026-10-12. Decision: **scientific implementation and saved numerical evidence pass the scoped review**. No update-rule defect or test-data access was found. The claim is numerical agreement with an exact-arithmetic conjugacy and evidence of optimizer confounding in a prescribed duplicate family, not a predictive benefit of the production growth rule. The work total is a reconstructable declared subtotal, with the accounting qualifications below.

## Code-to-protocol fidelity

The executed source uses the frozen Round 3 reference controller and verifies all three transitive source hashes. It loads exactly the four prespecified continuation midpoint states: Optical seed20111000 events1/8 and Pendigits seed20112200 events1/8. Only original `.tra` data and the fit/structure split indices are read. The first 512 structure rows supply diagnostic logits/CE. No final-test file, final-test loader or model selection over this diagnostic's outcomes is used.

Replication is `r_j=1+(j mod3)`, with replica indices grouped by old unit. `expand` copies W, hidden b, local ages and outgoing moments; divides outgoing parameters by `r_j`; divides incoming first/second moments by `r_j`/`r_j^2`; and retains output-bias parameters and all of its optimizer arrays. The custom norm weights include W and hidden b with `r_j`, outgoing V with `1/r_j`, and output bias with 1. Incoming epsilon, outgoing learning rate, bias corrections and the scalar clipping rule match the independent proof in `MECHANISM_AND_FORMAL_AUDIT.md`.

The base and six duplicate arms share the exact 20 seeded minibatches per case. Base updates do not mutate a duplicate arm: each was deep-copied. The expected comparison state at each step is newly expanded from the *updated original*, not from the initial checkpoint or the conjugate branch itself. The acceptance assertion checks both maximum logit discrepancy and maximum transformed p/m/v/age discrepancy at every step against 1e-9. It therefore checks more than only the primary logit value. The summary's `max_state_error` covers p/m/v; age agreement is separately retained in the CSV and checked by the assertion and independent audit.

The ordinary-Adam arm starts from transformed moments and copied ages and calls the original scalar-epsilon, scalar-rate, Euclidean-clipping update. Its name does not mean fresh moments. Each remaining ablation changes the named single conjugacy ingredient. The age ablation resets **all** coordinate ages, including output-bias ages, while retaining transformed moments, exactly as the protocol says. It is an intentional intervention, not a naturally initialized optimizer history.

Only p/m/v/age arrays, replicas, logits and losses are relevant to the finite-refit check. Synthetic replica IDs are relabeled and there are no later structural decisions. The result must not be extended to identity-based pruning/probation/structure selection or to the full dynamic controller without separately compatible maps for those operations.

## Independent checks actually performed

`r04_check_duplication.py` does not import or execute the experiment script and performs no optimizer update. It independently:

- Validates the protocol, implementation, all saved input states/data/splits, and reference-source hashes against the result record.
- Reconstructs every summary aggregate from all 1,008 CSV records, including clipping counts and multiplier definitions.
- Checks all recorded full-conjugacy p/m/v/age and logit tolerances and the equality of original/conjugate gradient norms to numerical precision.
- Loads all eight final NPZ files; reconstructs the transformed original p/m/v/age arrays without using `expand`; checks exact copied-age-plus20 values and reset-age20 values.
- Recomputes all 56 final models' logits and CE on the named structure rows and verifies the final CSV discrepancies.
- Checks every final replica group's p/m/v/age symmetry and collapses each arm back to the original width by summing outgoing rows.
- Independently reconstructs the declared work ledger from tensor shapes, update counts, diagnostic sizes and the published work formulas.

This is an independent final-array and aggregate audit, not an independent replay of all intermediate optimizer updates. Intermediate arrays were not saved; the all-step checks use the recorded trajectories plus source inspection. No claim of directed rounding, proof certification or bitwise identity between different-width matrix products is made.

## Verified observations

There are eight cases, seven fitted branches per case, 20 updates per branch, and 21 diagnostic checkpoints including initialization. The actual widths are 8→15, 23→45, 8→15, and15→30 for the four states. There are 1,120 branch updates, not 1,008 independent trials; 1,008 is the duplicate-arm trajectory-row count. These states and clipping variants are deterministic mechanism checks, not independent experimental replicates.

Across all eight conjugate branches, the largest recorded logit discrepancy is `1.7763568394002505e-14`, and the largest p/m/v discrepancy is `1.1102230246251565e-15`; all ages agree exactly. Final within-replica p/m/v/age discrepancy is **zero** for every arm. Collapsing any final duplicate arm to the original hidden width changes its logits by at most `1.7763568394002505e-14` on the diagnostic rows. The latter directly checks the claimed restricted function-family interpretation in the saved floating-point states.

At clipping threshold5, no update clips in any recorded arm or original branch. Accordingly the Euclidean-clipping ablation agrees with full conjugacy to roundoff. The experiment does not show that clipping confounded those four original-threshold trajectories. At the declared stress threshold0.02, all20 updates clip for each arm/case and the Euclidean-clipping ablation departs from the original. This supports the mathematical clipping correction when clipping is active, with the stress setting disclosed.

Ordinary-Adam duplication changes logits in every case. At threshold5 its final structure CE difference spans approximately -0.0676263 to +0.00171931 across the four states: both directions occur. The experiment therefore supports optimizer effects, not universal improvement. Omitting epsilon scaling makes smaller nonzero discrepancies; no minimum observable effect was required by the protocol. Resetting ages produces larger discrepancies in some cases but does not identify the production birth-age mechanism because the state intervention is different.

## Accounting and integration qualifications

The published ledger reconstructs exactly:

| Category | Declared proxy units |
|---|---:|
| Updates | 1,242,505,280 |
| Custom optimizer extra | 9,208,000 |
| Diagnostic forwards/losses | 3,377,246,208 |
| State copies | 7,620,912 |
| **Declared subtotal** | **4,636,580,400** |

The runtime field is0.9067370419797953 seconds and peak process RSS is52,264,960 bytes. The source takes its elapsed-time measurement before writing the final summary and computing all final metadata, so call this the recorded diagnostic execution time, not a complete wall-clock measure of audit/serialization/orchestration. No timing superiority inference is justified.

`artifacts_bytes_before_summary=1,489,974` accurately describes the field. Including `summary.json`, the inspected diagnostic result directory is **1,504,324 bytes**. Use approximately1.50MB for the complete directory, or explicitly say1.49MB before summary.

There are small limits to “all costs charged” wording. The eight initial `base=deepcopy(original)` operations have no explicit ledger entry; applying the same inherited copy proxy would add192,832 units. The ordinary-Adam wrapper calculates its Euclidean norm once and `a.adam` calculates it again, with no separately identified duplicate-norm charge. The 300,236 serialized array elements and initial state-loading copies have no distinct serialization/loading work category; associated overhead is only partly included in elapsed time and the broad proxy conventions. Because this is a declared coarse model and no efficiency claim depends on it, these are not scientific-result blockers. Preserve the executed record and either call the reported value the **listed-operation subtotal**, explicitly list exclusions, or add a separately documented accounting supplement. Do not rerun training solely to rewrite this number.

The valid integration claim is: **the conjugate intervention reproduces these trajectories to numerical precision, while ordinary Adam on the same symmetric duplicate family changes them.** Production birth instead appends zero W/b, nonzero V, and zero new state/ages. This diagnostic neither isolates that production intervention's exact mechanism nor establishes its predictive advantage, neuron usefulness or total-budget superiority. It makes no novelty claim for un-clipped Adam duplication; the separate prior-art review controls that issue.

## Stable evidence and review limitations

| Artifact | SHA-256 |
|---|---|
| `DUPLICATION_PROTOCOL.md` | `cb27d3778e53a8d9aa78be0222016e826d165cd2b30125879596726ed2a661e9` |
| `code/duplicate_control_diagnostic.py` | `1a3d995981bde322fab462b96176bf22ca883ffc68bfca3b30d07e7a4ca4e31d` |
| `results/duplication/summary.json` | `a2437cc9cfe5be0dcfcccb00540b5590f6507dcf745f8710d48406cacacf455f` |
| `results/duplication/trajectories.csv` | `ee1bb4f3a4f866c28265a58b0fdc20072ee3120481f1ce66f8eecb1de5e84208` |
| `review/r04_check_duplication.py` | `0472a8b8c795e8e8caa629f1a8b3db1e1f5a3b75639c3792499c134ada75aa0b` |
| `review/r04_duplication_checks.json` | `9f17e7a206a5193ff373067b1edb29e361816c4dfb304153824a0a83d6c15bfb` |

The read-only audit initially used the system Python, which lacked NumPy; it was then run with the bundled dependency Python. Its first cost reconstruction accidentally used three rather than two forward proxies per diagnostic forward-plus-loss pair; that reviewer-side formula was corrected to the published code and the final check passes. Neither event changed or reran the scientific diagnostic. No peer source was edited.

## Accounting resolution received before review close

The root preserved the execution/source and added `results/duplication/COST_ADDENDUM.json`. Independent arithmetic verifies its explicit supplement: initial base deep copies192,832; redundant ordinary-norm proxy `20*sum_cases(3*P_duplicate+4)=691,240`; total supplement884,072. The adjusted modeled subtotal is therefore **4,637,464,472**. The stated `3P+4` norm charge is a declared operation model, not an exact hardware instruction count. Python comparisons/dispatch, loading/compression/serialization/hashing, reporting and independent audits remain explicitly unmetered. This resolves the cost wording issue without rerunning or changing the scientific results; it does not claim complete hardware accounting. The original size measurement above excludes this later addendum.

Reviewed addendum SHA-256: `8135a15b9ee720c8019fee36626895dd5290e7fa591f9f5a99bb6cf68cb7c7d3`.
